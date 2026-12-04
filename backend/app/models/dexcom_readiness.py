"""Assessment contracts cannot represent executable Dexcom C1-C3 contexts."""

from datetime import datetime
from typing import Literal

from pydantic import Field

from .sandbox_forecast import Strict


class HistoryReadiness(Strict):
    usable_samples: int = Field(ge=0, le=288)
    required_samples: Literal[24, 288]
    ready: bool
    reasons: list[str]


class ContextBlockers(Strict):
    level: Literal["C1", "C2", "C3"]
    executable: Literal[False] = False
    reasons: list[str]


class EventCounts(Strict):
    insulin_2h: int = Field(ge=0)
    insulin_6h: int = Field(ge=0)
    carbs_2h: int = Field(ge=0)
    carbs_6h: int = Field(ge=0)
    fast_acting_6h: int = Field(ge=0)
    long_acting_6h: int = Field(ge=0)


class ExcludedCounts(Strict):
    foreign_scope: int = Field(ge=0)
    invalid_record: int = Field(ge=0)
    not_available_at_capture: int = Field(ge=0)
    identity_conflict: int = Field(ge=0)
    after_source_origin: int = Field(ge=0)


class ContextReadiness(Strict):
    schema_version: Literal["dexcom_context_readiness_2"]
    assessment_only: Literal[True]
    executable: Literal[False]
    retrospective: Literal[True]
    timing_policy: Literal["dexcom_source_origin_capture_cutoff_v1"]
    connection_state: Literal["none", "active", "refreshing", "reauth_required"]
    origin: datetime | None
    captured_at: datetime
    source_age_seconds: float | None = Field(ge=0)
    histories: dict[Literal["chronos", "native_lightgbm"], HistoryReadiness]
    events: EventCounts
    excluded: ExcludedCounts
    coverage_labels: list[str]
    insulin_coverage_verified: Literal[False]
    basal_delivery_stream_verified: Literal[False]
    source_meal_link_verified: Literal[False]
    native_lightgbm_transfer_reviewed: Literal[False]
    frozen_lightgbm_C3_supported: Literal[False]
    contexts: list[ContextBlockers] = Field(min_length=3, max_length=3)
