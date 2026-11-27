"""Export a gold snapshot into an ignored private package; never write to Azure."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from uuid import uuid4

from backend.app.services.catalog.contracts import CatalogError, fingerprint
from scripts.catalog.package import FORMAT, write_dataset
from scripts.catalog.specs import DATASETS

ROOT = Path(__file__).resolve().parents[2]


def export_package(output: Path, *, allow_write_capable_readonly_session=False):
    import psycopg
    from psycopg.rows import dict_row

    output = output.resolve()
    if not output.is_relative_to((ROOT / ".cache").resolve()) or output.exists():
        raise CatalogError("Choose a new private package directory under repository .cache")
    required = ("HOST", "DATABASE", "USER", "PASSWORD")
    values = {key: os.environ.get("CATALOG_SOURCE_" + key, "") for key in required}
    if (
        not all(values.values())
        or values["DATABASE"] != "nutripartner"
        or values["HOST"] != "nutri-prod-postgres.postgres.database.azure.com"
    ):
        raise CatalogError("Private source settings must identify the approved external database")
    with psycopg.connect(
        host=values["HOST"],
        port=int(os.environ.get("CATALOG_SOURCE_PORT", "5432")),
        dbname=values["DATABASE"],
        user=values["USER"],
        password=values["PASSWORD"],
        sslmode="require",
        connect_timeout=15,
        row_factory=dict_row,
        application_name="glycolens_gold_readonly_export",
        options="-c default_transaction_read_only=on -c statement_timeout=60000 -c lock_timeout=2000 -c idle_in_transaction_session_timeout=30000",
    ) as connection:
        with connection.transaction():
            connection.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            source = connection.execute("""SELECT current_database() AS database,
                current_setting('server_version') AS postgres_version,
                current_setting('transaction_read_only') AS read_only,
                current_timestamp AS observed_at,pg_current_snapshot()::text AS snapshot,
                has_table_privilege(current_user,'gold.recipes','UPDATE') AS account_has_write_privileges,
                (SELECT ssl FROM pg_stat_ssl WHERE pid=pg_backend_pid()) AS tls""").fetchone()
            if (
                source["database"] != "nutripartner"
                or source["read_only"] != "on"
                or source["tls"] is not True
            ):
                raise CatalogError("Source identity/read-only/TLS verification failed")
            if source["account_has_write_privileges"] and not allow_write_capable_readonly_session:
                raise CatalogError(
                    "Use a SELECT-only role or explicitly select the verified read-only-session exception"
                )
            output.mkdir(parents=True)
            manifest = {
                "format": FORMAT,
                "release_id": str(uuid4()),
                "source": {k: str(v) if isinstance(v, datetime) else v for k, v in source.items()},
                "created_at": datetime.now(timezone.utc).isoformat(),
                "datasets": {},
                "publication_approved": False,
                "serialization": "JSONL UTF-8; exact decimal strings; native JSON null/arrays; naive source timestamps preserved",
                "excluded": [
                    "customers",
                    "health records",
                    "pricing",
                    "source credentials",
                    "image binaries",
                    "image prompts",
                    "freeform lineage transformation text",
                ],
            }
            for dataset in DATASETS:
                with connection.cursor(name="catalog_" + dataset.name) as cursor:
                    cursor.itersize = 2000
                    cursor.execute(
                        dataset.sql + " ORDER BY " + ",".join("t." + field for field in dataset.key)
                    )
                    receipt = write_dataset(output, dataset.name, cursor)
                    manifest["datasets"][dataset.name] = receipt
                    print(
                        json.dumps(
                            {
                                "dataset": dataset.name,
                                "rows": receipt["rows"],
                                "compressed_bytes": receipt["compressed_bytes"],
                            }
                        ),
                        flush=True,
                    )
    # Only publish the manifest after the source transaction and connection close successfully.
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    review = {
        "format": "glycolens-catalog-review-v1",
        "release_id": manifest["release_id"],
        "package_fingerprint": fingerprint(manifest),
        "reviews": [],
    }
    (output / "review-template.json").write_text(json.dumps(review, indent=2), encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--allow-write-capable-readonly-session", action="store_true")
    args = parser.parse_args()
    try:
        manifest = export_package(
            args.output,
            allow_write_capable_readonly_session=args.allow_write_capable_readonly_session,
        )
        print(
            json.dumps(
                {
                    "release_id": manifest["release_id"],
                    "export_complete": True,
                    "publication_approved": False,
                }
            )
        )
    except Exception as exc:
        # Native errors can contain connection configuration: redact the entire diagnostic.
        print(
            json.dumps(
                {
                    "export_complete": False,
                    "error_type": type(exc).__name__,
                    "message": str(exc)
                    if isinstance(exc, CatalogError)
                    else "Source export failed; partial package has no completed manifest",
                }
            )
        )
        raise SystemExit(2) from None


if __name__ == "__main__":
    main()
