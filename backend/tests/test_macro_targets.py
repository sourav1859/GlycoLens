from backend.app.services.nutrition.targets import resolve_targets


def calorie(target=2200, day="2026-12-06"):
    return {"nutrient": "calories", "target": target, "unit": "kcal", "effective_date": day}


def test_references_follow_calories_and_identify_general_adult_template():
    goals = {g["nutrient"]: g for g in resolve_targets([calorie()])}
    assert {n: goals[n]["target"] for n in goals} == {
        "calories": 2200, "carbs_g": 275, "protein_g": 110,
        "fat_g": 73.3, "fiber_g": 30.8,
    }
    for n in ("carbs_g", "protein_g", "fat_g", "fiber_g"):
        assert goals[n]["source"] == "calorie_reference"
        assert goals[n]["basis_calories"] == 2200
        assert goals[n]["effective_date"] == "2026-12-06"
    assert goals["calories"]["source"] == "user"


def test_custom_goals_win_without_being_rescaled():
    custom = {"nutrient": "protein_g", "target": 125, "unit": "g", "effective_date": "2026-12-01"}
    goals = {g["nutrient"]: g for g in resolve_targets([calorie(2400), custom])}
    assert goals["protein_g"] == {**custom, "source": "user"}
    assert goals["carbs_g"]["target"] == 300
    assert goals["fat_g"]["target"] == 80
    assert goals["fiber_g"]["target"] == 33.6


def test_no_reference_without_valid_calories_and_no_mutation():
    assert resolve_targets([]) == []
    for value in (0, -1, 0.001, float("nan"), float("inf")):
        assert len(resolve_targets([calorie(value)])) == 1
    original = [calorie()]
    resolve_targets(original)
    assert "source" not in original[0]


def test_selected_day_calories_define_historical_reference_not_current_day():
    older = {g["nutrient"]: g for g in resolve_targets([calorie(2000, "2026-12-01")])}
    future = {g["nutrient"]: g for g in resolve_targets([calorie(2400, "2026-12-10")])}
    assert older["carbs_g"]["target"] == 250
    assert future["carbs_g"]["target"] == 300
    assert older["fiber_g"]["effective_date"] == "2026-12-01"


def test_personal_summary_resolves_references_but_simulation_does_not(monkeypatch):
    from datetime import date
    from backend.app.api import nutrition
    from backend.app.db.client import UserSession
    from backend.app.services import workspaces

    source = {"id": "10000000-0000-4000-8000-000000000001", "clock_at": "2026-12-06T12:00:00Z", "mode": "simulation"}
    monkeypatch.setattr(nutrition, "owned_source", lambda *_: source)
    monkeypatch.setattr(workspaces, "owned_source", lambda *_: source)

    def read(session, path, **kwargs):
        if path.startswith("user_preferences?"):
            return [{"timezone": "UTC"}]
        if path.startswith("nutrition_goals?"):
            return [calorie()]
        return []

    monkeypatch.setattr(nutrition, "database_call", read)
    session = UserSession("synthetic", "owner")
    personal = nutrition.nutrition_summary(session, date(2026, 12, 6))
    assert sum(g["source"] == "calorie_reference" for g in personal["goals"]) == 4
    virtual = nutrition.nutrition_summary(session, date(2026, 12, 6), "simulation", source["id"])
    assert virtual["goals"] == [calorie()]
