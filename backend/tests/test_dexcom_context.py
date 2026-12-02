"""Independent authored oracles; no captured provider data or live credentials."""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from fastapi import HTTPException

from backend.app.services.integrations.dexcom.normalization import (
    normalize,
    timestamp,
    eligibility,
    provider_envelope,
)
from backend.app.services.integrations.dexcom.security import encrypt, decrypt


def egv(**changes):
    return dict(
        recordId=str(uuid4()),
        systemTime="2026-01-02T12:10:55Z",
        displayTime="2026-01-02T07:10:55-05:00",
        value=110,
        unit="mg/dL",
        status=None,
        displayDevice="iOS",
        **changes,
    )


@pytest.mark.parametrize(
    "stamp,expected",
    [
        ("2026-11-01T01:30:00-04:00", "2026-11-01T05:30:00+00:00"),
        ("2026-11-01T01:30:00-05:00", "2026-11-01T06:30:00+00:00"),
        ("2026-01-02T12:10:55", "2026-01-02T12:10:55+00:00"),
    ],
)
def test_endpoint_system_clock_oracles(stamp, expected):
    assert timestamp(stamp).isoformat() == expected


@pytest.mark.parametrize("stamp", ["2026-01-02", "not-a-clock", "2026-02-30T12:00:00Z"])
def test_malformed_system_clocks_are_not_midnight_defaults(stamp):
    with pytest.raises(HTTPException):
        timestamp(stamp)


@pytest.mark.parametrize(
    "changed",
    [
        {"recordVersion": "4.0"},
        {"recordType": "events"},
        {"userId": None},
        {"egvs": []},
        {"egvs": {"end": {"systemTime": "2026-01-02T12:00:00"}}},
    ],
)
def test_provider_schema_drift_cannot_acknowledge_a_watermark(changed):
    with pytest.raises(HTTPException):
        provider_envelope(
            "dataRange",
            {
                "recordType": "dataRange",
                "recordVersion": "3.0",
                "userId": "independently-authored",
                **changed,
            },
        )


@pytest.mark.parametrize("count", [23, 24, 287, 288])
def test_both_model_thresholds_are_history_only(count):
    origin = datetime(2026, 1, 2, 12, 10, 55, tzinfo=timezone.utc)
    rows = []
    for i in range(count):
        point = egv()
        point["systemTime"] = (origin - timedelta(minutes=5 * i)).isoformat()
        rows.append(normalize("egv", point))
    ready = eligibility(rows, origin)
    assert ready["chronos"]["history_ready"] == (count >= 24)
    assert ready["lightgbm"]["history_ready"] == (count >= 288)
    assert all(not value["executable"] for value in ready.values())


@pytest.mark.parametrize(
    "value,quality,display",
    [
        (39, "censored_low", "<40"),
        (40, "exact", "40"),
        (400, "exact", "400"),
        (401, "censored_high", ">400"),
        (None, "missing", "Unavailable"),
    ],
)
def test_censoring_is_not_an_exact_measurement(value, quality, display):
    row = egv()
    row["value"] = value
    point = normalize("egv", row)
    assert point["normalized"]["quality"] == quality
    assert point["normalized"]["display_value"] == display


@pytest.mark.parametrize("unit", ["unknown", "mmol/L", None, ""])
def test_unsupported_incoming_units_fail_closed(unit):
    row = egv()
    row["unit"] = unit
    with pytest.raises(HTTPException):
        normalize("egv", row)


@pytest.mark.parametrize("value", [-1, 0, True, 1.5, float("nan"), float("inf"), 402])
def test_invalid_egv_payload(value):
    row = egv()
    row["value"] = value
    with pytest.raises(HTTPException):
        normalize("egv", row)


def test_event_doses_never_become_basal_rates_or_regular_insulin():
    value = normalize(
        "event",
        dict(
            recordId=str(uuid4()),
            systemTime="2026-01-02T12:10:55Z",
            displayTime="2026-01-02T07:10:55",
            eventType="insulin",
            eventSubType="longActing",
            value="10",
            unit="units",
            eventStatus="created",
        ),
    )
    assert value["normalized"]["subtype"] == "longActing"
    assert "insulin_kind" not in value["normalized"]
    assert "basal_rate" not in value["normalized"]


def test_exact_seconds_anchored_history_and_gap_oracles():
    origin = datetime(2026, 1, 2, 12, 10, 55, tzinfo=timezone.utc)
    rows = []
    for i in range(24):
        point = egv()
        point["systemTime"] = (origin - timedelta(minutes=5 * (23 - i))).isoformat()
        rows.append(normalize("egv", point))
    ready = eligibility(rows, origin)
    assert ready["chronos"]["usable_samples"] == 24
    assert ready["chronos"]["history_ready"] is True
    assert ready["chronos"]["executable"] is False
    assert "ADAPTER_NOT_ENABLED" in ready["chronos"]["reasons"]
    assert eligibility(rows[:-1], origin)["chronos"]["history_ready"] is False
    assert (
        eligibility(rows + [dict(rows[-1], provider_id=str(uuid4()))], origin)["chronos"][
            "history_ready"
        ]
        is False
    )


def test_aead_owner_connection_environment_binding(monkeypatch):
    import base64

    monkeypatch.setenv(
        "GLYCOLENS_DEXCOM_KEYS", '{"test":"' + base64.urlsafe_b64encode(b"x" * 32).decode() + '"}'
    )
    monkeypatch.setenv("GLYCOLENS_DEXCOM_KEY_ID", "test")
    owner, conn = str(uuid4()), str(uuid4())
    blob = encrypt(
        owner, conn, {"access_token": "authored-token", "refresh_token": "authored-refresh"}
    )
    assert "authored-token" not in str(blob)
    assert decrypt(owner, conn, blob)["access_token"] == "authored-token"
    with pytest.raises(HTTPException):
        decrypt(str(uuid4()), conn, blob)
    with pytest.raises(HTTPException):
        decrypt(owner, str(uuid4()), blob)
    mutated = dict(blob, ciphertext=blob["ciphertext"][:-4] + "AAAA")
    with pytest.raises(HTTPException):
        decrypt(owner, conn, mutated)


def test_key_rotation_preserves_old_reads_and_recovers_a_missing_old_key(monkeypatch):
    import base64
    import json

    keys = {
        name: base64.urlsafe_b64encode(byte * 32).decode()
        for name, byte in (("old", b"o"), ("new", b"n"))
    }
    monkeypatch.setenv("GLYCOLENS_DEXCOM_KEYS", json.dumps(keys))
    monkeypatch.setenv("GLYCOLENS_DEXCOM_KEY_ID", "old")
    owner, conn = str(uuid4()), str(uuid4())
    old = encrypt(owner, conn, {"access_token": "independently-authored-old"})
    monkeypatch.setenv("GLYCOLENS_DEXCOM_KEY_ID", "new")
    replacement = encrypt(owner, conn, decrypt(owner, conn, old))
    assert (
        replacement["key_id"] == "new"
        and decrypt(owner, conn, replacement)["access_token"] == "independently-authored-old"
    )
    monkeypatch.setenv("GLYCOLENS_DEXCOM_KEYS", json.dumps({"new": keys["new"]}))
    with pytest.raises(HTTPException) as failure:
        decrypt(owner, conn, old)
    assert failure.value.status_code == 503
    assert decrypt(owner, conn, replacement)["access_token"] == "independently-authored-old"
    monkeypatch.setenv("GLYCOLENS_DEXCOM_KEYS", json.dumps(keys))
    assert decrypt(owner, conn, old)["access_token"] == "independently-authored-old"
