"""Full catalog action eligibility is independent from discovery and customization."""

from pathlib import Path

import pytest

from scripts.catalog.select_release import select
from backend.app.services.catalog.contracts import CatalogError
from backend.app.services.catalog.discovery import (
    cursor_decode,
    cursor_encode,
    reason_bits,
    reason_names,
    safe_url,
)


def test_expansion_is_explicit_and_owner_confirmation_is_still_required():
    with pytest.raises(ValueError, match="confirmation"):
        select(Path("unused"), expanded=True)


def test_cursors_bind_context_and_reject_tampering(monkeypatch):
    monkeypatch.setenv("SUPABASE_SECRET_KEY", "synthetic-private-key-for-test-only")
    context = {"kind": "recipe", "q": "rice"}
    token = cursor_encode(context, "synthetic-release", {"name": "Rice", "bucket": 0})
    assert cursor_decode(token, context)["position"]["name"] == "Rice"
    for invalid, ctx in (
        (token + "x", context),
        (token, {"kind": "product", "q": "rice"}),
        ("invalid", context),
        ("x" * 8193, context),
    ):
        with pytest.raises(CatalogError):
            cursor_decode(invalid, ctx)


def test_reason_encoding_is_exact_and_unknown_reason_fails():
    flags = ["NUTRIENT_MISSING", "INVALID_GTIN", "GENERATED_LINEAGE"]
    assert set(reason_names(reason_bits(flags))) == set(flags)
    with pytest.raises(ValueError):
        reason_bits(["UNREVIEWED_NEW_RULE"])


@pytest.mark.parametrize(
    "value,expected",
    [
        ("https://example.invalid/source?token=private#part", "https://example.invalid/source"),
        ("https://user:password@example.invalid/source", None),
        ("javascript:alert(1)", None),
        (None, None),
    ],
)
def test_source_links_are_sanitized(value, expected):
    assert safe_url(value) == expected
