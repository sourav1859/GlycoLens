"""Compact saved-activity read contract; result schemas are not changed."""

from datetime import datetime
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)


class Item(Strict):
    name: str
    amount: float | None
    unit: str


class Meal(Strict):
    name: str
    revision: int | None
    items: list[Item] = Field(max_length=3)
    more_items: int = Field(ge=0)


class Model(Strict):
    option: str
    context: str
    model_id: str | None = None
    model_version: str | None = None
    experiment: str | None = None
    interval_kind: str | None = None
    history_samples: int | None = None


class Activity(Strict):
    kind: Literal["comparison", "dexcom", "forecast", "selection"]
    id: UUID
    created_at: datetime
    state: str
    source: Literal["virtual", "replay", "dexcom"]
    source_label: str
    food_workspace: Literal["personal", "simulation", "legacy_unclassified"] | None
    grouping: str
    task: str
    meals: list[Meal] = Field(max_length=3)
    meal_count: int = Field(ge=0)
    group_count: int = Field(ge=0)
    models: list[Model] = Field(max_length=8)
    completed: int = Field(ge=0)
    total: int = Field(ge=0)
    blocked: int = Field(ge=0)
    origin: datetime | None
    last_origin: datetime | None
    captured_at: datetime | None
    meal_inputs_used: bool | None
    href: str


class ActivityPage(Strict):
    schema_version: Literal["forecast-activity-1"]
    activities: list[Activity] = Field(max_length=20)
    has_more: bool
    next_cursor: str | None
