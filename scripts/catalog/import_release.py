"""Dry-run by default. Import only reviewed records into the exact cloud target."""

import argparse
from collections import Counter
import json
from pathlib import Path
from uuid import UUID, uuid5

import httpx

from backend.app.services.catalog.contracts import CatalogError, entries_digest
from scripts.catalog.package import verify_package
from scripts.catalog.validate import compile_review
from scripts.dev.cloud_preflight import read_configuration, validate_identity


def prepared_release(root: Path, review: dict):
    entries = compile_review(root, review)
    if not entries:
        raise CatalogError("No independently reviewed records: import and activation are blocked")
    manifest = verify_package(root)
    digest = entries_digest(entries)
    release_id = str(uuid5(UUID(manifest["release_id"]), digest))
    return entries, {
        "p_release": release_id,
        "p_package": review["package_fingerprint"],
        "p_digest": digest,
        "p_count": len(entries),
        "p_counts": dict(Counter(e["kind"] for e in entries)),
    }


def cloud_rpc(values, name, payload):
    validate_identity(values)
    modern = values.get("SUPABASE_SECRET_KEY", "").strip()
    key = modern or values.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    if not key:
        raise CatalogError("Private server credentials are required")
    headers = {"apikey": key}
    if not modern:
        headers["Authorization"] = "Bearer " + key
    try:
        response = httpx.post(
            values["SUPABASE_URL"].rstrip("/") + "/rest/v1/rpc/" + name,
            headers=headers,
            json=payload,
            timeout=60,
        )
        if response.is_error:
            raise CatalogError(
                "Cloud operation rejected; inspect redacted release status before retry"
            )
        return response.json()
    except (httpx.HTTPError, ValueError):
        raise CatalogError(
            "Cloud operation unavailable; retry the same immutable release"
        ) from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("--allow-cloud", action="store_true")
    parser.add_argument(
        "--activate",
        action="store_true",
        help="Only after application acceptance; separate from importing/sealing",
    )
    args = parser.parse_args()
    try:
        entries, receipt = prepared_release(
            args.package, json.loads(args.review.read_text(encoding="utf-8"))
        )
        values = read_configuration()
        validate_identity(values)
        if args.activate and not args.allow_cloud:
            raise CatalogError("Activation requires explicit cloud intent")
        print(json.dumps({"dry_run": not args.allow_cloud, **receipt}))
        if not args.allow_cloud:
            return
        state = cloud_rpc(values, "catalog_begin_release", receipt)
        if state["status"] == "draft":
            for start in range(0, len(entries), 250):
                total = cloud_rpc(
                    values,
                    "catalog_import_batch",
                    {"p_release": receipt["p_release"], "p_entries": entries[start : start + 250]},
                )
                print(json.dumps({"imported_entries": total}), flush=True)
        sealed = cloud_rpc(values, "catalog_seal_release", {"p_release": receipt["p_release"]})
        print(json.dumps(sealed))
        if args.activate:
            cloud_rpc(values, "catalog_activate_release", {"p_release": receipt["p_release"]})
            print(json.dumps({"active_release": receipt["p_release"]}))
    except (CatalogError, ValueError, OSError) as exc:
        print(
            json.dumps(
                {
                    "import": "BLOCKED",
                    "error_type": type(exc).__name__,
                    "message": str(exc)
                    if isinstance(exc, CatalogError)
                    else "Invalid private input",
                }
            )
        )
        raise SystemExit(2) from None


if __name__ == "__main__":
    main()
