"""Independent small oracles for holdout admission and paired participant metrics."""

from dataclasses import replace
import pytest
from research.evaluation.context_comparisons import (
    ComparisonProtocol,
    PairedMetric,
    freeze_manifest,
    paired_summary,
)


def metadata():
    return [
        dict(
            source="authored",
            release="fixture-1",
            subject_id=str(i),
            identity_group=f"person-{i}",
            role=role,
            rights_reviewed=True,
            access_audited=True,
            outcomes_opened=role == "train",
            channels=["cgm", "insulin", "carbs", "protein", "fat", "fiber"],
            insulin_compatible=True,
            timezone_provenance="authored UTC",
        )
        for i, role in enumerate(("train", "calibration", "test"))
    ]


def freeze(rows=None, consumed=()):
    return freeze_manifest(
        rows or metadata(),
        consumed_identity_groups=set(consumed),
        precision_justification="Authored test only; not a scientific sample-size justification.",
    )


def test_manifest_is_order_independent_and_preserves_source_identity():
    a = metadata()
    assert freeze(a)["sha256"] == freeze(list(reversed(a)))["sha256"]
    assert len(freeze(a)["sha256"]) == 64


def test_unknown_research_timezone_is_retained_as_provenance_never_guessed():
    rows = metadata()
    rows[0]["timezone_provenance"] = "Unknown publisher timezone; naive source timestamps retained"
    result = freeze(rows)
    assert result["subjects"][0]["timezone_provenance"] == rows[0]["timezone_provenance"]


def test_naive_research_grid_is_not_silently_relabelled_as_account_or_utc_time():
    from datetime import datetime, timedelta
    from research.models.adapters.base import ForecastRequest, TimePoint

    origin = datetime(2026, 1, 2, 12)
    request = ForecastRequest(
        tuple(TimePoint(origin - timedelta(minutes=5 * i), 120) for i in range(23, -1, -1))
    )
    assert request.context_end == origin and request.context_end.tzinfo is None
    assert request.forecast_timestamps[-1] == origin + timedelta(hours=2)
    assert all(at.tzinfo is None for at in request.forecast_timestamps)


@pytest.mark.parametrize(
    "change",
    [
        "consumed",
        "opened",
        "unknown_access",
        "rights",
        "alias",
        "nutrients",
        "sandbox",
        "insulin",
        "payload",
    ],
)
def test_unqualified_holdout_cannot_be_frozen(change):
    rows = metadata()
    consumed = ()
    if change == "consumed":
        consumed = ("person-2",)
    if change == "opened":
        rows[2]["outcomes_opened"] = True
    if change == "unknown_access":
        rows[2]["access_audited"] = False
    if change == "rights":
        rows[2]["rights_reviewed"] = False
    if change == "alias":
        rows[2]["identity_group"] = "person-0"
    if change == "nutrients":
        rows[2]["channels"].remove("protein")
    if change == "sandbox":
        rows[2]["source"] = "dexcom-sandbox"
    if change == "insulin":
        rows[2]["insulin_compatible"] = False
    if change == "payload":
        rows[2]["glucose"] = [120] * 24
    with pytest.raises(ValueError):
        freeze(rows, consumed)


def test_protocol_cannot_be_tuned_after_outcomes():
    with pytest.raises(ValueError):
        replace(ComparisonProtocol(), primary_family_size=1)


def rows():
    return [
        PairedMetric(subject, event, context, (error,) * 24)
        for subject, event, count in [("a", "one", 1), ("b", "two", 3)]
        for context, error in [("C0", 10 if count == 1 else 30), ("C1", 5 if count == 1 else 20)]
    ]


def test_paired_macro_is_participant_weighted_with_prespecified_family():
    value = paired_summary(rows(), "C0", "C1")
    assert value["macro_mae_delta"] == -7.5 and value["subjects"] == 2
    assert value["family_size"] == 6 and value["paired_statistical_gate_passed"]
    assert not value["demonstrated_incremental_benefit"]
    assert value == paired_summary(list(reversed(rows())), "C0", "C1")


def test_unmatched_event_cohorts_and_duplicates_are_rejected():
    with pytest.raises(ValueError, match="identical"):
        paired_summary(rows()[:-1], "C0", "C1")
    with pytest.raises(ValueError, match="duplicate"):
        paired_summary(rows() + rows()[:1], "C0", "C1")


def test_failures_remain_in_denominator_and_cannot_pass_benefit():
    values = rows()
    values[-1] = PairedMetric("b", "two", "C1", None, failed=True)
    value = paired_summary(values, "C0", "C1")
    assert (
        value["attempted_events_per_context"] == 2
        and value["paired_scored_events"] == 1
        and value["failed_forecasts"] == 1
    )
    assert (
        not value["paired_statistical_gate_passed"] and value["simultaneous_family_95_ci"] is None
    )


def test_no_outcomes_means_no_accuracy_metrics():
    value = paired_summary([PairedMetric("a", "one", c, None) for c in ("C0", "C1")], "C0", "C1")
    assert value["status"] == "NO_MATCHED_OUTCOME" and value["macro_mae_delta"] is None
