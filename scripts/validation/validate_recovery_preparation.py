"""Check preparation completeness without turning inventory into recovery proof."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KEYS = {
    "database_full_export",
    "hosted_settings",
    "application_secrets",
    "dexcom_keyring",
    "owned_source_files",
    "serving_models_and_runtime",
    "storage_objects",
    "edge_functions",
    "deletion_reconciliation",
    "off_device_destination",
    "isolated_restore_target",
}


def assess_preparation(value):
    expected = {
        "schema_version",
        "purpose",
        "source_target_verified",
        "captured_date",
        "components",
        "full_restore_executed",
        "off_device_copy_executed",
        "provider_changes",
        "chrome",
    }
    if set(value) != expected:
        raise ValueError("preparation field allowlist differs")
    if (
        value.get("schema_version") != "managed-recovery-preparation-1"
        or value.get("purpose") != "INVENTORY_AND_PREPARATION_ONLY"
        or value.get("source_target_verified") is not True
        or value.get("full_restore_executed") is not False
        or value.get("off_device_copy_executed") is not False
        or value.get("provider_changes") is not False
    ):
        raise ValueError("read-only preparation scope required")
    components = value["components"]
    if len(components) != len(KEYS) or {c["key"] for c in components} != KEYS:
        raise ValueError("all recovery components required")
    states = {
        "NOT_VERIFIED",
        "LOCAL_ONLY",
        "LOCAL_AUTHORED_CHECK_PASSED",
        "METADATA_ONLY",
        "EMPTY_AT_CAPTURE",
        "NOT_AVAILABLE",
    }
    for c in components:
        if (
            set(c) != {"key", "required", "state", "need"}
            or c["required"] is not True
            or c["state"] not in states
            or not c["need"].strip()
        ):
            raise ValueError("explicit required state and dependency required")
        if c["state"] == "EMPTY_AT_CAPTURE" and c["key"] not in {
            "storage_objects",
            "edge_functions",
        }:
            raise ValueError("required assets cannot be relabelled empty")
    return dict(
        status="PASS_RECOVERY_PREPARATION_STRUCTURE_ONLY",
        components=len(components),
        recovery_complete=False,
        transfer_ready=False,
        restore_ready=False,
        unresolved=[c["key"] for c in components if c["state"] != "EMPTY_AT_CAPTURE"],
        empty_at_capture=[c["key"] for c in components if c["state"] == "EMPTY_AT_CAPTURE"],
        limitation="Local/authored/metadata checks and empty services do not prove a managed or off-device restore.",
    )


def main():
    value = json.loads((ROOT / "config/managed-recovery-scope.json").read_text())
    result = assess_preparation(value)
    (ROOT / "docs/testing/managed-recovery-preparation-validation.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    print(json.dumps(result))


if __name__ == "__main__":
    main()
