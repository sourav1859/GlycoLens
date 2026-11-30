"""Discovery capability vocabulary and signed, query-bound pagination cursors."""

import base64
import hashlib
import hmac
import json
import os
from urllib.parse import urlsplit, urlunsplit

from backend.app.services.catalog.contracts import CatalogError, canonical_json

POLICY = "full_catalog_v2"
REASONS = (
    "SOURCE_NOT_READY",
    "SOURCE_DELETED",
    "PROFILE_MISSING",
    "NUTRIENT_MISSING",
    "NUTRIENT_INVALID",
    "FIBER_EXCEEDS_CARBS",
    "ENERGY_REQUIRES_REVIEW",
    "BASIS_UNKNOWN",
    "YIELD_CONFLICT",
    "YIELD_INVALID",
    "SOURCE_REQUIRES_REVIEW",
    "INVALID_GTIN",
    "SERVING_MASS_INVALID",
    "GENERATED_LINEAGE",
    "PER_100G_PHYSICAL_BOUND",
    "FACT_AUTHORITY_AMBIGUOUS",
    "FACT_VALUE_CONFLICT",
    "FACT_VALUE_INVALID",
    "SERVING_EXCEEDS_PACKAGE",
    "COMPOSITION_MISSING",
    "COMPOSITION_NOT_ADMITTED",
    "COMPONENT_AMOUNT_TOO_LARGE",
    "COMPONENT_MASS_INVALID",
    "TOO_MANY_COMPONENTS",
    "FACT_UNIT_UNSUPPORTED",
    "SERVING_LABEL_CONFLICT",
)


def reason_bits(reasons):
    return sum(1 << REASONS.index(reason) for reason in set(reasons))


def reason_names(bits):
    return [name for i, name in enumerate(REASONS) if int(bits) & (1 << i)]


def safe_url(value):
    if not isinstance(value, str):
        return None
    try:
        p = urlsplit(value)
        if p.scheme in {"http", "https"} and p.hostname and not p.username and not p.password:
            return urlunsplit((p.scheme, p.netloc, p.path, "", ""))[:2000]
    except ValueError:
        pass
    return None


def safe_image_url(value):
    """No proxy: allow only reviewed HTTPS image hosts; drop tracking fragments."""
    clean = safe_url(value)
    if clean:
        parsed = urlsplit(clean)
        host = (parsed.hostname or "").lower()
        if (
            parsed.scheme == "https"
            and host
            in {
                "i5.walmartimages.com",
                "i5.walmartimages.ca",
                "www.kroger.com",
                "images.kroger.com",
                "www.themealdb.com",
                "www.allrecipes.com",
            }
            and parsed.netloc.lower() in {host, host + ":443"}
        ):
            return clean
    return None


def _key():
    value = os.environ.get("SUPABASE_SECRET_KEY") or os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    if not value:
        raise RuntimeError("Server cursor configuration is unavailable")
    return ("glycolens-discovery-cursor-v1:" + value).encode()


def cursor_encode(context, release, position):
    raw = canonical_json({"context": context, "release": release, "position": position}).encode()
    body = base64.urlsafe_b64encode(raw).decode().rstrip("=")
    return body + "." + hmac.new(_key(), body.encode(), hashlib.sha256).hexdigest()


def cursor_decode(token, context):
    try:
        if len(token) > 8192:
            raise ValueError
        body, signature = token.split(".")
        expected = hmac.new(_key(), body.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(expected, signature):
            raise ValueError
        value = json.loads(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)))
        if value["context"] != context or not value["release"]:
            raise ValueError
        return value
    except (ValueError, KeyError, TypeError, UnicodeError):
        raise CatalogError("Invalid or mismatched catalog cursor") from None
