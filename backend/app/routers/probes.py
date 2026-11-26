from __future__ import annotations
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.db import db, row_to_dict, rows_to_list
from app.services.common import audit, now_str

router = APIRouter(tags=["握手探针"])


class ProbeIn(BaseModel):
    site_id: int
    cert_id: int | None = None
    renewal_id: int | None = None
    force_red: bool = False


@router.get("/握手探针")
def list_probes():
    with db() as conn:
        return rows_to_list(
            conn.execute(
                """
                SELECT p.*, s.code AS site_code
                FROM handshake_probes p JOIN sites s ON s.id = p.site_id
                ORDER BY p.id DESC
                """
            ).fetchall()
        )


@router.post("/握手探针")
def run_probe(body: ProbeIn):
    with db() as conn:
        site = conn.execute("SELECT * FROM sites WHERE id=?", (body.site_id,)).fetchone()
        if not site:
            raise HTTPException(404, "站点不存在")
        cert = None
        if body.cert_id:
            cert = conn.execute("SELECT * FROM certificates WHERE id=?", (body.cert_id,)).fetchone()
        else:
            cert = conn.execute(
                "SELECT * FROM certificates WHERE site_id=? AND role='现证' ORDER BY id DESC LIMIT 1",
                (body.site_id,),
            ).fetchone()
        if body.force_red or not cert or cert["status"] in ("已吊销", "已过期"):
            result = "探针红"
            detail = "握手失败或证书不可用"
        else:
            result = "探针绿"
            detail = f"指纹 {cert['fingerprint']} 握手通过"
        cur = conn.execute(
            """
            INSERT INTO handshake_probes(site_id, cert_id, renewal_id, result, detail, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                body.site_id,
                cert["id"] if cert else None,
                body.renewal_id,
                result,
                detail,
                now_str(),
            ),
        )
        pid = cur.lastrowid
        audit(conn, "握手探针", pid, result, detail)
        return row_to_dict(conn.execute("SELECT * FROM handshake_probes WHERE id=?", (pid,)).fetchone())
