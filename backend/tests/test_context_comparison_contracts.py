"""Authoritative grouping/digest/result oracles for Plan 26."""

from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from backend.app.db.client import UserSession
from backend.app.models.context_comparison import ComparisonSelection, CreateComparison
from backend.app.services.inference.context_comparisons import service as s
from backend.app.services.inference.context_comparisons.context import thaw_request
from backend.tests.test_context_comparison_contexts import authored
from research.models.adapters.base import ForecastResult, QuantileForecast


def fixture():
    origin, cgm, insulin, meal = authored()
    owner, source = str(uuid4()), str(uuid4())
    meals = [
        dict(
            meal,
            id=str(uuid4()),
            revision=1,
            state="logged",
            workspace="simulation",
            source_session_id=source,
            recorded_at=origin.isoformat(),
            consumed_at=origin.isoformat(),
            name="Authored meal",
            meal_type=slot,
            nutrition_provenance={},
        )
        for slot in ("breakfast", "lunch")
    ]
    meals[1]["carbs_g"] = 70
    src = dict(
        id=source,
        user_id=owner,
        mode="simulation",
        clock_at=origin.isoformat(),
        metadata={"inference_context_end": origin.isoformat()},
    )
    body = dict(
        meals=[dict(meal_id=m["id"], expected_revision=1) for m in meals],
        input_workspace="simulation",
        source_policy="original_simulation",
        execution_source_id=source,
        confirmed_combined=True,
    )

    def db(session, path, **kwargs):
        if path.startswith("meals?"):
            return deepcopy(meals)
        if path.startswith("source_sessions?"):
            return [deepcopy(src)]
        if path.startswith("cgm_readings?"):
            return deepcopy(cgm)
        if path.startswith("insulin_events?"):
            return deepcopy(insulin)
        if path.startswith("user_preferences?"):
            return [{"timezone": "America/New_York"}]
        return []

    return UserSession("authored", owner), body, meals, src, db


def prepare(body=None):
    session, default, meals, source, db = fixture()
    default.update(body or {})
    with (
        patch.object(s, "require_feature"),
        patch.object(s, "database_call", side_effect=db),
        patch.object(s, "trusted_call") as writes,
    ):
        value = s.prepare(session, ComparisonSelection.model_validate(default))
        writes.assert_not_called()
    return value


def test_independent_groups_share_c0_c1_but_not_different_nutrition():
    value = prepare({"mode": "independent"})
    groups = value["review"]["groups"]
    assert len(value["review"]["variants"]) == 6
    for level in ("C0", "C1"):
        keys = {v["key"] for v in value["review"]["variants"] if v["context"] == level}
        assert len(keys) == 1 and all(next(iter(keys)) in g["variant_keys"] for g in groups)
    assert len([v for v in value["review"]["variants"] if v["context"] == "C2"]) == 2


def test_combined_portions_are_aggregated_once_without_changing_dates():
    value = prepare()
    assert len(value["review"]["variants"]) == 4
    group = value["review"]["groups"][0]
    assert group["totals"]["carbs_g"] == 110
    assert all(m["recorded_at"] == group["origin"] for m in group["meals"])
    public = s.public_preview(value)
    assert all("input" not in v for v in public["review"]["variants"])
    assert "metadata" not in public["review"]["source"]


def test_context_missing_nutrients_does_not_block_c0():
    session, body, meals, _, db = fixture()
    meals[0]["protein_g"] = None
    with patch.object(s, "require_feature"), patch.object(s, "database_call", side_effect=db):
        value = s.prepare(session, ComparisonSelection.model_validate(body))
    rows = {v["context"]: v for v in value["review"]["variants"]}
    assert rows["C0"]["reason"] is None and rows["C2"]["reason"] is None
    assert rows["C3"]["reason"] == "INCOMPLETE_NUTRITION_PROTEIN_G"


def test_digests_are_order_independent_and_revision_changes_require_review():
    session, body, meals, _, db = fixture()
    with patch.object(s, "require_feature"), patch.object(s, "database_call", side_effect=db):
        a = s.prepare(session, ComparisonSelection.model_validate(body))
        body["meals"].reverse()
        b = s.prepare(session, ComparisonSelection.model_validate(body))
        assert a["digest"] == b["digest"]
        meals[0]["revision"] = 2
        with pytest.raises(HTTPException) as exc:
            s.prepare(session, ComparisonSelection.model_validate(body))
        assert exc.value.status_code == 409


@pytest.mark.parametrize(
    "change",
    [
        dict(contexts=["C0", "C0"]),
        dict(models=["lightgbm_withholding", "lightgbm_profiles"]),
        dict(confirmed_combined=False),
        dict(origin="2026-01-02T12:00:00"),
        dict(unexpected="ignored?"),
    ],
)
def test_strict_selection_rejects_ambiguous_or_extra_input(change):
    _, body, _, _, _ = fixture()
    with pytest.raises(ValidationError):
        ComparisonSelection.model_validate(dict(body, **change))


def test_unavailable_models_are_visible_not_silently_substituted(monkeypatch):
    monkeypatch.delenv("GLYCOLENS_CONTEXT_LIGHTGBM_DIAGNOSTIC", raising=False)
    value = prepare({"models": ["chronos", "lightgbm_withholding"]})
    rows = value["review"]["variants"]
    assert len(rows) == 8
    assert all(v["input"] is None and v["reason"] for v in rows if v["option"] != "chronos")


def result(variant):
    request = thaw_request(variant["input"])
    return ForecastResult(
        variant["identity"]["model_id"],
        variant["identity"]["model_version"],
        request.context_start,
        request.context_end,
        request.forecast_timestamps,
        (100.0,) * 24,
        tuple(QuantileForecast(q, (v,) * 24) for q, v in [(0.1, 90), (0.5, 100), (0.9, 110)]),
        1.0,
    )


def test_result_keeps_identity_and_never_invents_accuracy():
    variant = prepare()["review"]["variants"][0]
    output = s.result_value(variant, result(variant))
    assert len(output["forecast"]) == 24 and output["forecast"][-1]["minute"] == 120
    assert output["accuracy_status"] == "NO_MATCHED_OUTCOME"
    assert output["context"] == variant["context"]


@pytest.mark.parametrize(
    "change",
    [
        dict(model_version="wrong"),
        dict(context_end="wrong"),
        dict(forecast_timestamps=()),
        dict(median=(-1.0,) * 24),
    ],
)
def test_wrong_output_is_rejected_before_persistence(change):
    variant = prepare()["review"]["variants"][0]
    good = result(variant)
    altered = SimpleNamespace(**{**good.__dict__, **change}, quantile_values=good.quantile_values)
    with pytest.raises(ValueError):
        s.result_value(variant, altered)


def test_bad_review_digest_never_creates_a_request():
    session, body, _, _, _ = fixture()
    command = CreateComparison.model_validate(
        dict(body, expected_digest="0" * 64, idempotency_key=str(uuid4()), confirmed_research=True)
    )
    with patch.object(s, "prepare", return_value=prepare()), patch.object(s, "store") as store:
        with pytest.raises(HTTPException) as exc:
            s.create(session, command)
        assert exc.value.status_code == 409
        store.assert_not_called()


def test_execution_uses_saved_claim_and_single_success_commit():
    variant = prepare()["review"]["variants"][0]
    session, _, _, _, _ = fixture()
    calls = []

    def storage(session, op, **value):
        calls.append(op)
        return (
            {"claimed": True, "variant_id": str(uuid4()), "variant": variant}
            if op == "claim"
            else {"saved": True}
        )

    from contextlib import nullcontext

    with (
        patch.object(s, "require_feature"),
        patch.object(s, "store", side_effect=storage),
        patch.object(s, "compute_budget", return_value=nullcontext()),
        patch.object(
            s,
            "sandbox_chronos_adapter",
            return_value=SimpleNamespace(predict=lambda request: result(variant)),
        ),
        patch.object(s, "get_request", return_value={"state": "SUCCEEDED"}),
    ):
        assert s.execute_next(session, str(uuid4()))["state"] == "SUCCEEDED"
    assert calls == ["claim", "finish"] and not s.MODEL_LOCK.locked()
