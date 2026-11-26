from __future__ import annotations
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.db import db, rows_to_list
from app.services.common import audit

router = APIRouter(tags=["簿规"])


class SettingPatch(BaseModel):
    key: str
    value: str


@router.get("/簿规")
def list_settings():
    with db() as conn:
        return rows_to_list(conn.execute("SELECT key, value FROM settings ORDER BY key").fetchall())


@router.put("/簿规")
def patch_setting(body: SettingPatch):
    with db() as conn:
        row = conn.execute("SELECT key FROM settings WHERE key=?", (body.key,)).fetchone()
        if not row:
            raise HTTPException(404, "簿规项不存在")
        conn.execute("UPDATE settings SET value=? WHERE key=?", (body.value, body.key))
        audit(conn, "簿规", None, "改簿规", f"{body.key}={body.value}")
        return {"key": body.key, "value": body.value}
