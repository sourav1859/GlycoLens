"""Private, lossless JSONL packages, checked before any target operation."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path
from uuid import UUID

from backend.app.services.catalog.contracts import CatalogError, fingerprint
from scripts.catalog.specs import BY_NAME

FORMAT = "glycolens-catalog-jsonl-v1"


def scalar(value):
    if isinstance(value, (Decimal, UUID, date, datetime)):
        return str(value)
    raise TypeError("Unsupported source value")


def encoded_row(row):
    # Decimal strings prevent binary-float loss; JSON null/arrays stay distinct.
    return (
        json.dumps(
            row,
            default=scalar,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")


def write_dataset(root: Path, name: str, rows):
    if name not in BY_NAME:
        raise CatalogError("Unknown dataset")
    path = root / (name + ".jsonl.gz")
    raw_hash = hashlib.sha256()
    count = raw_bytes = 0
    with path.open("xb") as stream:
        with gzip.GzipFile(filename="", fileobj=stream, mode="wb", mtime=0) as zipped:
            for row in rows:
                if set(row) != set(BY_NAME[name].columns.split(",")):
                    raise CatalogError("Source columns differ from the reviewed projection")
                value = encoded_row(row)
                raw_hash.update(value)
                zipped.write(value)
                count += 1
                raw_bytes += len(value)
    return {
        "file": path.name,
        "rows": count,
        "raw_bytes": raw_bytes,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "raw_sha256": raw_hash.hexdigest(),
        "compressed_bytes": path.stat().st_size,
        "columns": BY_NAME[name].columns.split(","),
    }


def read_dataset(root: Path, name: str):
    with gzip.open(root / (name + ".jsonl.gz"), "rt", encoding="utf-8") as stream:
        for line in stream:
            yield json.loads(line)


def verify_package(root: Path) -> dict:
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("format") != FORMAT or set(manifest.get("datasets", {})) != set(BY_NAME):
        raise CatalogError("Unsupported or incomplete package")
    UUID(manifest["release_id"])
    for name, receipt in manifest["datasets"].items():
        if receipt.get("file") != name + ".jsonl.gz" or receipt.get("columns") != BY_NAME[
            name
        ].columns.split(","):
            raise CatalogError("Package projection or filename differs")
        path = root / receipt["file"]
        if path.is_symlink() or not path.is_file():
            raise CatalogError("Dataset is missing or is a symbolic link")
        if (
            path.stat().st_size != receipt["compressed_bytes"]
            or hashlib.sha256(path.read_bytes()).hexdigest() != receipt["sha256"]
        ):
            raise CatalogError("Compressed checksum mismatch")
        raw_hash = hashlib.sha256()
        count = size = 0
        with gzip.open(path, "rb") as stream:
            for line in stream:
                raw_hash.update(line)
                size += len(line)
                row = json.loads(line)
                if set(row) != set(receipt["columns"]):
                    raise CatalogError("Dataset columns differ")
                count += 1
        if (count, size, raw_hash.hexdigest()) != (
            receipt["rows"],
            receipt["raw_bytes"],
            receipt["raw_sha256"],
        ):
            raise CatalogError("Uncompressed count/checksum mismatch")
    return manifest


def validate_relationships(root: Path) -> dict:
    manifest = verify_package(root)
    identities = {}
    for name, spec in BY_NAME.items():
        found = set()
        for row in read_dataset(root, name):
            key = tuple(str(row[k]) for k in spec.key)
            if key in found or any(row[k] is None for k in spec.key):
                raise CatalogError("Duplicate or missing source identity")
            found.add(key)
        identities[name] = found
    for name, references in {
        "recipes": (("cuisine_id", "cuisines", True),),
        "recipe_ingredients": (
            ("recipe_id", "recipes", False),
            ("ingredient_id", "ingredients", True),
            ("product_id", "products", True),
        ),
        "recipe_nutrition_profiles": (("recipe_id", "recipes", False),),
        "product_ingredients": (
            ("product_id", "products", False),
            ("ingredient_id", "ingredients", False),
        ),
        "product_category_mapping": (
            ("product_id", "products", False),
            ("category_id", "product_categories", False),
        ),
        "nutrition_facts": (("nutrient_id", "nutrition_definitions", False),),
        "cuisines": (("parent_cuisine_id", "cuisines", True),),
        "unit_conversions": (("ingredient_id", "ingredients", True),),
        "ingredient_measures": (("ingredient_id", "ingredients", True),),
    }.items():
        for row in read_dataset(root, name):
            for field, parent, nullable in references:
                value = row[field]
                if value is None and nullable:
                    continue
                if (str(value),) not in identities[parent]:
                    raise CatalogError("Unresolved catalog dependency")
            if (
                name == "recipe_ingredients"
                and row["ingredient_id"] is None
                and row["product_id"] is None
            ):
                raise CatalogError("Recipe line has no ingredient/product")
    for name in ("nutrition_facts", "data_lineage"):
        mapping = (
            {"recipe": "recipes", "ingredient": "ingredients", "product": "products"}
            if name == "nutrition_facts"
            else {k: k for k in ("recipes", "ingredients", "products")}
        )
        for row in read_dataset(root, name):
            parent = mapping.get(row["entity_type"])
            if parent is None or (str(row["entity_id"]),) not in identities[parent]:
                raise CatalogError("Invalid provenance entity mapping")
    return {
        "release_id": manifest["release_id"],
        "package_fingerprint": fingerprint(manifest),
        "rows": sum(x["rows"] for x in manifest["datasets"].values()),
        "relationships": "PASS",
        "publication_approved": False,
    }
