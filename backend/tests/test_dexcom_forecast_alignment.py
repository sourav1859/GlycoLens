"""Independently authored source-time admission oracles; no provider captures."""

from datetime import datetime, timedelta, timezone
from copy import deepcopy
from zoneinfo import ZoneInfo
from uuid import uuid4

import pytest

from backend.app.services.integrations.dexcom.forecast_alignment import prepare_history

ORIGIN = datetime(2026, 10, 12, 19, tzinfo=timezone.utc)
CAPTURE = ORIGIN + timedelta(minutes=10)


def authored(offset=0):
    return [
        dict(
            id=str(uuid4()),
            provider_id=str(uuid4()),
            version=1,
            recorded_at=(
                ORIGIN - timedelta(minutes=5 * i) + timedelta(seconds=offset if i else 0)
            ).isoformat(),
            imported_at=CAPTURE.isoformat(),
            first_seen_at=CAPTURE.isoformat(),
            kind="egv",
            deleted=False,
            content_hash=f"authored-{i}",
            normalized=dict(quality="exact", glucose_mg_dl=110 + i, unit="mg/dL"),
        )
        for i in range(23, -1, -1)
    ]


@pytest.mark.parametrize("offset", [-30, -0.001, 0, 0.001, 30])
def test_inclusive_alignment_preserves_raw_and_canonical_times(offset):
    rows = authored(offset)
    value = prepare_history(rows, CAPTURE)
    assert value["history_ready"] and value["usable_samples"] == 24
    assert value["origin"] == ORIGIN.isoformat()
    assert value["history"][0]["raw_time"] == rows[0]["recorded_at"]
    assert value["history"][0]["offset_seconds"] == offset
    assert value["history"][0]["model_time"] == (ORIGIN - timedelta(minutes=115)).isoformat()


@pytest.mark.parametrize("offset", [-30.001, 30.001])
def test_outside_tolerance_is_not_filled(offset):
    value = prepare_history(authored(offset), CAPTURE)
    assert not value["history_ready"] and value["usable_samples"] == 1


@pytest.mark.parametrize(
    "mutation", ["missing", "censored", "late", "future", "duplicate", "ambiguous", "deleted"]
)
def test_bad_observations_never_become_model_values(mutation):
    rows = authored()
    if mutation == "missing":
        rows.pop(3)
    if mutation == "censored":
        rows[3]["normalized"] = dict(quality="censored_low", glucose_mg_dl=None)
    if mutation == "late":
        rows[3]["imported_at"] = (CAPTURE + timedelta(seconds=1)).isoformat()
    if mutation == "future":
        rows[3]["recorded_at"] = (CAPTURE + timedelta(seconds=1)).isoformat()
    if mutation == "duplicate":
        rows.append(dict(rows[3]))
    if mutation == "ambiguous":
        rows.append({**rows[3], "id": str(uuid4()), "provider_id": str(uuid4())})
    if mutation == "deleted":
        rows[3]["deleted"] = True
    assert not prepare_history(rows, CAPTURE)["history_ready"]


def test_empty_and_stale_context_do_not_admit():
    assert not prepare_history([], CAPTURE)["history_ready"]
    assert (
        "SOURCE_TOO_OLD"
        in prepare_history(authored(), ORIGIN + timedelta(hours=48, seconds=1))["reasons"]
    )
    assert prepare_history(authored(), ORIGIN + timedelta(hours=48))["history_ready"]


@pytest.mark.parametrize("value", [None, True, float("nan"), float("inf"), 39, 401])
def test_invalid_values_are_not_model_observations(value):
    rows = authored()
    rows[3]["normalized"]["glucose_mg_dl"] = value
    assert not prepare_history(rows, CAPTURE)["history_ready"]


def test_wrong_units_are_not_relabelled():
    rows = authored()
    rows[3]["normalized"]["unit"] = "mmol/L"
    assert not prepare_history(rows, CAPTURE)["history_ready"]


@pytest.mark.parametrize("delta", [timedelta(seconds=55, milliseconds=154), timedelta(days=20)])
def test_nonrounded_origin_and_input_order_are_preserved(delta):
    rows = authored()
    for row in rows:
        for field in ("recorded_at", "imported_at", "first_seen_at"):
            row[field] = (datetime.fromisoformat(row[field]) + delta).isoformat()
    capture = CAPTURE + delta
    value = prepare_history(rows, capture)
    assert value["history_ready"] and value["origin"] == (ORIGIN + delta).isoformat()
    assert prepare_history(list(reversed(rows)), capture)["input_digest"] == value["input_digest"]


def test_48_hour_millisecond_boundary_is_explicit():
    assert (
        "SOURCE_TOO_OLD"
        in prepare_history(authored(), ORIGIN + timedelta(hours=48, milliseconds=1))["reasons"]
    )


def test_digest_changes_for_policy_and_raw_provenance():
    rows = authored()
    first = prepare_history(rows, CAPTURE)
    rows[2]["content_hash"] = "authored-correction"
    assert prepare_history(rows, CAPTURE)["input_digest"] != first["input_digest"]
    rows[2]["content_hash"] = "authored-2"
    assert (
        prepare_history(rows, CAPTURE, tolerance_seconds=29)["input_digest"]
        != first["input_digest"]
    )


@pytest.mark.parametrize("change", ["version", "value"])
def test_meaningful_history_change_alters_identity(change):
    rows = authored()
    first = prepare_history(rows, CAPTURE)["input_digest"]
    if change == "version":
        rows[3]["version"] = 2
    else:
        rows[3]["normalized"]["glucose_mg_dl"] += 1
    assert prepare_history(rows, CAPTURE)["input_digest"] != first


def test_latest_origin_is_exact_past_and_available_at_capture():
    rows = authored()
    rows.append(
        {
            **rows[-1],
            "id": str(uuid4()),
            "provider_id": str(uuid4()),
            "recorded_at": (ORIGIN + timedelta(minutes=5)).isoformat(),
            "normalized": dict(quality="censored_high", glucose_mg_dl=None),
        }
    )
    assert prepare_history(rows, CAPTURE)["origin"] == ORIGIN.isoformat()


@pytest.mark.parametrize("minutes", [10, 60])
def test_many_total_records_never_hide_a_gap(minutes):
    rows = authored()
    rows = [r for i, r in enumerate(rows) if not 4 <= i < 4 + minutes // 5 - 1]
    for i in range(24, 24 + 264 - len(rows)):
        rows.append({**deepcopy(rows[0]), "id": str(uuid4()), "provider_id": str(uuid4()),
                     "recorded_at": (ORIGIN - timedelta(minutes=5*i)).isoformat()})
    assert len(rows) == 264
    prepared = prepare_history(rows, CAPTURE)
    assert not prepared["history_ready"] and "MISSING_SLOT" in prepared["reasons"]


def test_current_correction_projection_is_order_invariant_and_keeps_frozen_old_input():
    from backend.app.services.integrations.dexcom.normalization import current_records
    rows = authored()
    frozen = deepcopy(prepare_history(rows, CAPTURE))
    correction = deepcopy(rows[3])
    correction.update(id=str(uuid4()), version=2, content_hash="authored-correction")
    correction["normalized"]["glucose_mg_dl"] = 123
    revised = rows + [correction]
    first = prepare_history(current_records(revised), CAPTURE)
    second = prepare_history(current_records(list(reversed(revised))), CAPTURE)
    assert first["history_ready"] and first == second
    assert first["input_digest"] != frozen["input_digest"]
    assert frozen == prepare_history(rows, CAPTURE)
    correction["deleted"] = True
    assert not prepare_history(current_records(revised), CAPTURE)["history_ready"]


@pytest.mark.parametrize("iso", ["2026-03-08T08:00:55.154+00:00", "2026-11-01T07:00:55.154+00:00"])
def test_dst_transitions_keep_24_distinct_utc_slots(iso):
    origin = datetime.fromisoformat(iso)
    rows = authored()
    for i, row in enumerate(rows):
        row["recorded_at"] = (origin-timedelta(minutes=5*(23-i))).astimezone(ZoneInfo("America/New_York")).isoformat()
        row["imported_at"] = row["first_seen_at"] = (origin+timedelta(minutes=1)).isoformat()
    prepared = prepare_history(rows, origin+timedelta(minutes=1))
    assert prepared["history_ready"] and datetime.fromisoformat(prepared["origin"]) == origin
    grid = [datetime.fromisoformat(r["model_time"]) for r in prepared["history"]]
    assert len(set(grid)) == 24
    assert all(b-a == timedelta(minutes=5) for a,b in zip(grid, grid[1:]))


@pytest.mark.parametrize("field", ["imported_at", "first_seen_at"])
def test_information_unknown_at_capture_is_excluded(field):
    rows = authored()
    rows[3][field] = (CAPTURE + timedelta(milliseconds=1)).isoformat()
    assert not prepare_history(rows, CAPTURE)["history_ready"]


def test_out_of_window_backfill_does_not_change_model_input_or_frozen_facts():
    rows = authored()
    first = prepare_history(rows, CAPTURE)
    old = {**deepcopy(rows[0]), "id":str(uuid4()), "provider_id":str(uuid4()),
           "recorded_at":(ORIGIN-timedelta(days=1)).isoformat()}
    assert prepare_history(rows+[old], CAPTURE) == first
