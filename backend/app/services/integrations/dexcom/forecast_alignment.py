"""Versioned retrospective CGM alignment. Raw records are never modified."""

from datetime import timedelta
import math

from .normalization import timestamp
from .security import canonical, digest

POLICY = "dexcom_cgm_alignment_v1"
SAMPLES = 24
TOLERANCE_SECONDS = 30
MAX_SOURCE_AGE_SECONDS = 48 * 3600


def prepare_history(records, captured_at, *, tolerance_seconds=TOLERANCE_SECONDS):
    eligible = []
    for row in records:
        if row["kind"] != "egv" or row.get("deleted"):
            continue
        if any(
            timestamp(row[k]) > captured_at for k in ("recorded_at", "imported_at", "first_seen_at")
        ):
            continue
        eligible.append(row)
    exact = [
        r
        for r in eligible
        if r["normalized"].get("quality") == "exact"
        and r["normalized"].get("unit") == "mg/dL"
        and not isinstance(r["normalized"].get("glucose_mg_dl"), bool)
        and isinstance(r["normalized"].get("glucose_mg_dl"), (float, int))
        and math.isfinite(r["normalized"]["glucose_mg_dl"])
        and 40 <= r["normalized"]["glucose_mg_dl"] <= 400
    ]
    origin = max((timestamp(r["recorded_at"]) for r in exact), default=None)
    history, issues = [], []
    used = set()
    if origin:
        for i in range(SAMPLES - 1, -1, -1):
            slot = origin - timedelta(minutes=5 * i)
            # Quality conflicts also count as ambiguous; no censor-to-value conversion.
            candidates = [
                r
                for r in eligible
                if timestamp(r["recorded_at"]) <= origin
                and abs((timestamp(r["recorded_at"]) - slot).total_seconds()) <= tolerance_seconds
            ]
            if len(candidates) != 1:
                issues.append("AMBIGUOUS_SLOT" if candidates else "MISSING_SLOT")
                continue
            row = candidates[0]
            identity = (row["provider_id"], row["version"])
            if row not in exact or identity in used:
                issues.append("QUALITY_OR_IDENTITY_CONFLICT")
                continue
            used.add(identity)
            history.append(
                dict(
                    record_id=row["id"],
                    provider_id=row["provider_id"],
                    version=row["version"],
                    content_hash=row["content_hash"],
                    raw_time=row["recorded_at"],
                    model_time=slot.isoformat(),
                    offset_seconds=(timestamp(row["recorded_at"]) - slot).total_seconds(),
                    imported_at=row["imported_at"],
                    first_seen_at=row["first_seen_at"],
                    quality="exact",
                    glucose_mg_dl=row["normalized"]["glucose_mg_dl"],
                )
            )
    else:
        issues.append("NO_EXACT_SOURCE")
    lag = (captured_at - origin).total_seconds() if origin else None
    if lag is not None and lag > MAX_SOURCE_AGE_SECONDS:
        issues.append("SOURCE_TOO_OLD")
    policy = dict(
        id=POLICY,
        samples=SAMPLES,
        frequency_seconds=300,
        tolerance_seconds=tolerance_seconds,
        max_source_age_seconds=MAX_SOURCE_AGE_SECONDS,
    )
    identity = dict(policy=policy, origin=origin.isoformat() if origin else None, history=history)
    return dict(
        **identity,
        input_digest=digest(canonical(identity)),
        history_ready=not issues and len(history) == SAMPLES,
        usable_samples=len(history),
        required_samples=SAMPLES,
        lag_seconds=lag,
        reasons=sorted(set(issues)),
    )
