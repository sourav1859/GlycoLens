"""Read-only hosted RPC exposure checks; no test users or catalog rows created."""

import json

import httpx

from backend.app.services.catalog.contracts import CatalogError
from scripts.catalog.import_release import cloud_rpc
from scripts.dev.cloud_preflight import read_configuration, validate_identity


def main():
    values = read_configuration()
    validate_identity(values)
    payload = {"p_query": "Synthetic catalog acceptance", "p_kind": "recipe", "p_after": None}
    result = cloud_rpc(values, "catalog_search", payload)
    checks = {"server_rpc_read": "PASS" if isinstance(result, list) else "FAIL"}
    key = values["SUPABASE_ANON_KEY"]
    headers = {"apikey": key}
    if not key.startswith("sb_publishable_"):
        headers["Authorization"] = "Bearer " + key
    response = httpx.post(
        values["SUPABASE_URL"].rstrip("/") + "/rest/v1/rpc/catalog_search",
        headers=headers,
        json=payload,
        timeout=20,
    )
    checks["anonymous_rpc_denied"] = "PASS" if response.status_code in (401, 403, 404) else "FAIL"
    if any(v != "PASS" for v in checks.values()):
        raise CatalogError("Hosted RPC boundary check failed")
    print(json.dumps({"cloud_read_only_checks": checks, "writes": 0}))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"cloud_checks": "FAIL", "error_type": type(exc).__name__}))
        raise SystemExit(2) from None
