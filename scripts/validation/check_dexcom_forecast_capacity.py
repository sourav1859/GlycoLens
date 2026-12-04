"""Read-only managed-dev physical telemetry; retain selected aggregate values only."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re

import httpx

from backend.app.core.settings import load_local_configuration
from scripts.validation.provider_capacity import assess_metrics


def main():
    load_local_configuration()
    base = os.environ["SUPABASE_URL"].rstrip("/")
    assert base == "https://ecynkzptuslkuhjikzfc.supabase.co"
    key = os.environ.get("SUPABASE_SECRET_KEY") or os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    response = httpx.get(
        base + "/customer/v1/privileged/metrics", auth=("service_role", key), timeout=30
    )
    result = dict(
        captured_at=datetime.now(timezone.utc).isoformat(),
        http_status=response.status_code,
        source="Supabase Metrics API",
        selected_metrics=[],
        physical_headroom_established=False,
    )
    if response.status_code == 200:
        for line in response.text.splitlines():
            if line.startswith("#") or not line.strip():
                continue
            name = re.split(r"[{\s]", line, maxsplit=1)[0]
            if name in {
                "node_filesystem_size_bytes",
                "node_filesystem_free_bytes",
                "node_filesystem_avail_bytes",
                "pg_wal_size_mb",
            }:
                value = float(line.rsplit(" ", 1)[1])
                mount = re.search(r'mountpoint="([^"]+)"', line)
                result["selected_metrics"].append(
                    dict(name=name, value=value, **({"mountpoint": mount[1]} if mount else {}))
                )
        result["data_filesystem_assessment"] = assess_metrics(response.text)
        result["physical_headroom_established"] = result["data_filesystem_assessment"][
            "physical_snapshot_verified"
        ]
        result["available_metric_names"] = sorted(
            {
                re.split(r"[{\s]", line, maxsplit=1)[0]
                for line in response.text.splitlines()
                if line.strip()
                and not line.startswith("#")
                and re.search("disk|filesystem|wal|xlog", line.split("{")[0])
            }
        )
    path = Path(__file__).resolve().parents[2] / ".cache/gl25-physical-capacity.json"
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
