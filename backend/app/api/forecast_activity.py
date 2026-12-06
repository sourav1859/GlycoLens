"""Read-only, owner-scoped research activity. Existing native readers stay intact."""

from typing import Literal
from fastapi import APIRouter, Depends, Query
from backend.app.db.client import UserSession, user_session
from backend.app.services.inference.activity import activity_page
from backend.app.models.forecast_activity import ActivityPage

router = APIRouter(prefix="/api/v1/forecast-activity", tags=["forecast-activity"])


@router.get("", response_model=ActivityPage)
def history(
    cursor: str | None = Query(None, max_length=2048),
    kind: Literal["comparison", "dexcom", "forecast", "selection"] | None = None,
    source: Literal["virtual", "replay", "dexcom"] | None = None,
    state: Literal[
        "READY",
        "RUNNING",
        "SUCCEEDED",
        "PARTIAL",
        "FAILED",
        "FAILED_RETRYABLE",
        "FAILED_FINAL",
        "INVALIDATED",
    ]
    | None = None,
    model: Literal["chronos", "lightgbm"] | None = None,
    session: UserSession = Depends(user_session),
):
    return activity_page(session, cursor=cursor, kind=kind, source=source, state=state, model=model)
