"""Pure catalog rules. Source readiness never substitutes for field verification."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
import hashlib
import json
from typing import Any
from uuid import UUID
from urllib.parse import urlsplit, urlunsplit

NUTRIENTS = ("calories", "carbs_g", "protein_g", "fat_g", "fiber_g")
SOURCE_FIELDS = ("calories", "total_carbs_g", "protein_g", "total_fat_g", "dietary_fiber_g")
REVIEW_FLAGS = ("identity_verified", "rights_confirmed", "basis_verified", "nutrition_verified")


class CatalogError(ValueError):
    """Safe domain error; never include connection strings or complete records."""


def number(value: Any, *, positive: bool = False) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise CatalogError("A finite numeric value is required")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise CatalogError("A finite numeric value is required") from None
    if not result.is_finite() or result < 0 or (positive and result <= 0):
        raise CatalogError("A finite nonnegative value is required")
    return result


def canonical_json(value: Any) -> str:
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )


def fingerprint(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def valid_gtin(value: Any) -> bool:
    if not isinstance(value, str) or not value.isascii() or not value.isdigit():
        return False
    if len(value) not in (8, 12, 13, 14):
        return False
    total = sum(int(d) * (3 if i % 2 == 0 else 1) for i, d in enumerate(reversed(value[:-1])))
    return (10 - total % 10) % 10 == int(value[-1])


def canonical_gtin(value: str) -> str:
    if not valid_gtin(value):
        raise CatalogError("Invalid GTIN")
    return value.zfill(14)


def serving_label_conflict(label, grams) -> bool:
    """Compare only an explicit whole gram label; never infer cups or ounces."""
    import re

    if not isinstance(label, str) or len(label) > 100:
        return False
    match = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)\s*(?:g|gram|grams)", label.strip().lower())
    if not match:
        return False
    try:
        numeric = number(grams, positive=True)
        return abs(Decimal(match[1]) - numeric) > max(Decimal("0.01"), numeric * Decimal("0.01"))
    except CatalogError:
        return False


def assess(kind: str, record: dict, profile: dict | None = None) -> list[str]:
    if kind not in {"recipe", "ingredient", "product"}:
        raise CatalogError("Unsupported entity type")
    reasons = []
    if record.get("display_status") != "user_ready":
        reasons.append("SOURCE_NOT_READY")
    if kind == "product" and record.get("soft_deleted_at") is not None:
        reasons.append("SOURCE_DELETED")
    source = profile if kind == "recipe" else record
    if source is None:
        return reasons + ["PROFILE_MISSING"]
    for field in SOURCE_FIELDS:
        if source.get(field) is None:
            reasons.append("NUTRIENT_MISSING")
        else:
            try:
                number(source[field])
            except CatalogError:
                reasons.append("NUTRIENT_INVALID")
    try:
        energy, carbs, protein, fat, fiber = [number(source.get(f)) for f in SOURCE_FIELDS]
        if fiber > carbs:
            reasons.append("FIBER_EXCEEDS_CARBS")
        estimate = 4 * (carbs + protein) + 9 * fat
        if abs(energy - estimate) > max(Decimal("50"), estimate * Decimal("0.35")):
            reasons.append("ENERGY_REQUIRES_REVIEW")
    except CatalogError:
        pass
    if kind == "recipe":
        if source.get("per_basis") not in {"per_recipe", "per_serving"}:
            reasons.append("BASIS_UNKNOWN")
        try:
            if number(record.get("servings"), positive=True) != number(
                source.get("servings"), positive=True
            ):
                reasons.append("YIELD_CONFLICT")
        except CatalogError:
            reasons.append("YIELD_INVALID")
        if any(
            tag in str(source.get("data_source", "")).lower()
            for tag in ("claude", "llm", "estimated", "test-")
        ):
            reasons.append("SOURCE_REQUIRES_REVIEW")
    if kind == "product":
        if serving_label_conflict(record.get("serving_size"), record.get("serving_size_g")):
            reasons.append("SERVING_LABEL_CONFLICT")
        if not valid_gtin(record.get("gtin")):
            reasons.append("INVALID_GTIN")
        try:
            number(record.get("serving_size_g"), positive=True)
        except CatalogError:
            reasons.append("SERVING_MASS_INVALID")
    return sorted(set(reasons))


def approved_entry(kind: str, record: dict, review: dict, profile: dict | None = None) -> dict:
    """A reviewer must bind authority evidence to this exact source record/profile."""
    if kind not in {"recipe", "ingredient", "product"}:
        raise CatalogError("Unsupported entity type")
    try:
        UUID(record["id"])
    except (ValueError, TypeError, KeyError):
        raise CatalogError("A source UUID is required") from None
    expected = fingerprint({"kind": kind, "record": record, "profile": profile})
    if review.get("source_fingerprint") != expected:
        raise CatalogError("Review does not match the source snapshot")
    if not all(review.get(flag) is True for flag in REVIEW_FLAGS):
        raise CatalogError("Independent source verification is incomplete")
    if (
        not isinstance(review.get("evidence"), str)
        or not 1 <= len(review["evidence"].strip()) <= 10000
    ):
        raise CatalogError("Review evidence is required")
    canonical = review.get("canonical")
    if not isinstance(canonical, dict):
        raise CatalogError("Reviewed canonical values are required")
    basis = canonical.get("basis")
    if basis not in {"per_100g", "per_recipe", "per_serving"}:
        raise CatalogError("Unknown canonical nutrient basis")
    if kind != "recipe" and basis != "per_100g":
        raise CatalogError("Ingredients and products require reviewed per-100-g facts")
    if basis == "per_100g" and canonical.get("basis_grams", "100") not in (100, "100"):
        raise CatalogError("Per-100-g facts require a 100-g basis")
    nutrients = {name: str(number(canonical.get(name))) for name in NUTRIENTS}
    if any(number(value) > 1000000000 for value in nutrients.values()):
        raise CatalogError("Canonical nutrient exceeds the supported numeric range")
    yield_servings = None
    if basis == "per_recipe":
        yield_servings = str(number(canonical.get("yield_servings"), positive=True))
        if number(yield_servings) > 10000:
            raise CatalogError("Canonical yield exceeds the supported limit")
    if record.get("display_status") != "user_ready" or record.get("soft_deleted_at") is not None:
        raise CatalogError("Only active source-ready records may be admitted")
    gtin = None
    if kind == "product":
        if valid_gtin(record.get("gtin")):
            gtin = canonical_gtin(record["gtin"])
        elif canonical.get("allow_name_only") is not True:
            raise CatalogError("Invalid GTIN; explicit name-only review is required")
    result = {
        "kind": kind,
        "source_id": record["id"],
        "name": record.get("title") or record.get("name"),
        "basis": basis,
        "basis_grams": "100" if basis == "per_100g" else None,
        "yield_servings": yield_servings,
        "nutrients": nutrients,
        "gtin": gtin,
        "source_fingerprint": expected,
        "evidence": review["evidence"],
        "instructions": record.get("instructions")
        if kind == "recipe" and canonical.get("include_instructions", True)
        else None,
        "can_edit": False,
    }
    raw_url = record.get("source_url") or record.get("product_url")
    source_url = None
    if isinstance(raw_url, str):
        try:
            parsed = urlsplit(raw_url)
            if (
                parsed.scheme in {"https", "http"}
                and parsed.hostname
                and not parsed.username
                and not parsed.password
            ):
                source_url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))[:2000]
        except ValueError:
            pass
    result["attribution"] = {
        "source": record.get("source_type")
        or record.get("source_system")
        or ("USDA" if record.get("usda_fdc_id") else "Source catalog"),
        "url": source_url,
    }
    if kind == "recipe" and canonical.get("components") is not None:
        components = canonical["components"]
        if not isinstance(components, list) or not 1 <= len(components) <= 100:
            raise CatalogError("Invalid bounded recipe components")
        checked = []
        for component in components:
            try:
                source_id = str(UUID(component["source_id"]))
            except (KeyError, ValueError, TypeError):
                raise CatalogError("Recipe component requires a source UUID") from None
            grams = number(component.get("grams"), positive=True)
            if grams > 10000:
                raise CatalogError("Recipe component exceeds supported mass")
            checked.append(
                {
                    "source_id": source_id,
                    "grams": str(grams),
                    "is_optional": bool(component.get("is_optional")),
                }
            )
        result["components"] = checked
    if not isinstance(result["name"], str) or not 1 <= len(result["name"].strip()) <= 500:
        raise CatalogError("A bounded name is required")
    result["fingerprint"] = fingerprint(result)
    return result


def entries_digest(entries: list[dict]) -> str:
    """Portable receipt, also recomputed by PostgreSQL before a release is sealed."""
    value = "".join(
        e["fingerprint"] for e in sorted(entries, key=lambda e: (e["kind"], e["source_id"]))
    )
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def portion(entry: dict, amount: Any, unit: str) -> dict:
    value = number(amount, positive=True)
    if value > 10000:
        raise CatalogError("Portion exceeds the supported limit")
    basis = entry.get("basis")
    if basis == "per_100g" and unit == "g":
        multiplier = value / number(entry.get("basis_grams"), positive=True)
    elif basis == "per_recipe" and unit == "servings":
        multiplier = value / number(entry.get("yield_servings"), positive=True)
    elif basis == "per_serving" and unit == "servings":
        multiplier = value
    else:
        raise CatalogError("Portion unit is incompatible with the verified basis")
    result = {}
    for name in NUTRIENTS:
        raw = entry.get("nutrients", {}).get(name)
        result[name] = None if raw is None else str(number(raw) * multiplier)
    return {
        "amount": str(value),
        "unit": unit,
        "nutrients": result,
        "entry_fingerprint": entry.get("fingerprint"),
        "calculation": "catalog_decimal_v1",
    }
