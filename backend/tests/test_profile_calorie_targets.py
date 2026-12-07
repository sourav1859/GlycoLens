"""Profile target reads preserve dated write baselines without inventing goals."""
from datetime import date

import pytest
from fastapi import HTTPException

from backend.app.api import nutrition


def test_active_target_and_exact_date_baseline_are_distinct(monkeypatch):
    monkeypatch.setenv("GLYCOLENS_UI_REFRESH_ENABLED", "true")
    rows = [
        {"nutrient": "calories", "target": 2200, "unit": "kcal", "effective_date": "2026-12-06"},
        {"nutrient": "protein_g", "target": 90, "unit": "g", "effective_date": "2026-12-01"},
        {"nutrient": "calories", "target": 2000, "unit": "kcal", "effective_date": "2026-12-01"},
    ]
    calls = []

    def read(session, path):
        calls.append(path)
        return [row for row in rows if row["effective_date"] <= "2026-12-06"]

    monkeypatch.setattr(nutrition, "database_call", read)
    result = nutrition.targets(date(2026, 12, 6), object())
    assert result["values"] == [{"nutrient": "calories", "target": 2200, "unit": "kcal"}]
    assert {row["nutrient"]: row for row in result["active"]} == {
        "calories": rows[0], "protein_g": rows[1]
    }
    assert len(calls) == 1
    assert "effective_date=lte.2026-12-06" in calls[0]
    references = {row["nutrient"]: row for row in result["references"]}
    assert set(references) == {"carbs_g", "fat_g", "fiber_g"}
    assert references["carbs_g"]["target"] == 275


def test_inherited_target_does_not_become_same_date_conflict_baseline(monkeypatch):
    monkeypatch.setenv("GLYCOLENS_UI_REFRESH_ENABLED", "true")
    inherited = {"nutrient": "calories", "target": 2000, "unit": "kcal", "effective_date": "2026-12-01"}
    monkeypatch.setattr(nutrition, "database_call", lambda *_: [inherited])
    result = nutrition.targets(date(2026, 12, 6), object())
    assert result["values"] == [] and result["active"] == [inherited]
    assert len(result["references"]) == 4


def test_no_automatic_default_and_bounded_dates(monkeypatch):
    monkeypatch.setenv("GLYCOLENS_UI_REFRESH_ENABLED", "true")
    monkeypatch.setattr(nutrition, "database_call", lambda *_: [])
    assert nutrition.targets(date(2026, 12, 6), object()) == {"values": [], "active": [], "references": []}
    with pytest.raises(HTTPException) as error:
        nutrition.targets(date(1969, 12, 31), object())
    assert error.value.status_code == 422
