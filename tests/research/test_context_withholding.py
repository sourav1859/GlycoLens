from dataclasses import replace
from datetime import timedelta
import json

import pytest

from backend.app.services.inference.lightgbm_bundle import synthetic_request
from research.evaluation.context_withholding import (
    diagnostic_summary,
    diagnostic_request,
    interval_statistics,
    participant_interval_summary,
)
from research.models.adapters.base import CovariateSeries
from research.pipelines.run_context_withholding import select_subjects
from scripts.research import context_comparison_readiness as readiness


@pytest.mark.parametrize("level", ["C0", "C1", "C2"])
def test_channels_withheld_without_changing_targets_or_history(level):
    base = synthetic_request()
    total = CovariateSeries(
        "insulin_total", base.past_covariates[0].points, "IU_per_source_interval"
    )
    base = replace(base, past_covariates=base.past_covariates + (total,))
    result = diagnostic_request(base, level, event_key="authored")
    assert result.target_history == base.target_history
    assert result.forecast_timestamps == base.forecast_timestamps
    names = {s.name for s in result.past_covariates}
    assert "insulin_total" not in names
    if level == "C0":
        assert "insulin_bolus" not in names
        assert all(
            p.value == 0
            for s in result.past_covariates
            if s.name.startswith("insulin_")
            for p in s.points
        )
    if level != "C2":
        assert not result.known_covariates


@pytest.mark.parametrize("regime", ["C2_sparse25", "C2_recent60_missing"])
def test_masked_entries_are_unknown_but_other_observed_zeros_stay_present(regime):
    base = synthetic_request()
    result = diagnostic_request(base, regime, event_key="authored")
    assert result == diagnostic_request(base, regime, event_key="authored")
    assert result.target_history == base.target_history
    assert result.known_covariates == base.known_covariates
    masks = {s.name: s for s in result.past_covariates}
    points = masks["insulin_bolus_record_present"].points
    assert {p.value for p in points} == {0, 1}
    if regime == "C2_recent60_missing":
        for p in points:
            assert p.value == int(p.timestamp <= base.context_end - timedelta(hours=1))
    present = {p.timestamp for p in points if p.value == 1}
    assert {p.timestamp for p in masks["insulin_bolus"].points} == present
    assert all(p.value == 0 for p in masks["insulin_bolus"].points)


def test_short_chronos_history_retains_exact_origin_and_glucose_mask():
    base = synthetic_request()
    result = diagnostic_request(base, "C1", event_key="authored", history_hours=2)
    assert result.target_history == base.target_history[-24:]
    assert result.context_end == base.context_end
    assert (
        len(next(s for s in result.past_covariates if s.name == "cgm_record_present").points) == 24
    )


def test_removing_only_event_omits_amount_channel_but_keeps_observation_mask():
    base = synthetic_request()
    base = replace(
        base,
        past_covariates=tuple(
            replace(s, points=(replace(s.points[-1], value=2),)) if s.name == "insulin_bolus" else s
            for s in base.past_covariates
        ),
    )
    result = diagnostic_request(base, "C2_recent60_missing", event_key="authored")
    assert "insulin_bolus" not in {s.name for s in result.past_covariates}
    assert "insulin_bolus_record_present" in {s.name for s in result.past_covariates}


def test_sparse_failure_does_not_change_complete_context_cohort():
    def row(key, error=None):
        return {
            "event_id": key,
            "participant_id": key,
            "truth": [100] * 24,
            "prediction": [110] * 24,
            "metrics": {"mae": 10},
            "error_type": error,
            "wall_ms": 1,
        }

    runs = {
        name: [row("a"), row("b")]
        for name in (
            "persistence",
            "lightgbm_C0",
            "lightgbm_C1",
            "lightgbm_C2",
            "chronos_C0",
            "chronos_C1",
            "chronos_C2",
        )
    }
    runs["lightgbm_C2_sparse25"] = [row("a"), row("b", "AuthoredFailure")]
    result = diagnostic_summary(runs)
    assert result["matched_context_cohorts"]["lightgbm"]["common_success_event_count"] == 2
    assert (
        result["matched_missingness_cohorts"]["lightgbm_C2_sparse25"]["common_success_event_count"]
        == 1
    )
    assert result["runs"]["lightgbm_C0"]["success_count"] == 2


def test_intervals_separate_point_coverage_from_whole_curve():
    truth = [100] * 24
    truth[-1] = 150
    result = interval_statistics(truth, [90] * 24, [110] * 24)
    assert result == {"point_coverage": 23 / 24, "whole_curve_coverage": 0, "mean_width": 20}
    with pytest.raises(ValueError):
        interval_statistics(truth, [120] * 24, [110] * 24)
    assert participant_interval_summary([])["point_coverage"] is None


def test_selection_refuses_unknown_roles_and_candidate_overlap():
    manifest = {
        "all_development_assignments": [{"source": "A", "sid": "same", "selected": False}],
        "development": [{"source": "A", "sid": "same", "split": "validation"}],
        "primary_test": [],
        "source_test": [],
    }
    protocol = {
        "purpose": "previously_used_development_only",
        "split": "validation",
        "selection_seed": 1,
        "max_subjects": 20,
    }
    with pytest.raises(ValueError, match="overlaps"):
        select_subjects(manifest, protocol)
    with pytest.raises(ValueError, match="validation"):
        select_subjects(manifest, {**protocol, "split": "test"})


def test_candidate_audit_never_qualifies_unaudited_metadata(tmp_path, monkeypatch):
    monkeypatch.setattr(readiness, "ROOT", tmp_path)
    directory = tmp_path / "artifacts/evaluation-results"
    directory.mkdir(parents=True)
    manifest = {
        "all_development_assignments": [
            {
                "source": "A",
                "id": "1",
                "sid": "unused",
                "selected": False,
                "split": "train",
                "first_ns": 0,
                "last_ns": 1,
            }
        ],
        "development": [],
        "primary_test": [],
        "source_test": [],
        "publisher_training_sids": ["unused"],
    }
    path = directory / "manifest.json"
    path.write_text(json.dumps(manifest))
    result = readiness.inventory(path)
    assert result["candidate_metadata_audit"]["publisher_training_ids"] == 1
    assert result["candidate_metadata_audit"]["eligible_fresh_confirmation_subjects"] == 0
    assert result["candidate_metadata_audit"]["candidate_outcomes_opened"] is False
    assert "unused" not in json.dumps(result)
    assert result["qualification"] == "BLOCKED_PENDING_AUDIT"
