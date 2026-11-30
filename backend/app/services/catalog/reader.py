"""Allowlisted server reads after verified user-session authentication."""

from backend.app.db import transport as httpx
from fastapi import HTTPException

from backend.app.core.settings import required_setting
from backend.app.db.client import UserSession
from backend.app.db.trusted import server_headers


def catalog_read(session: UserSession, name: str, payload: dict):
    if not session.user_id or name not in {
        "catalog_search",
        "catalog_get_entry",
        "catalog_barcode",
        "catalog_discovery_status",
        "catalog_discovery_search",
        "catalog_discovery_search_v2",
        "catalog_discovery_detail",
        "catalog_discovery_components",
        "catalog_discovery_lookup",
    }:
        raise HTTPException(403, "Catalog operation unavailable")
    try:
        response = httpx.post(
            required_setting("SUPABASE_URL").rstrip("/") + "/rest/v1/rpc/" + name,
            headers=server_headers(),
            json=payload,
            timeout=20,
        )
        if response.is_error:
            try:
                code = response.json().get("code")
            except ValueError:
                code = None
            if code == "23505":
                raise HTTPException(409, "Catalog changed; search and review again")
            if code in {"22023", "22P02", "22003"}:
                raise HTTPException(422, "Invalid catalog query or cursor")
            raise HTTPException(503, "Catalog storage is unavailable")
        return response.json()
    except (httpx.HTTPError, ValueError, RuntimeError):
        raise HTTPException(503, "Catalog storage is unavailable") from None
