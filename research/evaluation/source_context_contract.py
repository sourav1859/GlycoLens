"""Draft source-evidence assessment for future contexts; never an execution adapter.

Authored-fixture preparation only. This module is intentionally not imported by
the application registry, capability API or provider connector.
"""

from datetime import datetime, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class StrictEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False, strict=True)


class Observation(StrictEvidence):
    source_account: str = Field(min_length=1, max_length=128)
    participant_key: str = Field(min_length=1, max_length=128)
    at: datetime
    known_at: datetime
    channel: Literal["glucose", "bolus", "basal_rate", "carbs", "protein", "fat", "fiber"]
    unit: Literal["mg/dL", "U", "U/h", "g"]
    value: float = Field(ge=0)
    provenance_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")

    @field_validator("at", "known_at")
    @classmethod
    def aware(cls, value):
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timezone-aware source and availability times required")
        return value

    @model_validator(mode="after")
    def units(self):
        expected = {"glucose": "mg/dL", "bolus": "U", "basal_rate": "U/h"}
        if self.unit != expected.get(self.channel, "g"):
            raise ValueError("source channel unit differs; no implicit dose/rate conversion")
        if self.channel == "glucose" and not 40 <= self.value <= 400:
            raise ValueError("glucose outside declared contract")
        return self


class InsulinCoverage(StrictEvidence):
    start: datetime
    end: datetime
    known_at: datetime
    source_account: str = Field(min_length=1, max_length=128)
    participant_key: str = Field(min_length=1, max_length=128)
    independently_verified: bool = False
    channels: list[Literal["bolus", "basal_rate"]] = Field(max_length=2)
    evidence_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")

    @field_validator("start", "end", "known_at")
    @classmethod
    def aware(cls, value):
        return Observation.aware(value)

    @model_validator(mode="after")
    def valid_window(self):
        if self.end < self.start or len(set(self.channels)) != len(self.channels):
            raise ValueError("invalid coverage interval/channels")
        return self


class SourceContextEvidence(StrictEvidence):
    schema_version: Literal["draft-source-context-1"] = "draft-source-context-1"
    source: Literal["dexcom_sandbox"]
    source_account: str = Field(min_length=1, max_length=128)
    participant_key: str = Field(min_length=1, max_length=128)
    origin: datetime
    history_samples: Literal[24, 288]
    insulin_lookback_minutes: int = Field(ge=120, le=1440)
    observations: list[Observation] = Field(max_length=5000)
    insulin_coverage: InsulinCoverage | None = None

    @field_validator("origin")
    @classmethod
    def aware(cls, value):
        return Observation.aware(value)


def assess_source_context(evidence: SourceContextEvidence):
    """Evaluate declared evidence only; hashes/booleans are not scientific admission."""
    origin = evidence.origin
    issues = []
    usable = []
    for row in evidence.observations:
        if (
            row.source_account != evidence.source_account
            or row.participant_key != evidence.participant_key
        ):
            issues.append("SOURCE_PARTICIPANT_MISMATCH")
        elif row.known_at > origin or row.at > origin:
            issues.append("NOT_AVAILABLE_AT_ORIGIN")
        else:
            usable.append(row)
    glucose = [r for r in usable if r.channel == "glucose"]
    grid = {origin - timedelta(minutes=5 * i) for i in range(evidence.history_samples)}
    if len(glucose) != len(grid) or {r.at for r in glucose} != grid:
        issues.append("EXACT_GLUCOSE_HISTORY_REQUIRED")
    c0 = sorted(set(issues))
    insulin = list(c0)
    coverage = evidence.insulin_coverage
    start = origin - timedelta(minutes=evidence.insulin_lookback_minutes)
    if (
        coverage is None
        or not coverage.independently_verified
        or coverage.source_account != evidence.source_account
        or coverage.participant_key != evidence.participant_key
        or coverage.start > start
        or coverage.end < origin
        or coverage.known_at > origin
        or set(coverage.channels) != {"bolus", "basal_rate"}
    ):
        insulin.append("VERIFIED_BOLUS_AND_BASAL_COVERAGE_REQUIRED")
    if any(r.channel in {"bolus", "basal_rate"} and r.at < start for r in usable):
        insulin.append("INSULIN_OUTSIDE_DECLARED_LOOKBACK")
    meal = list(insulin)
    nutrients = [r for r in usable if r.channel in {"carbs", "protein", "fat", "fiber"}]
    if any(r.at != origin for r in nutrients):
        meal.append("MEAL_ORIGIN_MISMATCH")
    at_origin = [r.channel for r in nutrients if r.at == origin]
    if at_origin.count("carbs") != 1:
        meal.append("ONE_SOURCE_MATCHED_CARBOHYDRATE_VALUE_REQUIRED")
    full = list(meal)
    if any(at_origin.count(n) != 1 for n in ("protein", "fat", "fiber")):
        full.append("SOURCE_MATCHED_FULL_NUTRITION_REQUIRED")
    return dict(
        schema_version="draft-source-context-assessment-1",
        assessment_only=True,
        application_wired=False,
        admitted=False,
        contexts={
            level: dict(
                evidence_requirements_satisfied=not reasons,
                executable=False,
                reasons=sorted(set(reasons + ["SOURCE_ADAPTER_AND_TRANSFER_NOT_ADMITTED"])),
            )
            for level, reasons in zip(("C0", "C1", "C2", "C3"), (c0, insulin, meal, full))
        },
        limitations=[
            "Source evidence assertions require external review; a hash is not proof of completeness.",
            "Missing observations are unknown. No dose, rate, meal or nutrient values are filled.",
            "No source conversion, fitted model, matched outcome or coverage validation is supplied.",
        ],
    )
