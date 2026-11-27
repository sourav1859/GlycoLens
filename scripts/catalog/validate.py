"""Validate private packages and compile independently reviewed canonical entries."""

import argparse
import json
from pathlib import Path

from backend.app.services.catalog.contracts import CatalogError, approved_entry, assess, fingerprint
from scripts.catalog.package import read_dataset, validate_relationships


def compile_review(root: Path, review: dict) -> list[dict]:
    receipt = validate_relationships(root)
    if (
        review.get("format") != "glycolens-catalog-review-v1"
        or review.get("release_id") != receipt["release_id"]
        or review.get("package_fingerprint") != receipt["package_fingerprint"]
    ):
        raise CatalogError("Review does not identify this exact package")
    profiles = {}
    for row in read_dataset(root, "recipe_nutrition_profiles"):
        if row["recipe_id"] in profiles:
            raise CatalogError("Recipe has multiple profiles")
        profiles[row["recipe_id"]] = row
    wanted = {}
    for entry in review.get("reviews", []):
        key = (entry.get("kind"), entry.get("source_id"))
        if key in wanted or key[0] not in {"recipe", "ingredient", "product"}:
            raise CatalogError("Duplicate or invalid review identity")
        wanted[key] = entry
    approved = []
    for kind, dataset in (
        ("recipe", "recipes"),
        ("ingredient", "ingredients"),
        ("product", "products"),
    ):
        for row in read_dataset(root, dataset):
            key = (kind, row["id"])
            if key in wanted:
                approved.append(
                    approved_entry(
                        kind,
                        row,
                        wanted.pop(key),
                        profiles.get(row["id"]) if kind == "recipe" else None,
                    )
                )
    if wanted:
        raise CatalogError("Review references an entity outside the selected snapshot")
    codes = [entry["gtin"] for entry in approved if entry["gtin"]]
    if len(codes) != len(set(codes)):
        raise CatalogError("Canonical GTIN collision")
    ingredient_ids = {e["source_id"] for e in approved if e["kind"] == "ingredient"}
    for entry in approved:
        if any(c["source_id"] not in ingredient_ids for c in entry.get("components", [])):
            raise CatalogError("Recipe component lacks an admitted ingredient")
    return approved


def assess_package(root: Path):
    report = validate_relationships(root)
    profiles = {}
    for row in read_dataset(root, "recipe_nutrition_profiles"):
        if row["recipe_id"] in profiles:
            raise CatalogError("Recipe has multiple profiles")
        profiles[row["recipe_id"]] = row
    summary = {}
    for kind, dataset in (
        ("recipe", "recipes"),
        ("ingredient", "ingredients"),
        ("product", "products"),
    ):
        counts = {"candidates": 0, "structural_pass": 0, "reason_counts": {}}
        for row in read_dataset(root, dataset):
            reasons = assess(kind, row, profiles.get(row["id"]) if kind == "recipe" else None)
            counts["candidates"] += 1
            counts["structural_pass"] += not reasons
            for reason in reasons:
                counts["reason_counts"][reason] = counts["reason_counts"].get(reason, 0) + 1
        summary[kind] = counts
    return {**report, "assessment": summary, "independently_approved": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--review", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = assess_package(args.package)
        if args.review:
            review = json.loads(args.review.read_text(encoding="utf-8"))
            entries = compile_review(args.package, review)
            result.update(
                admitted_entries=len(entries),
                approval_type=review.get("approval_type", "independently_reviewed"),
                independent_external_nutrition_verification=review.get(
                    "independent_external_nutrition_verification", True
                ),
                approved_entries_fingerprint=fingerprint(entries),
            )
        value = json.dumps(result, indent=2)
        if args.output:
            if not args.output.resolve().is_relative_to(Path(".cache").resolve()):
                raise CatalogError("Keep private validation results under .cache")
            args.output.write_text(value, encoding="utf-8")
        print(value)
    except (CatalogError, ValueError, OSError) as exc:
        print(json.dumps({"validation": "FAIL", "error_type": type(exc).__name__}))
        raise SystemExit(2) from None


if __name__ == "__main__":
    main()
