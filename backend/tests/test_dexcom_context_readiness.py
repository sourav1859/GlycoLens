from backend.app.services.integrations.dexcom.context_readiness import context_readiness


def event(kind="insulin", value=2, version=1, deleted=False):
    return {
        "kind": "event",
        "provider_id": "authored",
        "recorded_at": "2026-01-01T12:00:00Z",
        "imported_at": f"2026-01-01T12:0{version}:00Z",
        "version": version,
        "deleted": deleted,
        "normalized": {
            "event_type": kind,
            "subtype": "fastActing",
            "unit": "units",
            "value": value,
            "coverage": "user_entered_incomplete",
        },
    }


def test_one_or_many_user_entered_doses_never_proves_complete_insulin():
    value = context_readiness([event()])
    assert value["usable_recorded_insulin_events"] == 1
    assert value["contexts"]["C1"]["executable"] is False
    assert "INSULIN_OBSERVATION_COVERAGE_UNVERIFIED" in value["contexts"]["C1"]["reasons"]
    assert "NO_IMPORTED_CARBOHYDRATE_EVENTS" in value["contexts"]["C2"]["reasons"]
    assert value["basal_delivery_stream_verified"] is False


def test_updates_deletions_and_invalid_values_cannot_grant_eligibility():
    value = context_readiness([event(), event(version=2, deleted=True)])
    assert value["usable_recorded_insulin_events"] == 0
    assert all(not c["executable"] for c in value["contexts"].values())
    assert context_readiness([event(value=float("nan"))])["usable_recorded_insulin_events"] == 0
    assert context_readiness([event(value=True)])["usable_recorded_insulin_events"] == 0
