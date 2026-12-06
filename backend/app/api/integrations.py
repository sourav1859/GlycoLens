"""Versioned Dexcom sandbox API. OAuth callbacks never constitute app login."""

from datetime import datetime, timedelta
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Request, Response, HTTPException, Query
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, ConfigDict, Field

from backend.app.db.client import UserSession, user_session, database_call
from backend.app.services.integrations.dexcom import service as s
from backend.app.services.integrations.dexcom.security import (
    PREFIX,
    COOKIE,
    configuration,
    require_owner,
    fail,
)
from backend.app.services.integrations.dexcom.normalization import timestamp
from backend.app.services.integrations.dexcom import forecasting as trends
from backend.app.services.integrations.dexcom.source_assessment import readiness
from backend.app.models.dexcom_readiness import ContextReadiness
from backend.app.models.sandbox_forecast import (
    TrendSelection,
    CreateTrend,
    TrendCapabilities,
    TrendPreview,
    CreatedTrend,
    TrendHistoryPage,
    TrendStatus,
)

router = APIRouter(prefix=PREFIX, tags=["dexcom-sandbox"])


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class MealRef(Strict):
    meal_id: UUID
    expected_revision: int = Field(ge=1)


class Review(Strict):
    meals: list[MealRef] = Field(min_length=1, max_length=50)
    mode: Literal["combined_meal", "independent"] = "combined_meal"
    confirmed_combined: bool = False
    confirmed_hypothetical: bool = False


class SaveReview(Review):
    expected_digest: str = Field(pattern=r"^[0-9a-f]{64}$")


class Sync(Strict):
    idempotency_key: UUID
    hours: Literal[24, 48] = 24


class ConnectionAction(Strict):
    connection_id: UUID


class Source(BaseModel):
    id: UUID
    state: str
    generation: UUID
    revision: int
    created_at: datetime
    last_sync_at: datetime | None = None
    provider: Literal["dexcom"] = "dexcom"
    environment: Literal["sandbox"] = "sandbox"
    data_kind: Literal["synthetic"] = "synthetic"


class ModelEligibility(BaseModel):
    history_ready: bool
    usable_samples: int
    required_samples: int
    executable: Literal[False] = False
    reasons: list[str]


class Status(BaseModel):
    enabled: bool
    connected: bool
    personal_source_available: Literal[False] = False
    data_kind: Literal["synthetic"] = "synthetic"
    provider: Literal["dexcom"] = "dexcom"
    environment: Literal["sandbox"] = "sandbox"
    source: Source | None = None
    origin: datetime | None = None
    lag_seconds: int | None = None
    record_count: int = 0
    eligibility: dict[str, ModelEligibility] = Field(default_factory=dict)


class Authorization(BaseModel):
    authorization_url: str


class Connected(BaseModel):
    connection_id: UUID


class SyncReceipt(BaseModel):
    id: UUID
    connection_id: UUID
    generation: UUID
    state: Literal["running", "succeeded", "failed"]
    started_at: datetime
    lease_until: datetime
    finished_at: datetime | None = None
    error_code: str | None = None
    record_count: int = Field(ge=0)


class GlucosePoint(BaseModel):
    record_id: UUID
    recorded_at: datetime
    glucose_mg_dl: int | None
    quality: Literal["exact", "missing", "censored_low", "censored_high"]
    display_value: str
    unit: Literal["mg/dL"]
    status: Literal["low", "high"] | None = None
    trend: str | None = None
    display_time: str | None = None


class Timeline(BaseModel):
    source: Source | None = None
    points: list[GlucosePoint]
    next_cursor: str | None = None


class ResearchGroup(BaseModel):
    ordinal: int
    origin: datetime
    meals: list[dict]
    totals: dict[str, float | None]


class FrozenReview(BaseModel):
    schema_version: Literal["dexcom-sandbox-review-1"]
    data_kind: Literal["synthetic"]
    provider: Literal["dexcom"]
    environment: Literal["sandbox"]
    interpretation: Literal["combined_meal", "independent"]
    retrospective: Literal[True]
    source: Source
    origin: datetime
    capture_time_policy: str
    mapping_version: str
    history: list[dict]
    meals: list[dict]
    groups: list[ResearchGroup]
    eligibility: dict[str, ModelEligibility]
    executable: Literal[False]


class ReviewResponse(BaseModel):
    digest: str
    review: FrozenReview


class SavedSnapshot(BaseModel):
    snapshot_id: UUID
    reused: bool = False


def origin_check(request, config):
    if request.headers.get("origin") != config["web_origin"]:
        fail("USE_CONFIGURED_SANDBOX_APP_ORIGIN", 403)


@router.get("/status", response_model=Status)
def status(session: UserSession = Depends(user_session)):
    return s.status(session)


@router.post("/connect", response_model=Authorization)
def connect(request: Request, session: UserSession = Depends(user_session)):
    config = require_owner(session)
    origin_check(request, config)
    url, cookie = s.begin(session)
    response = JSONResponse(dict(authorization_url=url))
    response.set_cookie(
        COOKIE,
        cookie,
        httponly=True,
        secure=config["secure"],
        samesite="lax",
        max_age=600,
        path=PREFIX,
    )
    return response


@router.get("/callback")
def callback(request: Request):
    config = configuration()
    try:
        if request.query_params.get("error"):
            fail("AUTHORIZATION_DENIED")
        s.callback(
            request.query_params.get("state"),
            request.cookies.get(COOKIE),
            request.query_params.get("code"),
        )
        result = "pending"
    except HTTPException:
        result = "failed"
    response = RedirectResponse(
        config["web_origin"] + "/settings/connections?dexcom=" + result, status_code=303
    )
    response.headers["Referrer-Policy"] = "no-referrer"
    if result == "pending":
        response.set_cookie(
            COOKIE,
            request.cookies[COOKIE],
            httponly=True,
            secure=config["secure"],
            samesite="lax",
            max_age=120,
            path=PREFIX,
        )
    if result == "failed":
        response.delete_cookie(
            COOKIE, path=PREFIX, secure=config["secure"], httponly=True, samesite="lax"
        )
    return response


@router.post("/complete", response_model=Connected)
def complete(request: Request, response: Response, session: UserSession = Depends(user_session)):
    config = require_owner(session)
    origin_check(request, config)
    result = s.complete(session, request.cookies.get(COOKIE))
    response.delete_cookie(
        COOKIE, path=PREFIX, secure=config["secure"], httponly=True, samesite="lax"
    )
    return result


@router.post("/sync", response_model=SyncReceipt)
def sync(body: Sync, session: UserSession = Depends(user_session)):
    return s.sync(session, body.idempotency_key, body.hours)


@router.post("/disconnect")
def disconnect(body: ConnectionAction, session: UserSession = Depends(user_session)):
    require_owner(session, enabled=False)
    return s.store("disconnect", session, connection_id=str(body.connection_id))


@router.get("/timeline", response_model=Timeline)
def timeline(
    cursor: str | None = Query(default=None, max_length=100),
    limit: int = Query(default=600, ge=1, le=600),
    session: UserSession = Depends(user_session),
):
    require_owner(session, enabled=False)
    c = s.connection(session)
    if not c:
        return dict(points=[], next_cursor=None)
    records = [r for r in s.rows(session, c["id"]) if r["kind"] == "egv"]
    if not records:
        return dict(points=[], next_cursor=None, source=c)
    end = timestamp(records[-1]["recorded_at"])
    records = [
        r
        for r in records
        if end - timedelta(hours=48) <= timestamp(r["recorded_at"]) <= min(end, s.now())
    ]
    if cursor:
        try:
            at, identity = cursor.split("|", 1)
            key = (timestamp(at), str(UUID(identity)))
        except ValueError:
            fail("INVALID_TIMELINE_CURSOR")
        records = [r for r in records if (timestamp(r["recorded_at"]), r["provider_id"]) < key]
    records.sort(key=lambda r: (timestamp(r["recorded_at"]), r["provider_id"]), reverse=True)
    page = records[:limit]
    return dict(
        source=c,
        points=[
            dict(record_id=r["provider_id"], recorded_at=r["recorded_at"], **r["normalized"])
            for r in page
        ],
        next_cursor=page[-1]["recorded_at"] + "|" + page[-1]["provider_id"]
        if len(records) > limit
        else None,
    )


@router.post("/review", response_model=ReviewResponse)
def review(body: Review, session: UserSession = Depends(user_session)):
    return s.review(session, body)


@router.post("/snapshots", response_model=SavedSnapshot)
def snapshot(body: SaveReview, session: UserSession = Depends(user_session)):
    if not body.confirmed_hypothetical:
        fail("HYPOTHETICAL_REVIEW_REQUIRED")
    current = s.review(session, body)
    if current["digest"] != body.expected_digest:
        fail("STALE_REVIEW", 409)
    require_owner(session)
    return s.store("snapshot", session, connection_id=current["review"]["source"]["id"], **current)


@router.get("/snapshots")
def snapshots(session: UserSession = Depends(user_session)):
    require_owner(session, enabled=False)
    return dict(
        snapshots=database_call(
            session, "glucose_context_snapshots?select=*&order=created_at.desc&limit=20"
        )
    )


@router.post("/execute")
def unavailable(session: UserSession = Depends(user_session)):
    require_owner(session)
    fail(
        "CONTEXT_INELIGIBLE: Source-specific model adapters are not enabled. Connecting CGM does not establish insulin coverage or meal-response accuracy."
    )


@router.get("/context-readiness", response_model=ContextReadiness)
def context_readiness(session: UserSession = Depends(user_session)):
    return readiness(session)


@router.get("/forecast-capabilities", response_model=TrendCapabilities)
def forecast_capabilities(session: UserSession = Depends(user_session)):
    return trends.capabilities(session)


@router.post("/forecast-previews", response_model=TrendPreview)
def forecast_preview(
    body: TrendSelection, request: Request, session: UserSession = Depends(user_session)
):
    origin_check(request, require_owner(session))
    return trends.preview(session, body)


@router.post("/forecast-requests", response_model=CreatedTrend)
def forecast_create(
    body: CreateTrend, request: Request, session: UserSession = Depends(user_session)
):
    origin_check(request, require_owner(session))
    return trends.create(session, body)


@router.get("/forecast-requests", response_model=TrendHistoryPage)
def forecast_history(
    offset: int = Query(default=0, ge=0, le=100), session: UserSession = Depends(user_session)
):
    # Owner reads survive removal from the compute pilot; RLS checks the active session.
    values = database_call(
        session,
        f"sandbox_forecast_requests?select=id,state,created_at,error_code,groups:review->groups,interpretation:review->>interpretation,origin:review->>origin,captured_at:review->>captured_at,model:review->model_identity&order=created_at.desc,id&limit=21&offset={offset}",
    )
    from backend.app.services.inference.activity import summarize
    return dict(requests=[{**{k: r.get(k) for k in ("id", "state", "created_at", "error_code")}, "summary": summarize("dexcom", r)} for r in values[:20]], has_more=len(values) > 20)


@router.get("/forecast-requests/{request_id}", response_model=TrendStatus)
def forecast_detail(request_id: UUID, session: UserSession = Depends(user_session)):
    return trends.get_request(session, request_id)


@router.post("/forecast-requests/{request_id}/execute", response_model=TrendStatus)
def forecast_execute(
    request_id: UUID, request: Request, session: UserSession = Depends(user_session)
):
    origin_check(request, require_owner(session))
    return trends.execute(session, request_id)
