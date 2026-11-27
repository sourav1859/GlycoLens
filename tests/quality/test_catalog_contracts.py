from decimal import Decimal

import pytest

from backend.app.services.catalog.contracts import (
    CatalogError,
    NUTRIENTS,
    approved_entry,
    assess,
    canonical_gtin,
    fingerprint,
    number,
    portion,
)


@pytest.mark.parametrize("value", [None, True, -1, "NaN", "Infinity", "-Infinity", "bad"])
def test_rejects_invalid_numbers(value):
    with pytest.raises(CatalogError):
        number(value)


def test_preserves_decimal_precision_and_zero():
    assert number("0") == 0
    assert number("0.123456789012345678") == Decimal("0.123456789012345678")


def test_barcode_canonical_identity():
    assert canonical_gtin("036000291452") == canonical_gtin("00036000291452")
    with pytest.raises(CatalogError):
        canonical_gtin("036000291453")


@pytest.mark.parametrize(
    "basis,unit,yield_,amount,expected",
    [
        ("per_recipe", "servings", "4", "1.5", "300"),
        ("per_serving", "servings", None, "1.5", "1200"),
        ("per_100g", "g", None, "25", "200"),
    ],
)
def test_portion_applies_the_basis_once(basis, unit, yield_, amount, expected):
    entry = {
        "basis": basis,
        "yield_servings": yield_,
        "basis_grams": "100",
        "nutrients": {name: "800" for name in NUTRIENTS},
    }
    assert Decimal(portion(entry, amount, unit)["nutrients"]["calories"]) == Decimal(expected)
    with pytest.raises(CatalogError):
        portion(entry, amount, "cups")


def test_missing_stays_unknown():
    entry = {"basis": "per_serving", "nutrients": {"calories": "0"}}
    assert portion(entry, 1, "servings")["nutrients"]["calories"] == "0"
    assert portion(entry, 1, "servings")["nutrients"]["fiber_g"] is None


def test_ready_label_does_not_certify_nutrients():
    assert "NUTRIENT_MISSING" in assess("ingredient", {"display_status": "user_ready"})


def test_review_is_bound_to_record_and_requires_independent_evidence():
    row = {
        "id": "00000000-0000-4000-8000-000000000001",
        "name": "Synthetic",
        "display_status": "user_ready",
    }
    review = {
        "source_fingerprint": fingerprint({"kind": "ingredient", "record": row, "profile": None}),
        "canonical": {"basis": "per_100g", **{k: "1" for k in NUTRIENTS}},
        "evidence": "Synthetic test evidence",
        "identity_verified": True,
        "rights_confirmed": True,
        "basis_verified": True,
        "nutrition_verified": True,
    }
    entry = approved_entry("ingredient", row, review)
    assert entry["can_edit"] is False
    assert entry["nutrients"]["carbs_g"] == "1"
    with pytest.raises(CatalogError):
        approved_entry("ingredient", {**row, "name": "Changed"}, review)
    with pytest.raises(CatalogError):
        approved_entry("ingredient", row, {**review, "rights_confirmed": False})
