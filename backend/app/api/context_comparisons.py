"""Separate research comparison API; reads never start inference."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request

from backend.app.db.client import UserSession, database_call, user_session
from backend.app.models.context_comparison import (
    ComparisonSelection,
    CreateComparison,
    InvalidateComparison,
)
from backend.app.services.inference.context_comparisons import service
from backend.app.services.inference.activity import summarize

router = APIRouter(prefix="/api/v1/research/context-comparisons", tags=["research-comparisons"])


def origin_check(request):
    from backend.app.core.config import cors_origins

    if request.headers.get("origin") not in cors_origins():
        service.fail("USE_CONFIGURED_APP_ORIGIN", 403)


@router.get("/capabilities")
def capabilities(session: UserSession = Depends(user_session)):
    return service.capabilities(session)


@router.post("/previews")
def preview(
    body: ComparisonSelection, request: Request, session: UserSession = Depends(user_session)
):
    origin_check(request)
    return service.public_preview(service.prepare(session, body))


@router.post("")
def create(body: CreateComparison, request: Request, session: UserSession = Depends(user_session)):
    origin_check(request)
    return service.create(session, body)


@router.get("")
def history(
    offset: int = Query(0, ge=0, le=10000),
    compact: bool = False,
    session: UserSession = Depends(user_session),
):
    rows = database_call(
        session,
        f"context_comparison_requests?select=id,created_at,state,review,groups:context_comparison_groups(origin:input->>origin,meals:input->meals),variants:context_comparison_variants(state,definition)&order=created_at.desc,id&limit=21&offset={offset}",
    )
    visible = rows[:20]
    if visible:
        visible = [
            {
                **{k: v for k, v in r.items() if k not in {"groups", "variants"}},
                "summary": summarize(
                    "comparison",
                    {
                        **r,
                        "selection": r.get("review", {}).get("selection"),
                        "source_mode": r.get("review", {}).get("source", {}).get("mode"),
                    },
                ),
            }
            for r in visible
        ]
    if compact:
        visible = [{k: v for k, v in r.items() if k != "review"} for r in visible]
    return dict(requests=visible, has_more=len(rows) > 20)


@router.get("/{request_id}")
def detail(request_id: UUID, session: UserSession = Depends(user_session)):
    return service.get_request(session, request_id)


@router.post("/{request_id}/execute-next")
def execute(request_id: UUID, request: Request, session: UserSession = Depends(user_session)):
    origin_check(request)
    return service.execute_next(session, request_id)


@router.post("/{request_id}/invalidate")
def invalidate(
    request_id: UUID,
    body: InvalidateComparison,
    request: Request,
    session: UserSession = Depends(user_session),
):
    origin_check(request)
    return service.store(session, "invalidate", request_id=str(request_id))
