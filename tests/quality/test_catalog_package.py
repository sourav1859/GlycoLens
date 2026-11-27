import json
from uuid import uuid4

import pytest

from backend.app.services.catalog.contracts import CatalogError, NUTRIENTS, fingerprint
from scripts.catalog.package import FORMAT, validate_relationships, verify_package, write_dataset
from scripts.catalog.specs import DATASETS
from scripts.catalog.validate import compile_review
from scripts.catalog.import_release import prepared_release


def package(tmp_path, overrides=None):
    manifest = {"format": FORMAT, "release_id": str(uuid4()), "datasets": {}}
    for dataset in DATASETS:
        manifest["datasets"][dataset.name] = write_dataset(
            tmp_path, dataset.name, (overrides or {}).get(dataset.name, [])
        )
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return manifest


def test_empty_package_and_empty_review_are_not_publication_approval(tmp_path):
    manifest = package(tmp_path)
    assert validate_relationships(tmp_path)["publication_approved"] is False
    review = {
        "format": "glycolens-catalog-review-v1",
        "release_id": manifest["release_id"],
        "package_fingerprint": fingerprint(manifest),
        "reviews": [],
    }
    assert compile_review(tmp_path, review) == []
    with pytest.raises(CatalogError):
        prepared_release(tmp_path, review)


def test_rejects_tampering_before_target_operation(tmp_path):
    package(tmp_path)
    path = tmp_path / "recipes.jsonl.gz"
    path.write_bytes(path.read_bytes() + b"corrupt")
    with pytest.raises(CatalogError):
        verify_package(tmp_path)


def test_rejects_manifest_path_traversal(tmp_path):
    manifest = package(tmp_path)
    manifest["datasets"]["recipes"]["file"] = "../outside.gz"
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(CatalogError):
        verify_package(tmp_path)


def test_missing_dependency_is_not_silently_removed(tmp_path):
    spec = next(d for d in DATASETS if d.name == "recipe_ingredients")
    line = dict.fromkeys(spec.columns.split(","))
    line.update(id=str(uuid4()), recipe_id=str(uuid4()), ingredient_id=str(uuid4()))
    package(tmp_path, {"recipe_ingredients": [line]})
    with pytest.raises(CatalogError):
        validate_relationships(tmp_path)


def test_source_schema_drift_is_rejected(tmp_path):
    with pytest.raises(CatalogError):
        write_dataset(
            tmp_path, "ingredients", [{"id": "x", "unexpected_customer_field": "never copied"}]
        )


@pytest.mark.parametrize("name", ["unit_conversions", "ingredient_measures"])
def test_lookup_ingredient_dependency_is_checked(tmp_path, name):
    spec = next(d for d in DATASETS if d.name == name)
    row = dict.fromkeys(spec.columns.split(","))
    row.update(id=str(uuid4()), ingredient_id=str(uuid4()))
    package(tmp_path, {name: [row]})
    with pytest.raises(CatalogError):
        validate_relationships(tmp_path)


def test_reviewed_release_is_stable_and_new_facts_get_a_new_release(tmp_path):
    spec = next(d for d in DATASETS if d.name == "ingredients")
    row = dict.fromkeys(spec.columns.split(","))
    row.update(id=str(uuid4()), name="Synthetic food", display_status="user_ready")
    manifest = package(tmp_path, {"ingredients": [row]})
    entry = {
        "kind": "ingredient",
        "source_id": row["id"],
        "source_fingerprint": fingerprint({"kind": "ingredient", "record": row, "profile": None}),
        "evidence": "Synthetic fixture only",
        "identity_verified": True,
        "rights_confirmed": True,
        "basis_verified": True,
        "nutrition_verified": True,
        "canonical": {"basis": "per_100g", **{k: "1" for k in NUTRIENTS}},
    }
    review = {
        "format": "glycolens-catalog-review-v1",
        "release_id": manifest["release_id"],
        "package_fingerprint": fingerprint(manifest),
        "reviews": [entry],
    }
    records, first = prepared_release(tmp_path, review)
    assert len(records) == 1 and first["p_counts"] == {"ingredient": 1}
    assert prepared_release(tmp_path, review)[1] == first
    entry["canonical"]["calories"] = "2"
    assert prepared_release(tmp_path, review)[1]["p_release"] != first["p_release"]


def test_lossless_decimal_null_and_array_roundtrip(tmp_path):
    from decimal import Decimal
    from scripts.catalog.package import read_dataset

    spec = next(d for d in DATASETS if d.name == "ingredients")
    row = dict.fromkeys(spec.columns.split(","))
    row.update(
        id=str(uuid4()),
        name="",
        common_names=["one", "two"],
        calories=Decimal("0.123456789012345678"),
    )
    write_dataset(tmp_path, "ingredients", [row])
    actual = list(read_dataset(tmp_path, "ingredients"))[0]
    assert actual["calories"] == "0.123456789012345678"
    assert actual["common_names"] == ["one", "two"]
    assert actual["name"] == "" and actual["total_carbs_g"] is None
