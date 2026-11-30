"""Authenticated preview of the active reviewed catalog. No legacy gram-only saves."""

from decimal import Decimal
import os
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field

from backend.app.db.client import UserSession, user_session
from backend.app.db.trusted import trusted_call
from backend.app.services.catalog.contracts import CatalogError, canonical_gtin, portion
from backend.app.services.catalog.reader import catalog_read
from backend.app.services.catalog.discovery import (
    cursor_decode,
    cursor_encode,
    reason_names,
    safe_url,
    safe_image_url,
)

router = APIRouter(prefix="/api/v1/catalog", tags=["catalog"])
Kind = Literal["recipe", "ingredient", "product"]


def ui_refresh_enabled():
    return os.environ.get("GLYCOLENS_UI_REFRESH_ENABLED", "false").lower() in {"true", "1"}


def discovery_enabled():
    return os.environ.get("GLYCOLENS_FULL_CATALOG_ENABLED", "false").lower() in {"true", "1"}


def require_discovery():
    if not discovery_enabled():
        raise HTTPException(404, "Full catalog is unavailable")


def decode_page(token, context):
    if not token:
        return None
    try:
        return cursor_decode(token, context)
    except CatalogError:
        raise HTTPException(422, "Invalid or mismatched catalog cursor") from None


def discovery_detail_value(value):
    if not value:
        raise HTTPException(404, "Catalog item was not found")
    value["reason_codes"] = reason_names(value.pop("flags", 0))
    value["source_url"] = safe_url(value.get("source_url"))
    value["image_url"] = safe_image_url(value.get("image_url"))
    return value


@router.get("/status")
def discovery_status(session: UserSession = Depends(user_session)):
    if not discovery_enabled():
        return {"enabled": False}
    result = catalog_read(session, "catalog_discovery_status", {})
    return {"enabled": bool(result), "ui_refresh_enabled": ui_refresh_enabled(), **(result or {})}


@router.get("/browse")
def browse(
    kind: Kind,
    q: str = Query(default="", max_length=100),
    cuisine: UUID | None = None,
    category: UUID | None = None,
    after: str | None = Query(default=None, max_length=8192),
    sort: Literal["relevance", "name_asc", "name_desc", "time_asc"] = "relevance",
    meal_type: list[
        Literal["breakfast", "lunch", "dinner", "snack", "dessert", "beverage"]
    ] = Query(default=[]),
    difficulty: list[Literal["easy", "medium", "hard"]] = Query(default=[]),
    max_minutes: int | None = None,
    nutrition: list[
        Literal["high_protein", "low_carb", "low_calorie", "low_fat", "high_fiber"]
    ] = Query(default=[]),
    can_log: bool = False,
    session: UserSession = Depends(user_session),
):
    require_discovery()
    q = q.strip()
    if max_minutes not in {None, 15, 30}:
        raise HTTPException(422, "Use a 15 or 30 minute time limit")
    if len(q) == 1 or (cuisine and kind != "recipe") or (category and kind != "product"):
        raise HTTPException(422, "Use a supported filter and at least two search characters")
    context = {
        "mode": "browse",
        "kind": kind,
        "q": q,
        "cuisine": str(cuisine) if cuisine else None,
        "category": str(category) if category else None,
    }
    filters = {}
    for key, values in (
        ("meal_types", meal_type),
        ("difficulties", difficulty),
        ("nutrition", nutrition),
    ):
        if values:
            filters[key] = sorted(set(values))
    if max_minutes is not None:
        filters["max_minutes"] = max_minutes
    if can_log:
        filters["can_log"] = True
    if kind != "recipe" and (
        meal_type or difficulty or nutrition or max_minutes or sort == "time_asc"
    ):
        raise HTTPException(422, "Recipe filters require the Recipes tab")
    refresh = ui_refresh_enabled()
    if not refresh and (filters or sort != "relevance"):
        raise HTTPException(404, "UI refresh filters are unavailable")
    if refresh:
        context.update({"version": 2, "filters": filters, "sort": sort})
    page = decode_page(after, context)
    result = catalog_read(
        session,
        "catalog_discovery_search_v2" if refresh else "catalog_discovery_search",
        {
            "p_kind": kind,
            "p_query": q,
            "p_cuisine": context["cuisine"],
            "p_category": context["category"],
            "p_release": page["release"] if page else None,
            "p_after": page["position"] if page else None,
            **({"p_filters": filters, "p_sort": sort} if refresh else {}),
        },
    )
    for row in result["entries"]:
        row["reason_codes"] = reason_names(row.pop("flags", 0))
        if "image_url" in row:
            row["image_url"] = safe_image_url(row["image_url"])
    position = result.pop("next_after", None)
    result["next_cursor"] = (
        cursor_encode(context, result["release_id"], position) if position else None
    )
    return result


@router.get("/discovery/{release}/{kind}/{source}")
def discovery_detail(
    release: UUID, kind: Kind, source: UUID, session: UserSession = Depends(user_session)
):
    require_discovery()
    return discovery_detail_value(
        catalog_read(
            session,
            "catalog_discovery_detail",
            {"p_release": str(release), "p_kind": kind, "p_source": str(source)},
        )
    )


@router.get("/discovery/{release}/{kind}/{source}/components")
def discovery_components(
    release: UUID,
    kind: Literal["recipe", "product"],
    source: UUID,
    after: str | None = Query(default=None, max_length=8192),
    session: UserSession = Depends(user_session),
):
    require_discovery()
    context = {"mode": "components", "release": str(release), "kind": kind, "source": str(source)}
    page = decode_page(after, context)
    result = catalog_read(
        session,
        "catalog_discovery_components",
        {
            "p_release": str(release),
            "p_kind": kind,
            "p_source": str(source),
            "p_offset": page["position"] if page else 0,
        },
    )
    offset = result.pop("next_offset", None)
    result["next_cursor"] = (
        cursor_encode(context, str(release), offset) if offset is not None else None
    )
    return result


@router.get("/lookup/{barcode}")
def discovery_lookup(barcode: str, session: UserSession = Depends(user_session)):
    require_discovery()
    try:
        code = canonical_gtin(barcode)
    except CatalogError:
        raise HTTPException(422, "Enter a valid product barcode") from None
    return discovery_detail_value(
        catalog_read(session, "catalog_discovery_lookup", {"p_gtin": code})
    )


class DiscoveryFavoriteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    release_id: UUID
    kind: Kind
    source_id: UUID
    enabled: bool
    target: Literal["discovery", "canonical"] = "discovery"


@router.post("/favorites/v2")
def discovery_favorite(
    body: DiscoveryFavoriteRequest, session: UserSession = Depends(user_session)
):
    require_discovery()
    return {
        "enabled": trusted_call(
            session,
            "rpc/catalog_favorite_v2",
            payload={
                "p_release": str(body.release_id),
                "p_kind": body.kind,
                "p_source": str(body.source_id),
                "p_enabled": body.enabled,
                "p_target": body.target,
            },
        )
    }


@router.get("/favorites/v2")
def discovery_favorites(
    after: str | None = Query(default=None, max_length=8192),
    session: UserSession = Depends(user_session),
):
    require_discovery()
    context = {"mode": "favorites", "owner": session.user_id}
    page = decode_page(after, context)
    result = trusted_call(
        session, "rpc/catalog_favorites_v2", payload={"p_after": page["position"] if page else None}
    )
    position = result.pop("next_after", None)
    result["next_cursor"] = cursor_encode(context, "favorites_v2", position) if position else None
    return result


@router.get("/barcode/{barcode}")
def barcode_lookup(barcode: str, session: UserSession = Depends(user_session)):
    try:
        code = canonical_gtin(barcode)
    except CatalogError:
        raise HTTPException(422, "Enter a valid product barcode") from None
    result = catalog_read(session, "catalog_barcode", {"p_gtin": code})
    if not result:
        raise HTTPException(404, "Product is unavailable in the reviewed catalog")
    return result


@router.get("/favorites")
def favorites(after: UUID | None = None, session: UserSession = Depends(user_session)):
    return {
        "favorites": trusted_call(
            session,
            "rpc/catalog_list_favorites",
            payload={"p_after": str(after) if after else None},
        )
    }


class FavoriteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    release_id: UUID
    kind: Kind
    source_id: UUID
    enabled: bool


@router.post("/favorites")
def favorite(body: FavoriteRequest, session: UserSession = Depends(user_session)):
    return {
        "enabled": trusted_call(
            session,
            "rpc/catalog_set_favorite",
            payload={
                "p_release": str(body.release_id),
                "p_kind": body.kind,
                "p_source": str(body.source_id),
                "p_enabled": body.enabled,
            },
        )
    }


@router.get("/search")
def search(
    kind: Kind,
    q: str = Query(min_length=2, max_length=100),
    after: UUID | None = None,
    session: UserSession = Depends(user_session),
):
    return {
        "entries": catalog_read(
            session,
            "catalog_search",
            {"p_query": q, "p_kind": kind, "p_after": str(after) if after else None},
        )
    }


@router.get("/{release}/{kind}/{source}")
def detail(release: UUID, kind: Kind, source: UUID, session: UserSession = Depends(user_session)):
    entry = catalog_read(
        session,
        "catalog_get_entry",
        {"p_release": str(release), "p_kind": kind, "p_source": str(source)},
    )
    if not entry:
        raise HTTPException(404, "Catalog entry is unavailable")
    return {"release_id": str(release), "entry": entry}


class PortionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    amount: Decimal = Field(gt=0, le=10000, allow_inf_nan=False)
    unit: Literal["g", "servings"]
    entry_fingerprint: str = Field(pattern=r"^[0-9a-f]{64}$")


@router.post("/{release}/{kind}/{source}/portion")
def preview(
    release: UUID,
    kind: Kind,
    source: UUID,
    body: PortionRequest,
    session: UserSession = Depends(user_session),
):
    entry = detail(release, kind, source, session)["entry"]
    if entry["fingerprint"] != body.entry_fingerprint:
        raise HTTPException(409, "Catalog facts changed; review this portion again")
    try:
        return {"release_id": str(release), **portion(entry, body.amount, body.unit)}
    except CatalogError:
        raise HTTPException(
            422, "Use a portion unit supported by the reviewed nutrition basis"
        ) from None
