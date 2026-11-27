"""Guarded, resumable full discovery import; dry-run and no activation by default."""

import argparse
from collections import Counter
import json
from pathlib import Path
import time
from uuid import UUID, uuid5

import httpx

from backend.app.services.catalog.contracts import CatalogError, entries_digest, fingerprint
from scripts.catalog.rehearse_discovery import json_rows
from scripts.dev.cloud_preflight import read_configuration, validate_identity

OPERATIONS = {
    "catalog_begin_release",
    "catalog_import_batch",
    "catalog_seal_release",
    "catalog_discovery_begin",
    "catalog_discovery_batch",
    "catalog_discovery_seal",
    "catalog_activate_bundle",
    "catalog_discovery_status",
}


class DiscoveryClient:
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
        if name not in OPERATIONS:
            raise CatalogError("Unknown discovery operator operation")
        for attempt in range(3):
            try:
                response = self.client.post(name, json=payload)
            except httpx.HTTPError:
                if attempt == 2:
                    raise CatalogError(
                        "Catalog connection failed; retry the same immutable package"
                    ) from None
            else:
                if response.status_code < 400:
                    return response.json()
                if response.status_code not in {429, 502, 503, 504} or attempt == 2:
                    raise CatalogError(
                        "Catalog operator request rejected (HTTP " + str(response.status_code) + ")"
                    )
            time.sleep(attempt + 1)


def load_artifacts(root):
    receipt = json.loads((root / "compiled.json").read_text(encoding="utf-8"))
    canonical = list(json_rows(root / "canonical.jsonl.gz"))
    discovery = list(json_rows(root / "discovery.jsonl.gz"))
    for row in [*canonical, *discovery]:
        if fingerprint({k: v for k, v in row.items() if k != "fingerprint"}) != row["fingerprint"]:
            raise CatalogError("Compiled payload fingerprint mismatch")
    if (
        entries_digest(canonical) != receipt["serving"]["p_digest"]
        or entries_digest(discovery) != receipt["digest"]
    ):
        raise CatalogError("Compiled artifact digest mismatch")
    if (
        dict(Counter(r["kind"] for r in discovery)) != receipt["counts"]
        or dict(Counter(r["kind"] for r in canonical)) != receipt["serving"]["p_counts"]
    ):
        raise CatalogError("Compiled count mismatch")
    return receipt, canonical, discovery


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("compiled", type=Path)
    p.add_argument("--browse-only", action="store_true")
    p.add_argument("--allow-cloud", action="store_true")
    p.add_argument("--activate", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    root = Path(__file__).resolve().parents[2]
    if not a.compiled.resolve().is_relative_to(
        root / ".cache"
    ) or not a.output.resolve().is_relative_to(root / ".cache"):
        raise CatalogError("Private artifacts required")
    d, canonical, rows = load_artifacts(a.compiled)
    baseline = json.loads((a.compiled / "baseline.json").read_text(encoding="utf-8"))
    serving = baseline["active_release"] if a.browse_only else d["serving"]["p_release"]
    bundle = str(uuid5(UUID(d["index_id"]), serving))
    values = read_configuration()
    validate_identity(values)
    if a.activate and not a.allow_cloud:
        raise CatalogError("Activation requires explicit cloud intent")
    print(
        json.dumps(
            {
                "dry_run": not a.allow_cloud,
                "bundle": bundle,
                "serving_release": serving,
                "counts": d["counts"],
            }
        ),
        flush=True,
    )
    if not a.allow_cloud:
        return
    client = DiscoveryClient(values)
    try:
        if not a.browse_only:
            state = client.call("catalog_begin_release", d["serving"])
            if state["status"] == "draft":
                for i in range(0, len(canonical), 250):
                    client.call(
                        "catalog_import_batch",
                        {"p_release": serving, "p_entries": canonical[i : i + 250]},
                    )
                    if i % 2500 == 0:
                        print(
                            json.dumps({"canonical_loaded_through": min(i + 250, len(canonical))}),
                            flush=True,
                        )
            client.call("catalog_seal_release", {"p_release": serving})
        state = client.call(
            "catalog_discovery_begin",
            {
                "p_release": bundle,
                "p_index": d["index_id"],
                "p_snapshot": d["source_snapshot"],
                "p_serving": serving,
                "p_policy": d["policy"],
                "p_digest": d["digest"],
                "p_counts": d["counts"],
                "p_package": d["package_fingerprint"],
            },
        )
        if state["index_status"] == "draft":
            for i in range(0, len(rows), 250):
                client.call(
                    "catalog_discovery_batch",
                    {"p_index": d["index_id"], "p_rows": rows[i : i + 250]},
                )
                if i % 5000 == 0:
                    print(
                        json.dumps({"discovery_loaded_through": min(i + 250, len(rows))}),
                        flush=True,
                    )
        sealed = client.call("catalog_discovery_seal", {"p_release": bundle})
        if a.activate:
            client.call("catalog_activate_bundle", {"p_release": bundle})
        result = {
            "bundle": bundle,
            "serving_release": serving,
            "seal": sealed,
            "activated": a.activate,
            "cloud_status": client.call("catalog_discovery_status", {}) if a.activate else None,
        }
        a.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps({"sealed": True, "activated": a.activate, "bundle": bundle}), flush=True)
    finally:
        client.close()


if __name__ == "__main__":
    main()
