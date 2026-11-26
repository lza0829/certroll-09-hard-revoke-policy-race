from __future__ import annotations
from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.db import db, row_to_dict, rows_to_list
from app.services.common import audit, now_str

router = APIRouter(tags=["换证单"])


class RenewalCreate(BaseModel):
    site_id: int
    note: str = ""


class AttachNew(BaseModel):
    fingerprint: str = Field(min_length=1)
    common_name: str = Field(min_length=1)
    not_before: str
    not_after: str


@router.get("/换证单")
def list_renewals():
    with db() as conn:
        return rows_to_list(
            conn.execute(
                """
                SELECT r.*, s.code AS site_code, s.name AS site_name
                FROM renewals r JOIN sites s ON s.id = r.site_id
                ORDER BY r.id DESC
                """
            ).fetchall()
        )


@router.post("/换证单")
def create_renewal(body: RenewalCreate):
    with db() as conn:
        site = conn.execute("SELECT * FROM sites WHERE id=?", (body.site_id,)).fetchone()
        if not site:
            raise HTTPException(404, "站点不存在")
        busy = conn.execute(
            """
            SELECT id FROM renewals
            WHERE site_id=? AND status IN ('待换证','换证中','双证并存','吊销中')
            """,
            (body.site_id,),
        ).fetchone()
        if busy:
            raise HTTPException(409, "该站点已有在途换证单")
        old = conn.execute(
            "SELECT id FROM certificates WHERE site_id=? AND role='现证' AND status='有效'",
            (body.site_id,),
        ).fetchone()
        if not old:
            raise HTTPException(400, "无有效现证可换")
        serial = f"换{datetime.now().strftime('%Y%m%d%H%M%S')}"
        cur = conn.execute(
            """
            INSERT INTO renewals(serial, site_id, old_cert_id, status, note, created_at)
            VALUES (?, ?, ?, '待换证', ?, ?)
            """,
            (serial, body.site_id, old["id"], body.note, now_str()),
        )
        rid = cur.lastrowid
        audit(conn, "换证单", rid, "开单", serial)
        return row_to_dict(conn.execute("SELECT * FROM renewals WHERE id=?", (rid,)).fetchone())


@router.post("/换证单/{rid}/挂新证")
def attach_new(rid: int, body: AttachNew):
    with db() as conn:
        r = conn.execute("SELECT * FROM renewals WHERE id=?", (rid,)).fetchone()
        if not r:
            raise HTTPException(404, "换证单不存在")
        if r["status"] not in ("待换证", "换证中"):
            raise HTTPException(400, f"当前状态不可挂新证: {r['status']}")
        cur = conn.execute(
            """
            INSERT INTO certificates(site_id, fingerprint, common_name, role, not_before, not_after, status)
            VALUES (?, ?, ?, '新证', ?, ?, '待挂载')
            """,
            (r["site_id"], body.fingerprint, body.common_name, body.not_before, body.not_after),
        )
        new_id = cur.lastrowid
        conn.execute(
            "UPDATE renewals SET new_cert_id=?, status='换证中' WHERE id=?",
            (new_id, rid),
        )
        conn.execute("UPDATE sites SET status='换证中' WHERE id=?", (r["site_id"],))
        audit(conn, "换证单", rid, "挂新证", body.fingerprint)
        return row_to_dict(conn.execute("SELECT * FROM renewals WHERE id=?", (rid,)).fetchone())


@router.post("/换证单/{rid}/开宽限")
def open_grace(rid: int):
    with db() as conn:
        r = conn.execute("SELECT * FROM renewals WHERE id=?", (rid,)).fetchone()
        if not r:
            raise HTTPException(404, "换证单不存在")
        if r["status"] != "换证中" or not r["new_cert_id"]:
            raise HTTPException(400, "须先挂新证再开宽限")
        exists = conn.execute("SELECT id FROM grace_windows WHERE renewal_id=?", (rid,)).fetchone()
        if exists:
            raise HTTPException(409, "宽限已开")
        days = int(conn.execute("SELECT value FROM settings WHERE key='宽限天数'").fetchone()["value"])
        opens = now_str()
        closes = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
        conn.execute(
            """
            INSERT INTO grace_windows(renewal_id, site_id, old_cert_id, new_cert_id, status, opens_at, closes_at)
            VALUES (?, ?, ?, ?, '宽限开', ?, ?)
            """,
            (rid, r["site_id"], r["old_cert_id"], r["new_cert_id"], opens, closes),
        )
        conn.execute("UPDATE renewals SET status='双证并存' WHERE id=?", (rid,))
        conn.execute("UPDATE sites SET status='双证并存' WHERE id=?", (r["site_id"],))
        conn.execute("UPDATE certificates SET status='宽限中' WHERE id IN (?, ?)", (r["old_cert_id"], r["new_cert_id"]))
        audit(conn, "双证宽限", rid, "开宽限", f"{days}天")
        return row_to_dict(conn.execute("SELECT * FROM renewals WHERE id=?", (rid,)).fetchone())
