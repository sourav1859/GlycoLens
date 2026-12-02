"""Reviewed local operator control; never invoked by a browser or profile metadata.

Disable durable execution first, then set the environment flag false and recreate
the single worker. Enabling requires the separate reviewed rollout switch below.
This helper neither changes OAuth nor deletes retained research history.
"""

import argparse
import os

from backend.app.core.settings import load_local_configuration
from backend.app.db import transport
from backend.app.db.trusted import server_headers

TARGET = "https://ecynkzptuslkuhjikzfc.supabase.co"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", choices=("disabled", "enabled"), required=True)
    parser.add_argument("--reviewed-pilot-activation", action="store_true")
    args = parser.parse_args()
    load_local_configuration()
    if os.environ.get("SUPABASE_URL", "").rstrip("/") != TARGET:
        raise RuntimeError("Unexpected managed development target")
    enabled = args.state == "enabled"
    if enabled and (
        not args.reviewed_pilot_activation
        or os.environ.get("GLYCOLENS_DEXCOM_FORECAST_ENABLED", "false").lower() != "true"
    ):
        raise RuntimeError("Reviewed rollout and separate environment flag are required")
    response = transport.request(
        "POST",
        TARGET + "/rest/v1/rpc/app_set_sandbox_forecast_control",
        headers=server_headers(),
        json={"p_enabled": enabled},
        timeout=20,
    )
    if response.is_error:
        raise RuntimeError(
            "Durable control unavailable: stop workers, keep execution off and reconcile storage"
        )
    value = response.json()
    print(
        "Durable execution "
        + ("enabled" if value["enabled"] else "disabled")
        + "; epoch rotated. OAuth and history preserved."
    )


if __name__ == "__main__":
    main()
