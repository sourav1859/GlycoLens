"""Read-only real HTTP access checks for the private full catalog archive."""

import json

import httpx

from backend.app.services.catalog.contracts import CatalogError
from scripts.catalog.archive import ArchiveClient
from scripts.dev.cloud_preflight import read_configuration, validate_identity


def main():
    values = read_configuration()
    validate_identity(values)
    snapshot = "7572632e-aac2-4647-8588-cd7dd878e5a3"
    key = values["SUPABASE_ANON_KEY"]
    headers = {"apikey": key}
    if not key.startswith("sb_publishable_"):
        headers["Authorization"] = "Bearer " + key
    operations = {
        "catalog_archive_begin": {"p_manifest": {}, "p_fingerprint": "a" * 64},
        "catalog_archive_batch": {"p_snapshot": snapshot, "p_dataset": "recipes", "p_rows": []},
        "catalog_archive_read": {
            "p_snapshot": snapshot,
            "p_dataset": "recipes",
            "p_after": 0,
            "p_limit": 1,
        },
        "catalog_archive_seal": {"p_snapshot": snapshot, "p_verification": {}},
    }
    checks = {}
    with httpx.Client(base_url=values["SUPABASE_URL"], headers=headers, timeout=30) as public:
        for operation, payload in operations.items():
            response = public.post("/rest/v1/rpc/" + operation, json=payload)
            checks["anonymous_" + operation + "_denied"] = response.status_code in {401, 403, 404}
        response = public.get(
            "/rest/v1/recipes?select=id&limit=1", headers={"Accept-Profile": "catalog_source"}
        )
        checks["archive_schema_unexposed"] = response.status_code in {401, 403, 404, 406}
    private = ArchiveClient(values)
    try:
        result = private.call("catalog_archive_read", operations["catalog_archive_read"])
        checks["server_bounded_read_allowed"] = isinstance(result, list) and len(result) == 1
    finally:
        private.close()
    if not all(checks.values()):
        raise CatalogError("Archive HTTP access check failed")
    print(json.dumps({"read_only_http_checks": checks, "writes": 0}))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"archive_http_checks": "FAIL", "error_type": type(exc).__name__}))
        raise SystemExit(2) from None
