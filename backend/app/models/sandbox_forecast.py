"""Source-specific v3 contracts; legacy simulator responses remain unchanged."""

from datetime import datetime, timedelta
import math
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class MealReference(Strict):
    meal_id: UUID
    expected_revision: int = Field(ge=1)


class TrendSelection(Strict):
    meals: list[MealReference] = Field(min_length=1, max_length=50)
    mode: Literal["combined_meal", "independent"] = "combined_meal"
    option: Literal["chronos_dexcom_trend_v1", "lightgbm_cgm", "lightgbm_events"] = (
        "chronos_dexcom_trend_v1"
    )
    time_mode: Literal["latest_available_source"] = "latest_available_source"
    confirmed_combined: bool = False

    @model_validator(mode="after")
    def unique_groups(self):
        if len({r.meal_id for r in self.meals}) != len(self.meals):
            raise ValueError("DUPLICATE_MEALS")
        if self.mode == "independent" and len(self.meals) > 10:
            raise ValueError("GROUP_LIMIT")
        if self.mode == "combined_meal" and not self.confirmed_combined:
            raise ValueError("COMBINED_REVIEW_REQUIRED")
        return self


class CreateTrend(TrendSelection):
    context_id: UUID
    expected_digest: str = Field(pattern=r"^[a-f0-9]{64}$")
    idempotency_key: UUID
    confirmed_hypothetical: Literal[True]


class TrendPoint(Strict):
    minute: int = Field(ge=5, le=120, multiple_of=5)
    q10_mg_dl: float
    q50_mg_dl: float
    q90_mg_dl: float

    @model_validator(mode="after")
    def ordered(self):
        if not self.q10_mg_dl <= self.q50_mg_dl <= self.q90_mg_dl:
            raise ValueError("INVALID_QUANTILE_ORDER")
        return self


class SandboxResult(Strict):
    schema_version: Literal["3.0"] = "3.0"
    provider: Literal["dexcom"] = "dexcom"
    environment: Literal["sandbox"] = "sandbox"
    data_kind: Literal["synthetic"] = "synthetic"
    purpose: Literal["glucose_trend"] = "glucose_trend"
    context_configuration: Literal["cgm_only"] = "cgm_only"
    meal_inputs_used: Literal[False] = False
    retrospective: Literal[True] = True
    unit: Literal["mg/dL"] = "mg/dL"
    origin: datetime
    captured_at: datetime
    source_age_seconds: float = Field(ge=0)
    source: dict
    model_identity: dict
    preprocessing: dict
    input_digest: str = Field(pattern=r"^[a-f0-9]{64}$")
    history: list[dict] = Field(min_length=24, max_length=24)
    forecast: list[TrendPoint] = Field(min_length=24, max_length=24)
    latency_ms: float = Field(ge=0)
    limitations: list[str]

    @model_validator(mode="after")
    def grid(self):
        if [p.minute for p in self.forecast] != list(range(5, 121, 5)):
            raise ValueError("INVALID_FORECAST_GRID")
        if (
            self.origin.tzinfo is None
            or self.captured_at.tzinfo is None
            or self.origin > self.captured_at
        ):
            raise ValueError("INVALID_SOURCE_TIME")
        expected = dict(
            option="chronos_dexcom_trend_v1",
            model_id="amazon/chronos-2",
            context_configuration="cgm_only",
            feature_version="dexcom_cgm_only_v1",
            history_samples=24,
            frequency_minutes=5,
            prediction_length=24,
        )
        if (
            any(self.model_identity.get(k) != v for k, v in expected.items())
            or self.model_identity.get("meal_inputs_used") is not False
        ):
            raise ValueError("INVALID_CGM_MODEL_IDENTITY")
        for i, point in enumerate(self.history):
            model_time = datetime.fromisoformat(
                str(point.get("model_time", "")).replace("Z", "+00:00")
            )
            raw_time = datetime.fromisoformat(str(point.get("raw_time", "")).replace("Z", "+00:00"))
            if model_time.tzinfo is None or raw_time.tzinfo is None:
                raise ValueError("INVALID_HISTORY_TIME")
            offset = (raw_time - model_time).total_seconds()
            value = point.get("glucose_mg_dl")
            if (
                model_time != self.origin - timedelta(minutes=5 * (23 - i))
                or raw_time > self.origin
                or abs(offset) > 30
                or point.get("offset_seconds") != offset
                or point.get("quality") != "exact"
                or isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
                or not 40 <= value <= 400
            ):
                raise ValueError("INVALID_FROZEN_HISTORY")
        return self


class CapabilityOption(Strict):
    key: str
    label: str
    available: bool
    loader_available: bool
    reasons: list[str]


class TrendCapabilities(Strict):
    schema_version: Literal["1.0"]
    purpose: Literal["glucose_trend"]
    meal_inputs_used: Literal[False]
    origin: datetime | None
    captured_at: datetime
    lag_seconds: float | None
    policy: dict
    usable_samples: int = Field(ge=0, le=24)
    required_samples: Literal[24]
    history_ready: bool
    options: list[CapabilityOption]
    limitations: list[str]


class TrendPreview(Strict):
    context_id: UUID
    digest: str = Field(pattern=r"^[a-f0-9]{64}$")
    review: dict


class CreatedTrend(Strict):
    request_id: UUID
    reused: bool = False


class TrendHistoryItem(Strict):
    summary: dict | None = None
    id: UUID
    state: Literal[
        "READY", "RUNNING", "SUCCEEDED", "FAILED_RETRYABLE", "FAILED_FINAL", "INVALIDATED"
    ]
    created_at: datetime
    error_code: str | None = None


class TrendStatus(TrendHistoryItem):
    model_config = ConfigDict(extra="ignore", allow_inf_nan=False)
    lease_until: datetime | None = None
    attempt_count: int = Field(ge=0, le=5)
    review: dict
    groups: list[dict]
    result: SandboxResult | None


class TrendHistoryPage(Strict):
    requests: list[TrendHistoryItem]
    has_more: bool
