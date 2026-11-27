"""Prepare an unapproved, source-bound review form for ONE candidate."""

import argparse
import json
from pathlib import Path

from backend.app.services.catalog.contracts import (
    CatalogError,
    NUTRIENTS,
    REVIEW_FLAGS,
    fingerprint,
)
from scripts.catalog.package import read_dataset, validate_relationships


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("kind", choices=("recipe", "ingredient", "product"))
    parser.add_argument("source_id")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    if (
        not args.output.resolve().is_relative_to((root / ".cache").resolve())
        or args.output.exists()
    ):
        raise CatalogError("Choose a new private review file under .cache")
    receipt = validate_relationships(args.package)
    row = next(
        (r for r in read_dataset(args.package, args.kind + "s") if r["id"] == args.source_id), None
    )
    if row is None:
        raise CatalogError("Candidate does not exist in this snapshot")
    profile = (
        next(
            (
                r
                for r in read_dataset(args.package, "recipe_nutrition_profiles")
                if r["recipe_id"] == args.source_id
            ),
            None,
        )
        if args.kind == "recipe"
        else None
    )
    review = {
        "kind": args.kind,
        "source_id": args.source_id,
        "source_fingerprint": fingerprint({"kind": args.kind, "record": row, "profile": profile}),
        **{flag: False for flag in REVIEW_FLAGS},
        "evidence": "",
        "canonical": {
            "basis": None,
            "basis_grams": None,
            "yield_servings": None,
            **{k: None for k in NUTRIENTS},
        },
    }
    value = {
        "format": "glycolens-catalog-review-v1",
        "release_id": receipt["release_id"],
        "package_fingerprint": receipt["package_fingerprint"],
        "reviews": [review],
    }
    args.output.write_text(json.dumps(value, indent=2), encoding="utf-8")
    print(json.dumps({"review_form_created": True, "approved": False}))


if __name__ == "__main__":
    try:
        main()
    except (CatalogError, ValueError, OSError) as exc:
        print(json.dumps({"review_form": "FAIL", "error_type": type(exc).__name__}))
        raise SystemExit(2) from None
