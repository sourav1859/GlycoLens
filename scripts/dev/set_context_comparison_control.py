"""Explicit reviewed operator control, separate from Dexcom and old forecasts.

Disable the durable control before changing the worker environment. An epoch
change prevents unfinished batches from resuming; retained successes stay readable. An
in-flight native computation is not cancelled and cannot commit after disable.
"""

import argparse
import os
from uuid import UUID
from backend.app.core.settings import load_local_configuration
from backend.app.db import transport
from backend.app.db.trusted import server_headers

TARGET = "https://ecynkzptuslkuhjikzfc.supabase.co"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", choices=("enabled", "disabled"), required=True)
    parser.add_argument("--reviewed-pilot-activation", action="store_true")
    args = parser.parse_args()
    load_local_configuration()
    if os.environ.get("SUPABASE_URL", "").rstrip("/") != TARGET:
        raise RuntimeError("Unexpected managed development target")
    enabled = args.state == "enabled"
    owners = []
    if enabled:
        owners = sorted(
            {
                str(UUID(v.strip()))
                for v in os.environ.get("GLYCOLENS_CONTEXT_COMPARISON_USERS", "").split(",")
                if v.strip()
            }
        )
        if (
            not args.reviewed_pilot_activation
            or os.environ.get("GLYCOLENS_CONTEXT_COMPARISON_ENABLED", "false").lower() != "true"
            or not 1 <= len(owners) <= 2
        ):
            raise RuntimeError(
                "Reviewed activation, environment flag and bounded disposable allowlist required"
            )
    response = transport.request(
        "POST",
        TARGET + "/rest/v1/rpc/app_set_context_comparison_control",
        headers=server_headers(),
        json={"p_enabled": enabled, "p_users": owners},
        timeout=20,
    )
    if response.is_error:
        raise RuntimeError(
            "Control update unavailable; keep the worker flag off and reconcile durable status"
        )
    value = response.json()
    print(
        f"Comparison control {'enabled' if value['enabled'] else 'disabled'}; owners {value['owner_count']}. Epoch rotated; saved results retained. Owners can explicitly close unfinished batches."
    )


if __name__ == "__main__":
    main()
