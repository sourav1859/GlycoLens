import pytest
import json
from pathlib import Path

from scripts.validation.provider_capacity import assess_metrics, application_headroom
from scripts.validation.inventory_local_recovery import directory_metadata
from scripts.validation.validate_recovery_preparation import assess_preparation


def metrics():
    return (
        "\n".join(
            f'{name}{{mountpoint="/data",device="authored"}} {value}'
            for name, value in (
                ("node_filesystem_size_bytes", 2000),
                ("node_filesystem_free_bytes", 1500),
                ("node_filesystem_avail_bytes", 1400),
                ("node_filesystem_readonly", 0),
                ("node_filesystem_device_error", 0),
            )
        )
        + "\npg_wal_size_mb 128\n"
    )


def test_complete_data_mount_snapshot_is_not_future_capacity_or_quota():
    result = assess_metrics(metrics())
    assert result["physical_snapshot_verified"]
    assert result["metrics"]["pg_wal_size_mb"] == 128
    assert not result["future_capacity_guaranteed"] and not result["provider_quota_inferred"]


@pytest.mark.parametrize(
    "mutation",
    ["root_only", "missing", "duplicate", "nan", "negative", "overfree", "readonly", "device"],
)
def test_incomplete_or_conflicting_physical_metrics_fail_closed(mutation):
    value = metrics()
    if mutation == "root_only":
        value = value.replace("/data", "/")
    elif mutation == "missing":
        value = "\n".join(
            s for s in value.splitlines() if not s.startswith("node_filesystem_free_bytes")
        )
    elif mutation == "duplicate":
        value += '\nnode_filesystem_avail_bytes{mountpoint="/data"} 1300'
    elif mutation == "nan":
        value = value.replace(" 1400", " NaN")
    elif mutation == "negative":
        value = value.replace(" 1400", " -1")
    elif mutation == "overfree":
        value = value.replace(" 1400", " 1900")
    elif mutation == "readonly":
        value = value.replace(
            'node_filesystem_readonly{mountpoint="/data",device="authored"} 0',
            'node_filesystem_readonly{mountpoint="/data",device="authored"} 1',
        )
    else:
        value = value.replace(
            'node_filesystem_device_error{mountpoint="/data",device="authored"} 0',
            'node_filesystem_device_error{mountpoint="/data",device="authored"} 1',
        )
    assert not assess_metrics(value)["physical_snapshot_verified"]


def test_pending_work_and_reserve_reduce_application_budget():
    result = application_headroom(retained=286056448, pending=4194304)
    assert result["additional_bytes"] == 9749248
    assert application_headroom(retained=300000000, pending=0)["additional_bytes"] == 0
    assert not application_headroom(retained=300000001, pending=0)["admission_possible"]
    with pytest.raises(ValueError):
        application_headroom(retained=True, pending=0)


def test_local_inventory_returns_counts_without_names_or_contents(tmp_path):
    private = tmp_path / "authored-private-name.json"
    private.write_text("AUTHORED_SECRET_DO_NOT_EXPORT")
    result = directory_metadata(tmp_path)
    assert result == dict(present=True, files=1, bytes=private.stat().st_size)
    assert "AUTHORED" not in str(result) and "private" not in str(result)
    assert directory_metadata(tmp_path / "absent")["present"] is False


@pytest.mark.parametrize(
    "mutation",
    [
        "none",
        "omit",
        "optional",
        "promote",
        "copy",
        "restore",
        "write",
        "wrong_target",
        "empty",
        "extra",
    ],
)
def test_preparation_cannot_be_promoted_or_hide_unavailable_components(mutation):
    root = Path(__file__).resolve().parents[2]
    value = json.loads((root / "config/managed-recovery-scope.json").read_text())
    if mutation == "none":
        result = assess_preparation(value)
        assert not result["restore_ready"] and not result["recovery_complete"]
        assert "off_device_destination" in result["unresolved"]
        return
    if mutation == "omit":
        value["components"].pop()
    elif mutation == "optional":
        value["components"][0]["required"] = False
    elif mutation == "promote":
        value["components"][0]["state"] = "PASS"
    elif mutation == "copy":
        value["off_device_copy_executed"] = True
    elif mutation == "restore":
        value["full_restore_executed"] = True
    elif mutation == "write":
        value["provider_changes"] = True
    elif mutation == "wrong_target":
        value["source_target_verified"] = False
    elif mutation == "empty":
        value["components"][0]["state"] = "EMPTY_AT_CAPTURE"
    else:
        value["unreviewed_secret"] = "authored-private-placeholder"
    with pytest.raises(ValueError):
        assess_preparation(value)
