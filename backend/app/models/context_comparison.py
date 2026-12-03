"""Comparison contracts have an independent discriminator from sandbox v3."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from backend.app.services.inference.selections import Reference

Level = Literal["C0", "C1", "C2", "C3"]
Option = Literal["chronos", "lightgbm_withholding", "lightgbm_profiles"]


class ComparisonSelection(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    schema_version: Literal["context-comparison-1"] = "context-comparison-1"
    meals: list[Reference] = Field(min_length=1, max_length=50)
    input_workspace: Literal["personal", "simulation"]
    source_policy: Literal["original_simulation", "virtual_scenario"]
    execution_source_id: UUID
    origin: datetime | None = None
    mode: Literal["combined_meal", "independent"] = "combined_meal"
    confirmed_combined: bool = False
    contexts: list[Level] = Field(
        default_factory=lambda: ["C0", "C1", "C2", "C3"], min_length=1, max_length=4
    )
    models: list[Option] = Field(default_factory=lambda: ["chronos"], min_length=1, max_length=2)

    @field_validator("origin")
    @classmethod
    def aware(cls, value):
        if value is not None and value.tzinfo is None:
            raise ValueError("timezone-aware origin required")
        return value

    @model_validator(mode="after")
    def unique(self):
        if len({str(m.meal_id) for m in self.meals}) != len(self.meals):
            raise ValueError("duplicate meals")
        if len(set(self.contexts)) != len(self.contexts) or len(set(self.models)) != len(
            self.models
        ):
            raise ValueError("duplicate contexts/models")
        if "lightgbm_withholding" in self.models and "lightgbm_profiles" in self.models:
            raise ValueError("LightGBM experiments require separate batches")
        if self.mode == "independent" and len(self.meals) > 10:
            raise ValueError("at most ten independent groups")
        if self.mode == "combined_meal" and not self.confirmed_combined:
            raise ValueError("confirm combined-meal interpretation")
        return self


class CreateComparison(ComparisonSelection):
    expected_digest: str = Field(pattern=r"^[a-f0-9]{64}$")
    idempotency_key: UUID
    confirmed_research: Literal[True]


class InvalidateComparison(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirmed: Literal[True]
