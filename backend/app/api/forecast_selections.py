"""Versioned saved meal selection and durable, resumable research requests."""

from uuid import UUID
from fastapi import APIRouter, Depends, Query
from pydantic import Field
from backend.app.db.client import UserSession, user_session, database_call
from backend.app.db.trusted import trusted_call
from backend.app.services.inference import selections as s
from backend.app.services.inference.activity import summarize

router = APIRouter(prefix="/api/v1", tags=["meal-forecast-selections"])


@router.get("/forecast-selections/capabilities")
def capabilities(session: UserSession = Depends(user_session)):
    return {
        "enabled": s.enabled(),
        "max_meals": 50,
        "max_groups": 10,
        "personal_source_available": False,
        "supports_future_meals": False,
    }


@router.post("/forecast-selections/resolve")
def resolve(body: s.Resolve, session: UserSession = Depends(user_session)):
    s.require_enabled()
    return s.resolve(session, body)


@router.post("/forecast-selections/preview")
def preview(body: s.Selection, session: UserSession = Depends(user_session)):
    s.require_enabled()
    return s.public_preview(s.prepare(session, body))


class Create(s.Selection):
    expected_digest: str = Field(pattern=r"^[a-f0-9]{64}$")
    idempotency_key: UUID


@router.post("/forecast-requests")
def create(body: Create, session: UserSession = Depends(user_session)):
    s.require_enabled()
    selection = s.Selection.model_validate(
        body.model_dump(exclude={"expected_digest", "idempotency_key"})
    )
    value = s.prepare(session, selection)
    if value["digest"] != body.expected_digest:
        s.fail("STALE_REVISION: review the current selection", 409)
    return trusted_call(
        session,
        "rpc/app_prepare_forecast_request",
        payload={"p_key": str(body.idempotency_key), "p_value": value},
    )


@router.get("/forecast-requests")
def history(
    limit: int = Query(20, ge=1, le=50),
    offset: int = Query(0, ge=0, le=10000),
    session: UserSession = Depends(user_session),
):
    rows = database_call(
        session,
        f"forecast_requests?select=id,created_at,selection&order=created_at.desc,id.desc&limit={limit + 1}&offset={offset}",
    )
    visible = rows[:limit]
    if visible:
        ids = ",".join(r["id"] for r in visible)
        groups = database_call(session, f"forecast_request_groups?request_id=in.({ids})&select=request_id,origin,state,meals:input->meals,model:input->model_identity&order=ordinal")
        visible = [{**r, "summary": summarize("selection", r, groups=[g for g in groups if g["request_id"] == r["id"]])} for r in visible]
    return {"requests": visible, "has_more": len(rows) > limit}


@router.get("/forecast-requests/{request_id}")
def request(request_id: UUID, session: UserSession = Depends(user_session)):
    return s.get_request(session, request_id)


@router.post("/forecast-requests/{request_id}/groups/{group_id}/execute")
def execute(request_id: UUID, group_id: UUID, session: UserSession = Depends(user_session)):
    return s.execute(session, request_id, group_id)
