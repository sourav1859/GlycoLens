from datetime import datetime, timedelta, timezone

import pytest
from pydantic import ValidationError

from research.evaluation.source_context_contract import SourceContextEvidence, assess_source_context

ORIGIN = datetime(2026, 1, 2, 12, tzinfo=timezone.utc)


def fixture():
    def row(channel, value, at=ORIGIN):
        return dict(
            source_account="authored",
            participant_key="person-a",
            at=at,
            known_at=ORIGIN,
            channel=channel,
            value=float(value),
            unit={"glucose": "mg/dL", "bolus": "U", "basal_rate": "U/h"}.get(channel, "g"),
            provenance_sha256="a" * 64,
        )

    return dict(
        source="dexcom_sandbox",
        source_account="authored",
        participant_key="person-a",
        origin=ORIGIN,
        history_samples=24,
        insulin_lookback_minutes=360,
        observations=[row("glucose", 120, ORIGIN - timedelta(minutes=i * 5)) for i in range(24)]
        + [row(n, 0) for n in ("carbs", "protein", "fat", "fiber")],
        insulin_coverage=dict(
            start=ORIGIN - timedelta(hours=6),
            end=ORIGIN,
            known_at=ORIGIN,
            source_account="authored",
            participant_key="person-a",
            independently_verified=True,
            channels=["bolus", "basal_rate"],
            evidence_sha256="b" * 64,
        ),
    )


def assess(value):
    return assess_source_context(SourceContextEvidence.model_validate(value))


def test_complete_authored_evidence_and_recorded_zero_never_admit_execution():
    result = assess(fixture())
    assert all(c["evidence_requirements_satisfied"] for c in result["contexts"].values())
    assert all(not c["executable"] for c in result["contexts"].values())
    assert not result["application_wired"] and not result["admitted"]


@pytest.mark.parametrize(
    "channel,blocked", [("carbs", "C2"), ("protein", "C3"), ("fat", "C3"), ("fiber", "C3")]
)
def test_missing_nutrients_are_unknown_not_recorded_zero(channel, blocked):
    value = fixture()
    value["observations"] = [r for r in value["observations"] if r["channel"] != channel]
    assert not assess(value)["contexts"][blocked]["evidence_requirements_satisfied"]
    assert assess(value)["contexts"]["C1"]["evidence_requirements_satisfied"]


@pytest.mark.parametrize(
    "change", ["absent", "unverified", "short", "late", "wrong_person", "bolus_only"]
)
def test_coverage_is_not_established_by_isolated_doses(change):
    value = fixture()
    if change == "absent":
        value["insulin_coverage"] = None
    elif change == "unverified":
        value["insulin_coverage"]["independently_verified"] = False
    elif change == "short":
        value["insulin_coverage"]["start"] = ORIGIN
    elif change == "late":
        value["insulin_coverage"]["known_at"] += timedelta(seconds=1)
    elif change == "wrong_person":
        value["insulin_coverage"]["participant_key"] = "person-b"
    else:
        value["insulin_coverage"]["channels"] = ["bolus"]
    result = assess(value)
    assert result["contexts"]["C0"]["evidence_requirements_satisfied"]
    assert not result["contexts"]["C1"]["evidence_requirements_satisfied"]


@pytest.mark.parametrize(
    "change", ["unit", "negative", "nan", "boolean", "naive", "calories", "extra"]
)
def test_malformed_or_incompatible_source_values_fail_closed(change):
    value = fixture()
    row = value["observations"][-1]
    if change == "unit":
        row["unit"] = "U/h"
    elif change == "negative":
        row["value"] = -1.0
    elif change == "nan":
        row["value"] = float("nan")
    elif change == "boolean":
        row["value"] = True
    elif change == "naive":
        row["at"] = ORIGIN.replace(tzinfo=None)
    elif change == "calories":
        row["channel"] = "calories"
    else:
        row["invented_dose"] = 2
    with pytest.raises(ValidationError):
        assess(value)


@pytest.mark.parametrize(
    "change", ["duplicate", "missing", "future", "delayed", "person", "source"]
)
def test_bad_grid_availability_and_identity_cannot_satisfy_context(change):
    value = fixture()
    row = value["observations"][0]
    if change == "duplicate":
        value["observations"].append(dict(row))
    elif change == "missing":
        value["observations"].pop(0)
    elif change == "future":
        row["at"] += timedelta(minutes=5)
    elif change == "delayed":
        row["known_at"] += timedelta(seconds=1)
    elif change == "person":
        row["participant_key"] = "person-b"
    else:
        row["source_account"] = "another-account"
    assert not assess(value)["contexts"]["C0"]["evidence_requirements_satisfied"]


@pytest.mark.parametrize(
    "change", ["duplicate_nutrient", "meal_origin", "old_insulin", "basal_dose_unit"]
)
def test_meal_and_insulin_semantics_are_not_silently_reinterpreted(change):
    value = fixture()
    if change == "duplicate_nutrient":
        value["observations"].append(dict(value["observations"][-1]))
    elif change == "meal_origin":
        value["observations"][-1]["at"] -= timedelta(minutes=5)
    else:
        row = dict(value["observations"][-1], channel="basal_rate", unit="U/h")
        if change == "old_insulin":
            row["at"] -= timedelta(hours=7)
        else:
            row["unit"] = "U"
        value["observations"].append(row)
    if change == "basal_dose_unit":
        with pytest.raises(ValidationError):
            assess(value)
    else:
        result = assess(value)
        blocked = "C1" if change == "old_insulin" else "C3"
        assert not result["contexts"][blocked]["evidence_requirements_satisfied"]
