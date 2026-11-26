from __future__ import annotations
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.db import db, row_to_dict, rows_to_list
from app.services.common import audit, now_str

router = APIRouter(tags=["吊销痕"])


class RevokeIn(BaseModel):
    renewal_id: int
    note: str = ""


@router.get("/吊销痕")
def list_revokes():
    with db() as conn:
        return rows_to_list(
            conn.execute(
                """
                SELECT v.*, c.fingerprint, r.serial AS renewal_serial
                FROM revoke_events v
                JOIN certificates c ON c.id = v.cert_id
                JOIN renewals r ON r.id = v.renewal_id
                ORDER BY v.id DESC
                """
            ).fetchall()
        )


@router.post("/吊销痕")
def revoke_old(body: RevokeIn):
    with db() as conn:
        r = conn.execute("SELECT * FROM renewals WHERE id=?", (body.renewal_id,)).fetchone()
        if not r:
            raise HTTPException(404, "换证单不存在")
        if r["status"] not in ("已换证", "双证并存", "吊销中"):
            raise HTTPException(400, f"当前状态不可吊销: {r['status']}")
        hard = conn.execute("SELECT value FROM settings WHERE key='允许硬吊销'").fetchone()["value"]
        grace = conn.execute(
            "SELECT * FROM grace_windows WHERE renewal_id=?", (body.renewal_id,)
        ).fetchone()
        if grace and grace["status"] == "宽限开" and hard != "是":
            raise HTTPException(400, "宽限仍开且簿规不允许硬吊销")
        old_id = r["old_cert_id"]
        if not old_id:
            raise HTTPException(400, "无旧证可吊销")
        conn.execute("UPDATE renewals SET status='吊销中' WHERE id=?", (body.renewal_id,))
        conn.execute(
            "UPDATE certificates SET status='已吊销', role='旧证' WHERE id=?",
            (old_id,),
        )
        cur = conn.execute(
            """
            INSERT INTO revoke_events(renewal_id, cert_id, action, created_at, note)
            VALUES (?, ?, '吊销', ?, ?)
            """,
            (body.renewal_id, old_id, now_str(), body.note),
        )
        vid = cur.lastrowid
        conn.execute(
            "UPDATE renewals SET status='已吊销', finished_at=? WHERE id=?",
            (now_str(), body.renewal_id),
        )
        conn.execute("UPDATE sites SET status='在册' WHERE id=?", (r["site_id"],))
        audit(conn, "吊销痕", vid, "吊销旧证", body.note)
        return row_to_dict(conn.execute("SELECT * FROM revoke_events WHERE id=?", (vid,)).fetchone())
