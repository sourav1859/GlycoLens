"""Lossless archive transport tests; fixtures contain no production foods."""

import hashlib
from uuid import uuid4

import pytest

from backend.app.services.catalog.contracts import CatalogError
from scripts.catalog.archive import archive_batches, verify_rows
from scripts.catalog.package import encoded_row


def test_batches_keep_original_ordinals_when_resuming():
    rows = ({"id": str(uuid4()), "name": "Synthetic"} for _ in range(5))
    batches = list(archive_batches(rows, after=2, max_rows=2))
    assert [[r["_ordinal"] for r in b] for b in batches] == [[3, 4], [5]]


def test_batches_respect_encoded_byte_boundaries():
    rows = [{"name": "界" * 100} for _ in range(4)]
    assert len(list(archive_batches(rows, max_bytes=600))) == 4
    with pytest.raises(CatalogError):
        list(archive_batches(rows, max_bytes=20))


def test_verification_hashes_every_null_decimal_array_and_unicode_value():
    rows = [
        {
            "name": "",
            "amount": "0.123456789012345678900",
            "unknown": None,
            "instructions": ["Synthetic café", "界"],
            "active": False,
        }
    ]
    raw = b"".join(encoded_row(r) for r in rows)
    expected = {"rows": 1, "raw_bytes": len(raw), "raw_sha256": hashlib.sha256(raw).hexdigest()}
    assert verify_rows(iter(rows), expected) == expected
    with pytest.raises(CatalogError):
        verify_rows(iter([{**rows[0], "unknown": ""}]), expected)


@pytest.mark.parametrize("change", ["missing", "duplicate", "changed", "extra"])
def test_verification_rejects_incomplete_or_changed_cloud_content(change):
    row = {"name": "Synthetic", "amount": "1.000"}
    raw = encoded_row(row)
    expected = {"rows": 1, "raw_bytes": len(raw), "raw_sha256": hashlib.sha256(raw).hexdigest()}
    rows = {
        "missing": [],
        "duplicate": [row, row],
        "changed": [{**row, "amount": "1"}],
        "extra": [{**row, "other": None}],
    }[change]
    with pytest.raises(CatalogError):
        verify_rows(iter(rows), expected)


def test_archive_client_rejects_other_projects_before_network():
    from scripts.catalog.archive import ArchiveClient
    from scripts.dev.cloud_preflight import CloudTargetError

    with pytest.raises(CloudTargetError):
        ArchiveClient({"SUPABASE_URL": "https://other.supabase.co"})


def test_archive_http_error_is_redacted_and_rpc_is_allowlisted():
    import httpx
    from scripts.catalog.archive import ArchiveClient

    client = ArchiveClient.__new__(ArchiveClient)
    client.client = httpx.Client(
        base_url="https://synthetic.invalid/",
        transport=httpx.MockTransport(
            lambda request: httpx.Response(400, text="private-source-row")
        ),
    )
    try:
        with pytest.raises(CatalogError, match="Unknown archive"):
            client.call("unapproved_operation", {})
        with pytest.raises(CatalogError) as failure:
            client.call("catalog_archive_read", {})
        assert "private-source-row" not in str(failure.value)
    finally:
        client.close()


def test_generated_sql_matches_versioned_migration():
    from pathlib import Path
    from scripts.catalog.archive_schema import render_schema

    migrations = list(Path("supabase/migrations").glob("*_catalog_complete_source_archive.sql"))
    assert len(migrations) == 1
    assert migrations[0].read_text(encoding="utf-8") == render_schema()
