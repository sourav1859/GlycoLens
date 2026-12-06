"""Read-only, zero-row schema check. No accounts or application records are changed."""

import json
import os
from backend.app.core.settings import load_local_configuration
from backend.app.db import transport
from backend.app.db.trusted import server_headers
from backend.app.services.inference.activity import TABLES

TARGET = "https://ecynkzptuslkuhjikzfc.supabase.co"


def main():
    load_local_configuration()
    if os.environ.get("SUPABASE_URL", "").rstrip("/") != TARGET:
        raise RuntimeError("Unexpected managed development target")
    projections = list(TABLES.values()) + [
        (
            "forecast_request_groups",
            "request_id,origin,state,meals:input->meals,model:input->model_identity",
        ),
        ("context_comparison_variants", "request_id,state,definition"),
        ("source_sessions", "id,mode"),
    ]
    checked = 0
    for table, fields in projections:
        response = transport.request(
            "GET",
            TARGET + f"/rest/v1/{table}?select={fields}&limit=0",
            headers=server_headers(),
            timeout=20,
        )
        if response.status_code != 200 or response.json() != []:
            raise RuntimeError(
                f"Zero-row schema projection rejected ({response.status_code}); response omitted"
            )
        checked += 1
    print(
        json.dumps(
            dict(
                zero_row_projections_passed=checked,
                existing_records_returned=0,
                external_mutations=0,
                inference_calls=0,
            )
        )
    )


if __name__ == "__main__":
    main()
