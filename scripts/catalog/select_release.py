"""Compile the owner-confirmed current release with explicit automatic exclusions.

Source-owner approval and automated plausibility checks are recorded separately;
this is not independent laboratory validation or a medical certification.
"""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from backend.app.services.catalog.contracts import (
    CatalogError,
    NUTRIENTS,
    SOURCE_FIELDS,
    REVIEW_FLAGS,
    assess,
    fingerprint,
    number,
)
from scripts.catalog.package import read_dataset, validate_relationships

EVIDENCE = (
    "User authorized this project's migration and confirmed on 2026-11-23 that the current "
    "source database is the latest release with no corrections pending. Values retain source "
    "authority; automatic exclusions and basis handling recorded in selection-report.json. "
    "No independent nutrition or clinical certification claimed; scope is GlycoLens project use."
)


def plausible_density(values):
    """Broad physical bound, not evidence of nutritional accuracy."""
    try:
        energy, carbs, protein, fat, fiber = (number(values[f]) for f in SOURCE_FIELDS)
        return (
            energy <= 1000
            and max(carbs, protein, fat, fiber) <= 100
            and carbs + protein + fat <= 103
        )
    except CatalogError:
        return False


def select(root: Path, *, confirmed=False, expanded=False, diagnostics=None):
    if not confirmed:
        raise CatalogError("Explicit current-source-owner confirmation is required")
    receipt = validate_relationships(root)
    profiles = {r["recipe_id"]: r for r in read_dataset(root, "recipe_nutrition_profiles")}
    ingredients = {r["id"]: r for r in read_dataset(root, "ingredients")}
    products = {r["id"]: r for r in read_dataset(root, "products")}
    lineage = defaultdict(set)
    for r in read_dataset(root, "data_lineage"):
        lineage[(r["entity_type"], r["entity_id"])].add(str(r["source_system"]).lower())
    definitions = {r["id"]: r["nutrient_code"] for r in read_dataset(root, "nutrition_definitions")}
    facts = defaultdict(list)
    for r in read_dataset(root, "nutrition_facts"):
        facts[(r["entity_type"], r["entity_id"], definitions[r["nutrient_id"]])].append(r)
    lines = defaultdict(list)
    for r in read_dataset(root, "recipe_ingredients"):
        lines[r["recipe_id"]].append(r)
    reasons = defaultdict(Counter)
    selected = []
    diagnostics = diagnostics if diagnostics is not None else {}
    codes = ("calories-energy", "total-carbohydrates", "protein", "total-fat", "dietary-fiber")

    def flagged(kind, row, profile=None):
        flags = set(assess(kind, row, profile))
        if any(
            any(tag in source for tag in ("llm", "claude", "estimated", "synthetic", "test-"))
            for source in lineage[(kind + "s", row["id"])]
        ):
            flags.add("GENERATED_LINEAGE")
        return flags

    def review(kind, row, source, basis, components=None):
        canonical = {
            "basis": basis,
            **{k: str(number(source[f])) for k, f in zip(NUTRIENTS, SOURCE_FIELDS)},
        }
        if basis == "per_recipe":
            canonical["yield_servings"] = str(number(row["servings"], positive=True))
        if basis == "per_100g":
            canonical["basis_grams"] = "100"
        if components is not None:
            canonical["components"] = components
        if kind == "product" and expanded:
            canonical["allow_name_only"] = True
        if expanded:
            canonical["include_instructions"] = False
        return {
            "kind": kind,
            "source_id": row["id"],
            "source_fingerprint": fingerprint(
                {"kind": kind, "record": row, "profile": source if kind == "recipe" else None}
            ),
            **{flag: True for flag in REVIEW_FLAGS},
            "evidence": "Owner-confirmed source, 2026-11-23; full_catalog_v1 checks; no independent nutrition certification."
            if expanded
            else EVIDENCE,
            "canonical": canonical,
        }

    admitted_ingredients = set()
    for row in ingredients.values():
        flags = flagged("ingredient", row)
        if not plausible_density(row):
            flags.add("PER_100G_PHYSICAL_BOUND")
        # Ingredients have explicitly per-100-g fact rows; require agreement, not a guessed conversion.
        for field, code in zip(SOURCE_FIELDS, codes):
            evidence = facts[("ingredient", row["id"], code)]
            if len(evidence) != 1 or evidence[0]["per_amount"] != "per_100g":
                flags.add("FACT_AUTHORITY_AMBIGUOUS")
                continue
            if evidence[0]["unit"] != ("kcal" if code == "calories-energy" else "g"):
                flags.add("FACT_UNIT_UNSUPPORTED")
            try:
                if abs(number(row[field]) - number(evidence[0]["amount"])) > number("0.01"):
                    flags.add("FACT_VALUE_CONFLICT")
            except CatalogError:
                flags.add("FACT_VALUE_INVALID")
        diagnostics[("ingredient", row["id"])] = sorted(flags)
        if flags:
            reasons["ingredient"].update(flags)
            continue
        selected.append(review("ingredient", row, row, "per_100g"))
        admitted_ingredients.add(row["id"])
    for row in products.values():
        flags = flagged("product", row)
        if expanded:
            flags.discard("INVALID_GTIN")
        # Product summary columns are per serving, as their retained fact rows declare.
        # Normalize to 100g only with a positive gram serving and consistent fact basis.
        for field, code in zip(SOURCE_FIELDS, codes):
            evidence = facts[("product", row["id"], code)]
            if len(evidence) != 1 or evidence[0]["per_amount"] not in ("serving", "per_serving"):
                flags.add("FACT_AUTHORITY_AMBIGUOUS")
                continue
            if evidence[0]["unit"] != ("kcal" if code == "calories-energy" else "g"):
                flags.add("FACT_UNIT_UNSUPPORTED")
            try:
                if abs(number(row[field]) - number(evidence[0]["amount"])) > number("0.01"):
                    flags.add("FACT_VALUE_CONFLICT")
            except CatalogError:
                flags.add("FACT_VALUE_INVALID")
        try:
            mass = number(row["serving_size_g"], positive=True)
            package = (
                number(row["package_weight_g"], positive=True)
                if row.get("package_weight_g") is not None
                else None
            )
            if package is not None and mass > package:
                flags.add("SERVING_EXCEEDS_PACKAGE")
        except CatalogError:
            flags.add("SERVING_MASS_INVALID")
        diagnostics[("product", row["id"])] = sorted(flags)
        if flags:
            reasons["product"].update(flags)
            continue
        normalized = {f: number(row[f]) * 100 / mass for f in SOURCE_FIELDS}
        if not plausible_density(normalized):
            diagnostics[("product", row["id"])] = ["PER_100G_PHYSICAL_BOUND"]
            reasons["product"].update(["PER_100G_PHYSICAL_BOUND"])
            continue
        selected.append(review("product", row, normalized, "per_100g"))
    for row in read_dataset(root, "recipes"):
        profile = profiles.get(row["id"])
        flags = flagged("recipe", row, profile)
        composition_flags = set()
        if not lines[row["id"]]:
            composition_flags.add("COMPOSITION_MISSING")
        components = []
        for line in lines[row["id"]]:
            if line["product_id"] is not None or line["ingredient_id"] not in admitted_ingredients:
                composition_flags.add("COMPOSITION_NOT_ADMITTED")
                continue
            try:
                grams = number(line["quantity_normalized_g"], positive=True)
                if grams > 10000:
                    composition_flags.add("COMPONENT_AMOUNT_TOO_LARGE")
                components.append(
                    {
                        "source_id": line["ingredient_id"],
                        "grams": str(grams),
                        "is_optional": line["is_optional"],
                        "order": line["ingredient_order"],
                    }
                )
            except CatalogError:
                composition_flags.add("COMPONENT_MASS_INVALID")
        if len(components) > 100:
            composition_flags.add("TOO_MANY_COMPONENTS")
        if profile:
            for field, code in zip(SOURCE_FIELDS, codes):
                evidence = facts[("recipe", row["id"], code)]
                if len(evidence) != 1 or evidence[0]["per_amount"] != profile["per_basis"]:
                    flags.add("FACT_AUTHORITY_AMBIGUOUS")
                    continue
                if evidence[0]["unit"] != ("kcal" if code == "calories-energy" else "g"):
                    flags.add("FACT_UNIT_UNSUPPORTED")
                try:
                    if abs(number(profile[field]) - number(evidence[0]["amount"])) > number("0.01"):
                        flags.add("FACT_VALUE_CONFLICT")
                except CatalogError:
                    flags.add("FACT_VALUE_INVALID")
        diagnostics[("recipe", row["id"])] = sorted(flags | composition_flags)
        if not expanded:
            flags.update(composition_flags)
        if flags:
            reasons["recipe"].update(flags)
            continue
        selected.append(
            review(
                "recipe",
                row,
                profile,
                profile["per_basis"],
                components if not composition_flags else None,
            )
        )
    review_set = {
        "format": "glycolens-catalog-review-v1",
        "release_id": receipt["release_id"],
        "package_fingerprint": receipt["package_fingerprint"],
        "reviews": selected,
        "approval_type": "source_owner_current_release_plus_explicit_automated_exclusions",
        "independent_external_nutrition_verification": False,
    }
    report = {
        "source_snapshot": receipt["release_id"],
        "selected": dict(Counter(r["kind"] for r in selected)),
        "exclusion_reasons": {k: dict(v) for k, v in reasons.items()},
        "reason_counts_overlap": True,
        "approval_type": review_set["approval_type"],
        "products_source_basis": "per_serving; normalized using serving_size_g",
        "medical_certification": False,
    }
    return review_set, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("--owner-confirmed-current-release", action="store_true")
    parser.add_argument("--revision", default="")
    parser.add_argument(
        "--expanded",
        action="store_true",
        help="Separate logging, barcode and ingredient-editing eligibility",
    )
    args = parser.parse_args()
    if not re.fullmatch(r"(-[a-z0-9]+)?", args.revision):
        raise CatalogError("Use a simple private review revision suffix")
    if not args.package.resolve().is_relative_to(
        (Path(__file__).resolve().parents[2] / ".cache").resolve()
    ):
        raise CatalogError("Use a private package under .cache")
    review, report = select(
        args.package, confirmed=args.owner_confirmed_current_release, expanded=args.expanded
    )
    for name, value in (
        ("approved-review" + args.revision + ".json", review),
        ("selection-report" + args.revision + ".json", report),
    ):
        with (args.package / name).open("x", encoding="utf-8") as stream:
            json.dump(value, stream, indent=2)
    print(json.dumps(report))


if __name__ == "__main__":
    main()
