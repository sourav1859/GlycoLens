"""Owner-session, read-only research activity projections. Never imports an executor.

Native records and immutable JSON remain authoritative. Seek streams are merged
before the page limit, including when filters require more than one native page.
"""

import base64
import hashlib
import heapq
import json
from datetime import datetime, timezone
from urllib.parse import quote
from uuid import UUID

from fastapi import HTTPException
from backend.app.db.client import database_call

KINDS = ("comparison", "dexcom", "forecast", "selection")
SOURCE_LABELS = {
    "virtual": "Virtual simulation",
    "replay": "Virtual replay",
    "dexcom": "Dexcom sandbox",
}
TABLES = {
    "comparison": (
        "context_comparison_requests",
        "id,created_at,state,selection:review->selection,source_mode:review->source->>mode,groups:context_comparison_groups(origin:input->>origin,meals:input->meals),variants:context_comparison_variants(state,definition)",
    ),
    "dexcom": (
        "sandbox_forecast_requests",
        "id,created_at,state,groups:review->groups,interpretation:review->>interpretation,origin:review->>origin,captured_at:review->>captured_at,model:review->model_identity",
    ),
    "forecast": (
        "forecasts",
        "id,created_at,source_session_id,forecast_origin,model_id,model_version,context_config,meal:input_snapshot->meal,model:input_snapshot->model_identity",
    ),
    "selection": ("forecast_requests", "id,created_at,selection"),
}


def timestamp(value):
    at = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if at.tzinfo is None:
        raise ValueError("timestamp must have timezone")
    return at.astimezone(timezone.utc)


def order(row):
    return timestamp(row["created_at"]), row["kind"], str(UUID(row["id"]))


def text(value, limit=200):
    return str(value)[:limit] if value is not None else ""


def meal_summary(meal):
    """Only saved labels/amounts, never current catalog facts or recomputed totals."""
    provenance = meal.get("nutrition_provenance") or {}
    items = []
    for item in provenance.get("catalog_snapshots", []):
        if item.get("customization_group") is None:
            items.append(
                dict(
                    name=text((item.get("entry") or {}).get("name")),
                    amount=item.get("amount"),
                    unit=text(item.get("unit"), 30),
                )
            )
    for item in provenance.get("customization_snapshots", []):
        items.append(
            dict(
                name=text((item.get("parent_entry") or {}).get("name")) + " (customized)",
                amount=item.get("consumed_servings"),
                unit="servings",
            )
        )
    for item in provenance.get("food_snapshots", []):
        items.append(dict(name=text(item.get("name")), amount=item.get("grams"), unit="g"))
    # User text is always rendered as text; bounded output prevents oversized cards.
    return dict(
        name=text(meal.get("name") or "Saved meal"),
        revision=meal.get("revision"),
        items=items[:3],
        more_items=max(0, len(items) - 3),
    )


def status(states):
    if not states:
        return "READY"
    if all(s == "SUCCEEDED" for s in states):
        return "SUCCEEDED"
    if "RUNNING" in states:
        return "RUNNING"
    if any(s in {"READY", "FAILED_RETRYABLE"} for s in states):
        return "READY"
    if "SUCCEEDED" in states:
        return "PARTIAL"
    return "FAILED"


def summarize(kind, row, groups=None, variants=None):
    groups = groups if groups is not None else row.get("groups") or []
    variants = variants if variants is not None else row.get("variants") or []
    selection = row.get("selection") or {}
    meals = [m for group in groups for m in group.get("meals", [])]
    if kind == "forecast":
        meals = [row["meal"]] if isinstance(row.get("meal"), dict) else []
    unique = {m.get("id") or str(i): m for i, m in enumerate(meals)}
    meals = list(unique.values())
    identities = [v.get("definition", {}) for v in variants]
    models = [
        dict(
            option=text(v.get("option"), 80),
            context=text(v.get("context"), 30),
            **{
                k: v.get("identity", {}).get(k)
                for k in (
                    "model_id",
                    "model_version",
                    "experiment",
                    "interval_kind",
                    "history_samples",
                )
            },
        )
        for v in identities
    ]
    models = list({json.dumps(m, sort_keys=True): m for m in models}.values())
    if not models:
        model = row.get("model") or (groups[0].get("model") if groups else {}) or {}
        models = [
            dict(
                option=text(
                    model.get("option")
                    or selection.get("model_key")
                    or row.get("model_id")
                    or "Model not recorded",
                    80,
                ),
                model_id=model.get("model_id") or row.get("model_id"),
                model_version=model.get("model_version") or row.get("model_version"),
                context="Glucose only"
                if kind == "dexcom"
                else text(
                    row.get("context_config")
                    or model.get("context_configuration")
                    or "Saved model configuration",
                    100,
                ),
                interval_kind=model.get("interval_kind"),
                history_samples=model.get("history_samples"),
            )
        ]
    states = (
        [v["state"] for v in variants]
        if kind == "comparison"
        else [g["state"] for g in groups if "state" in g]
    )
    state = row.get("state") or ("SUCCEEDED" if kind == "forecast" else status(states))
    origins = sorted({g["origin"] for g in groups if g.get("origin")}, key=timestamp)
    if row.get("origin") or row.get("forecast_origin"):
        origins = [row.get("origin") or row["forecast_origin"]]
    source = (
        "dexcom"
        if kind == "dexcom"
        else "replay"
        if row.get("source_mode") == "replay"
        else "virtual"
    )
    workspace = selection.get("input_workspace") or (meals[0].get("workspace") if meals else None)
    base = {
        "comparison": "/demo/context-comparisons",
        "selection": "/demo/forecast-requests",
        "dexcom": "/research/dexcom/forecast-requests",
        "forecast": "/demo/forecasts",
    }[kind]
    return dict(
        kind=kind,
        id=str(UUID(row["id"])),
        created_at=row["created_at"],
        state=state,
        source=source,
        source_label=SOURCE_LABELS[source],
        food_workspace=workspace,
        grouping=selection.get("mode") or row.get("interpretation") or "single_meal",
        task={
            "comparison": "Input comparison",
            "selection": "Selected-meal forecast",
            "dexcom": "CGM-only trend",
            "forecast": "Single forecast",
        }[kind],
        meals=[meal_summary(m) for m in meals[:3]],
        meal_count=len(meals),
        group_count=len(groups) or 1,
        models=models[:8],
        completed=sum(s == "SUCCEEDED" for s in states) if states else int(state == "SUCCEEDED"),
        total=len(states) if states else 1,
        blocked=sum(s == "BLOCKED" for s in states),
        origin=origins[0] if origins else None,
        last_origin=origins[-1] if origins else None,
        captured_at=row.get("captured_at"),
        meal_inputs_used=False if kind == "dexcom" else None,
        href=f"{base}/{row['id']}",
    )


def fingerprint(session, filters):
    return hashlib.sha256(
        json.dumps([session.user_id, filters], sort_keys=True).encode()
    ).hexdigest()


def decode_cursor(cursor, session, filters):
    if not cursor:
        return None
    try:
        value = json.loads(base64.urlsafe_b64decode(cursor + "=" * (-len(cursor) % 4)))
        if (
            set(value) != {"v", "scope", "at", "kind", "id"}
            or value["v"] != 1
            or value["scope"] != fingerprint(session, filters)
            or value["kind"] not in KINDS
        ):
            raise ValueError()
        timestamp(value["at"])
        UUID(value["id"])
        return value
    except (ValueError, TypeError, KeyError, UnicodeError):
        raise HTTPException(422, "History cursor is invalid; restart history") from None


def encode_cursor(row, session, filters):
    value = dict(
        v=1,
        scope=fingerprint(session, filters),
        at=row["created_at"],
        kind=row["kind"],
        id=row["id"],
    )
    return (
        base64.urlsafe_b64encode(json.dumps(value, separators=(",", ":")).encode())
        .decode()
        .rstrip("=")
    )


def seek_clause(kind, boundary):
    if not boundary:
        return ""
    at = quote(boundary["at"], safe="")
    if kind < boundary["kind"]:
        return f"&created_at=lte.{at}"
    if kind > boundary["kind"]:
        return f"&created_at=lt.{at}"
    return f"&or=(created_at.lt.{at},and(created_at.eq.{at},id.lt.{boundary['id']}))"


def activity_page(session, *, cursor=None, kind=None, source=None, state=None, model=None):
    filters = dict(kind=kind, source=source, state=state, model=model)
    boundary = decode_cursor(cursor, session, filters)
    calls = 0

    def read(path):
        nonlocal calls
        calls += 1
        if calls > 160:
            raise HTTPException(
                503,
                "History filter requires too many reads. Choose a source or task to narrow history.",
            )
        return database_call(session, path)

    def stream(family):
        after = boundary
        table, fields = TABLES[family]
        while True:
            partition = "&request_group_id=is.null" if family == "forecast" else ""
            rows = read(
                f"{table}?select={fields}{partition}{seek_clause(family, after)}&order=created_at.desc,id.desc&limit=21"
            )
            if not rows:
                return
            ids = ",".join(str(UUID(r["id"])) for r in rows)
            if family in {"selection", "forecast"}:
                source_ids = {
                    r.get("source_session_id")
                    or (r.get("selection") or {}).get("execution_source_id")
                    for r in rows
                }
                source_ids.discard(None)
                if source_ids:
                    modes = read(
                        "source_sessions?select=id,mode&id=in.("
                        + ",".join(str(UUID(s)) for s in source_ids)
                        + ")"
                    )
                    modes = {r["id"]: r["mode"] for r in modes}
                    rows = [
                        {
                            **r,
                            "source_mode": modes.get(
                                r.get("source_session_id")
                                or (r.get("selection") or {}).get("execution_source_id")
                            ),
                        }
                        for r in rows
                    ]
            group_rows = (
                read(
                    f"forecast_request_groups?request_id=in.({ids})&select=request_id,origin,state,meals:input->meals,model:input->model_identity&order=ordinal"
                )
                if family == "selection"
                else []
            )
            for row in rows:
                groups = (
                    [g for g in group_rows if g["request_id"] == row["id"]]
                    if family == "selection"
                    else None
                )
                variants = row.get("variants", []) if family == "comparison" else []
                summary = summarize(family, row, groups, variants)
                if source and summary["source"] != source:
                    continue
                if state and summary["state"] != state:
                    continue
                if model and not any(
                    model in (m.get("option", "") + " " + (m.get("model_id") or "")).lower()
                    for m in summary["models"]
                ):
                    continue
                yield summary
            if len(rows) < 21:
                return
            after = dict(at=rows[-1]["created_at"], kind=family, id=rows[-1]["id"])

    families = [kind] if kind else list(KINDS)
    if source == "dexcom":
        families = [f for f in families if f == "dexcom"]
    elif source:
        families = [f for f in families if f != "dexcom"]
    result = []
    # Reverse merge is lazy: filters precede the global page limit, including ties.
    for row in heapq.merge(*(stream(f) for f in families), key=order, reverse=True):
        result.append(row)
        if len(result) == 21:
            break
    return dict(
        schema_version="forecast-activity-1",
        activities=result[:20],
        has_more=len(result) > 20,
        next_cursor=encode_cursor(result[19], session, filters) if len(result) > 20 else None,
    )
