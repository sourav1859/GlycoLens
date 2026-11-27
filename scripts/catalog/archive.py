"""Complete private cloud archive. Dry-run by default; never activates app foods."""

import argparse
import hashlib
import json
from pathlib import Path
import time

import httpx

from backend.app.services.catalog.contracts import CatalogError, fingerprint
from scripts.catalog.archive_schema import ORDER
from scripts.catalog.package import (
    encoded_row,
    read_dataset,
    validate_relationships,
    verify_package,
)
from scripts.dev.cloud_preflight import read_configuration, validate_identity

ROOT = Path(__file__).resolve().parents[2]


def archive_batches(rows, *, after=0, max_rows=1000, max_bytes=600000):
    batch, size = [], 2
    for ordinal, row in enumerate(rows, 1):
        if ordinal <= after:
            continue
        value = {**row, "_ordinal": ordinal}
        length = len(encoded_row(value))
        if length + 2 > max_bytes:
            raise CatalogError("Source row exceeds bounded archive transport")
        if batch and (len(batch) >= max_rows or size + length > max_bytes):
            yield batch
            batch, size = [], 2
        batch.append(value)
        size += length
    if batch:
        yield batch


def verify_rows(rows, expected):
    digest = hashlib.sha256()
    count = size = 0
    for row in rows:
        raw = encoded_row(row)
        digest.update(raw)
        count += 1
        size += len(raw)
    actual = {"rows": count, "raw_bytes": size, "raw_sha256": digest.hexdigest()}
    if any(actual[k] != expected[k] for k in actual):
        raise CatalogError("Cloud content differs from the original export")
    return actual


class ArchiveClient:
    def __init__(self, values):
        validate_identity(values)
        modern = values.get("SUPABASE_SECRET_KEY", "").strip()
        key = modern or values.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
        if not key:
            raise CatalogError("Private server credentials required")
        headers = {"apikey": key}
        if not modern:
            headers["Authorization"] = "Bearer " + key
        self.client = httpx.Client(
            base_url=values["SUPABASE_URL"].rstrip("/") + "/rest/v1/rpc/",
            headers=headers,
            timeout=90,
        )

    def close(self):
        self.client.close()

    def call(self, name, payload):
        if name not in {
            "catalog_archive_begin",
            "catalog_archive_batch",
            "catalog_archive_read",
            "catalog_archive_seal",
        }:
            raise CatalogError("Unknown archive operation")
        for attempt in range(3):
            try:
                response = self.client.post(name, json=payload)
            except httpx.HTTPError:
                if attempt == 2:
                    raise CatalogError(
                        "Archive connection failed; resume the same snapshot"
                    ) from None
            else:
                if response.status_code < 400:
                    return response.json()
                if response.status_code not in {429, 502, 503, 504} or attempt == 2:
                    # Do not disclose raw SQL errors, row contents or credentials.
                    raise CatalogError(
                        "Archive operation rejected (HTTP " + str(response.status_code) + ")"
                    )
            time.sleep(attempt + 1)


def cloud_rows(client, snapshot, dataset):
    after = 0
    while True:
        rows = client.call(
            "catalog_archive_read",
            {"p_snapshot": snapshot, "p_dataset": dataset, "p_after": after, "p_limit": 1000},
        )
        if not rows:
            break
        yield from rows
        after += len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--allow-cloud", action="store_true")
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.output.resolve().is_relative_to((ROOT / ".cache").resolve()):
        raise CatalogError("Keep archive receipts private under .cache")
    receipt = validate_relationships(args.package)
    manifest = verify_package(args.package)
    values = read_configuration()
    validate_identity(values)
    print(json.dumps({"dry_run": not args.allow_cloud, **receipt}), flush=True)
    if not args.allow_cloud:
        return
    client = ArchiveClient(values)
    verification = {}
    try:
        state = client.call(
            "catalog_archive_begin",
            {"p_manifest": manifest, "p_fingerprint": fingerprint(manifest)},
        )
        snapshot = manifest["release_id"]
        for dataset in ORDER:
            if state["status"] == "loading" and not args.verify_only:
                after = state["datasets"][dataset]["loaded_rows"]
                last_report = time.monotonic()
                for batch in archive_batches(read_dataset(args.package, dataset), after=after):
                    progress = client.call(
                        "catalog_archive_batch",
                        {"p_snapshot": snapshot, "p_dataset": dataset, "p_rows": batch},
                    )
                    if time.monotonic() - last_report > 20:
                        print(json.dumps({"dataset": dataset, **progress}), flush=True)
                        last_report = time.monotonic()
            verification[dataset] = verify_rows(
                cloud_rows(client, snapshot, dataset), manifest["datasets"][dataset]
            )
            # Persist only fully verified datasets; an interrupted run can safely repeat.
            args.output.write_text(
                json.dumps(
                    {"snapshot_id": snapshot, "status": "verifying", "datasets": verification},
                    indent=2,
                ),
                encoding="utf-8",
            )
            print(
                json.dumps(
                    {
                        "dataset": dataset,
                        "verified_rows": verification[dataset]["rows"],
                        "sha256_matches": True,
                    }
                ),
                flush=True,
            )
        sealed = client.call(
            "catalog_archive_seal", {"p_snapshot": snapshot, "p_verification": verification}
        )
        result = {
            **sealed,
            "package_fingerprint": fingerprint(manifest),
            "datasets": verification,
            "application_activation_changed": False,
        }
        args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps({k: v for k, v in result.items() if k != "datasets"}), flush=True)
    finally:
        client.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(
            json.dumps(
                {
                    "archive": "FAIL",
                    "error_type": type(exc).__name__,
                    "message": str(exc)
                    if isinstance(exc, CatalogError)
                    else "Private input or connection failed",
                }
            )
        )
        raise SystemExit(2) from None
