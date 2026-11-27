"""Synthetic authority and capability variants; no private source fixtures."""

from copy import deepcopy
from decimal import Decimal
import json
from uuid import uuid4

import pytest

from scripts.catalog import discovery, select_release
from backend.app.services.catalog.contracts import SOURCE_FIELDS


@pytest.fixture
def source(monkeypatch):
    macros = dict(zip(SOURCE_FIELDS, ["200", "20", "10", "8", "2"]))
    ingredient = {
        "id": str(uuid4()),
        "name": "Synthetic ingredient",
        "display_status": "user_ready",
        **macros,
    }
    product = {
        "id": str(uuid4()),
        "name": "Synthetic product",
        "display_status": "user_ready",
        "gtin": None,
        "serving_size_g": "40",
        "package_weight_g": "400",
        **macros,
    }
    recipe = {
        "id": str(uuid4()),
        "title": "Synthetic recipe",
        "display_status": "user_ready",
        "servings": "4",
    }
    profile = {
        "recipe_id": recipe["id"],
        "servings": "4",
        "per_basis": "per_recipe",
        "data_source": "reported",
        **macros,
    }
    codes = ["calories-energy", "total-carbohydrates", "protein", "total-fat", "dietary-fiber"]
    definitions = [{"id": str(uuid4()), "nutrient_code": c} for c in codes]
    facts = [
        {
            "entity_type": kind,
            "entity_id": row["id"],
            "nutrient_id": d["id"],
            "amount": row.get(field, macros[field]),
            "unit": "kcal" if n == 0 else "g",
            "per_amount": basis,
        }
        for kind, row, basis in [
            ("ingredient", ingredient, "per_100g"),
            ("product", product, "per_serving"),
            ("recipe", recipe, "per_recipe"),
        ]
        for n, (d, field) in enumerate(zip(definitions, SOURCE_FIELDS))
    ]
    tables = {
        "ingredients": [ingredient],
        "products": [product],
        "recipes": [recipe],
        "recipe_nutrition_profiles": [profile],
        "nutrition_definitions": definitions,
        "nutrition_facts": facts,
        "recipe_ingredients": [
            {
                "recipe_id": recipe["id"],
                "ingredient_id": ingredient["id"],
                "product_id": None,
                "quantity_normalized_g": "40",
                "ingredient_order": 1,
                "is_optional": True,
            }
        ],
        "data_lineage": [],
    }
    monkeypatch.setattr(
        select_release,
        "validate_relationships",
        lambda _: {"release_id": str(uuid4()), "package_fingerprint": "a" * 64},
    )
    monkeypatch.setattr(
        select_release, "read_dataset", lambda _, name: deepcopy(tables.get(name, []))
    )
    return tables


def run(source):
    diagnostics = {}
    review, report = select_release.select(
        None, confirmed=True, expanded=True, diagnostics=diagnostics
    )
    return review["reviews"], diagnostics, report


@pytest.mark.parametrize(
    "variant,flag",
    [
        ("duplicate", "FACT_AUTHORITY_AMBIGUOUS"),
        ("missing", "FACT_AUTHORITY_AMBIGUOUS"),
        ("conflict", "FACT_VALUE_CONFLICT"),
        ("unit", "FACT_UNIT_UNSUPPORTED"),
        ("basis", "FACT_AUTHORITY_AMBIGUOUS"),
    ],
)
def test_fact_authority_variants_do_not_choose_arbitrary_values(source, variant, flag):
    fact = source["nutrition_facts"][0]
    if variant == "duplicate":
        source["nutrition_facts"].append(deepcopy(fact))
    elif variant == "missing":
        source["nutrition_facts"].remove(fact)
    else:
        fact[{"conflict": "amount", "unit": "unit", "basis": "per_amount"}[variant]] = {
            "conflict": "999",
            "unit": "kJ",
            "basis": "per_serving",
        }[variant]
    entries, diagnostics, _ = run(source)
    key = ("ingredient", source["ingredients"][0]["id"])
    assert flag in diagnostics[key]
    assert not any((r["kind"], r["source_id"]) == key for r in entries)
    # The recipe's own supported profile can log; its rejected ingredient cannot customize.
    recipe = next(r for r in entries if r["kind"] == "recipe")
    assert "components" not in recipe["canonical"]


@pytest.mark.parametrize(
    "value,flag",
    [(None, "NUTRIENT_MISSING"), ("-1", "NUTRIENT_INVALID"), ("NaN", "NUTRIENT_INVALID")],
)
def test_invalid_ingredient_facts_are_never_zero_filled(source, value, flag):
    source["ingredients"][0]["dietary_fiber_g"] = value
    entries, diagnostics, _ = run(source)
    assert flag in diagnostics[("ingredient", source["ingredients"][0]["id"])]
    assert not any(r["kind"] == "ingredient" for r in entries)


def test_zero_is_distinct_from_missing_and_source_is_not_mutated(source):
    row = source["ingredients"][0]
    for field in SOURCE_FIELDS:
        row[field] = "0"
    for fact in source["nutrition_facts"]:
        if fact["entity_type"] == "ingredient":
            fact["amount"] = "0"
    before = deepcopy(source)
    entries, diagnostics, report = run(source)
    entry = next(r for r in entries if r["kind"] == "ingredient")
    assert entry["canonical"]["calories"] == "0"
    assert diagnostics[("ingredient", row["id"])] == []
    assert report["reason_counts_overlap"] and source == before


def test_generated_lineage_does_not_become_admission_or_certification(source):
    row = source["ingredients"][0]
    source["data_lineage"] = [
        {"entity_type": "ingredients", "entity_id": row["id"], "source_system": "estimated-llm"}
    ]
    entries, diagnostics, report = run(source)
    assert "GENERATED_LINEAGE" in diagnostics[("ingredient", row["id"])]
    assert not any(r["kind"] == "ingredient" for r in entries)
    assert report["medical_certification"] is False


def test_name_only_product_normalizes_once_and_missing_mass_stays_unsupported(source):
    entries, _, _ = run(source)
    product = next(r for r in entries if r["kind"] == "product")
    assert Decimal(product["canonical"]["calories"]) == 500
    assert product["canonical"]["allow_name_only"]
    source["products"][0]["serving_size_g"] = None
    entries, diagnostics, _ = run(source)
    assert not any(r["kind"] == "product" for r in entries)
    assert "SERVING_MASS_INVALID" in diagnostics[("product", source["products"][0]["id"])]


def test_yield_conflict_is_not_solved_by_ingredient_editability(source):
    source["recipe_nutrition_profiles"][0]["servings"] = "3"
    entries, diagnostics, _ = run(source)
    assert not any(r["kind"] == "recipe" for r in entries)
    assert "YIELD_CONFLICT" in diagnostics[("recipe", source["recipes"][0]["id"])]


def test_colliding_product_barcodes_never_enable_discovery_lookup(tmp_path, monkeypatch):
    snapshot = str(uuid4())
    products = [
        {"id": str(uuid4()), "name": "Synthetic collision", "gtin": "036000291452"}
        for _ in range(2)
    ]
    diagnostics = {("product", p["id"]): [] for p in products}
    ingredient = {
        "id": str(uuid4()),
        "name": "Synthetic source",
        "common_names": ["Alternate synthetic alias"],
    }
    diagnostics[("ingredient", ingredient["id"])] = []
    (tmp_path / "approved-review-final.json").write_text(json.dumps({"reviews": []}))

    def select(*args, **kwargs):
        kwargs["diagnostics"].update(diagnostics)
        return {"reviews": [], "package_fingerprint": "a" * 64}, {}

    monkeypatch.setattr(discovery, "select", select)
    monkeypatch.setattr(discovery, "prepared_release", lambda *a: ([], {"p_release": str(uuid4())}))
    monkeypatch.setattr(discovery, "verify_package", lambda *a: {"release_id": snapshot})
    monkeypatch.setattr(
        discovery,
        "read_dataset",
        lambda _, name: (
            products if name == "products" else [ingredient] if name == "ingredients" else []
        ),
    )
    _, rows, _, _ = discovery.compile_discovery(tmp_path)
    assert len(rows) == 3 and all(
        r["gtin"] is None and r["flags"] for r in rows if r["kind"] == "product"
    )
    assert (
        next(r for r in rows if r["kind"] == "ingredient")["keywords"].strip()
        == "Alternate synthetic alias"
    )
