from __future__ import annotations
from fastapi import APIRouter, HTTPException
from app.db import db, row_to_dict, rows_to_list
from app.services.common import audit, now_str

router = APIRouter(tags=["双证宽限"])


@router.get("/双证宽限")
def list_grace():
    with db() as conn:
        return rows_to_list(
            conn.execute(
                """
                SELECT g.*, s.code AS site_code, r.serial AS renewal_serial
                FROM grace_windows g
                JOIN sites s ON s.id = g.site_id
                JOIN renewals r ON r.id = g.renewal_id
                ORDER BY g.id DESC
                """
            ).fetchall()
        )


@router.post("/双证宽限/{gid}/关宽限")
def close_grace(gid: int):
    with db() as conn:
        g = conn.execute("SELECT * FROM grace_windows WHERE id=?", (gid,)).fetchone()
        if not g:
            raise HTTPException(404, "宽限不存在")
        if g["status"] != "宽限开":
            raise HTTPException(400, "宽限已关")
        conn.execute("UPDATE grace_windows SET status='宽限关' WHERE id=?", (gid,))
        conn.execute(
            "UPDATE renewals SET status='已换证', finished_at=? WHERE id=?",
            (now_str(), g["renewal_id"]),
        )
        conn.execute(
            "UPDATE certificates SET role='现证', status='有效' WHERE id=?",
            (g["new_cert_id"],),
        )
        conn.execute(
            "UPDATE certificates SET role='旧证', status='有效' WHERE id=?",
            (g["old_cert_id"],),
        )
        conn.execute("UPDATE sites SET status='在册' WHERE id=?", (g["site_id"],))
        audit(conn, "双证宽限", gid, "关宽限", "")
        return row_to_dict(conn.execute("SELECT * FROM grace_windows WHERE id=?", (gid,)).fetchone())
