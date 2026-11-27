from uuid import uuid4

import pytest
from pydantic import ValidationError

from backend.app.api.meals import MealSave, saved_catalog_items


def catalog_item(**changes):
    return {
        "kind": "catalog",
        "release_id": str(uuid4()),
        "entity_type": "recipe",
        "source_id": str(uuid4()),
        "entry_fingerprint": "a" * 64,
        "amount": "1.5",
        "unit": "servings",
        **changes,
    }


def body(items):
    return {
        "workspace": "personal",
        "name": "Catalog meal",
        "recorded_at": "2026-11-23T12:00:00Z",
        "idempotency_key": str(uuid4()),
        "confirmed": True,
        "items": items,
    }


def test_accepts_catalog_servings_without_invented_grams():
    value = MealSave.model_validate(body([catalog_item()]))
    assert str(value.items[0].amount) == "1.5"
    assert "grams" not in value.items[0].model_dump()


def test_mixed_provider_and_catalog_is_backward_compatible():
    value = MealSave.model_validate(body([catalog_item(), {"food_id": str(uuid4()), "grams": 100}]))
    assert len(value.items) == 2


@pytest.mark.parametrize(
    "changes",
    [
        {"amount": "NaN"},
        {"amount": "Infinity"},
        {"amount": 0},
        {"amount": 10001},
        {"unit": "cups"},
        {"entry_fingerprint": "wrong"},
        {"entity_type": "customer"},
        {"calories": 0},
        {"user_id": str(uuid4())},
        {"grams": 100},
    ],
)
def test_rejects_invalid_catalog_items(changes):
    with pytest.raises(ValidationError):
        MealSave.model_validate(body([catalog_item(**changes)]))


def custom_item():
    return {
        "kind": "customized_recipe",
        "release_id": str(uuid4()),
        "source_id": str(uuid4()),
        "entry_fingerprint": "a" * 64,
        "batch_yield": "4",
        "consumed_servings": "1.5",
        "components": [{"line": 0, "source_id": str(uuid4()), "grams": "40", "included": True}],
    }


def test_customized_recipe_preserves_batch_contract():
    item = MealSave.model_validate(body([custom_item()])).items[0]
    assert str(item.batch_yield) == "4" and str(item.components[0].grams) == "40"
    assert not hasattr(item, "calories")


@pytest.mark.parametrize(
    "field,value",
    [
        ("batch_yield", 0),
        ("consumed_servings", "NaN"),
        ("components", []),
        ("calories", 200),
        ("user_id", str(uuid4())),
    ],
)
def test_invalid_customized_recipe(field, value):
    with pytest.raises(ValidationError):
        MealSave.model_validate(body([{**custom_item(), field: value}]))


def test_saved_customization_does_not_duplicate_expanded_components_on_cancel():
    direct = catalog_item()
    direct.pop("kind")
    custom = custom_item()
    custom["components"][0]["name"] = "Synthetic ingredient"
    result = saved_catalog_items(
        {
            "catalog_snapshots": [direct, {**direct, "customization_group": 0}],
            "customization_snapshots": [{**custom, "parent_entry": {"name": "Synthetic parent"}}],
        }
    )
    assert len(result) == 2 and result[1]["kind"] == "customized_recipe"
    assert "name" not in result[1]["components"][0] and "parent_entry" not in result[1]
