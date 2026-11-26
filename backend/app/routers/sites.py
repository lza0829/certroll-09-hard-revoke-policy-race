from __future__ import annotations
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.db import db, row_to_dict, rows_to_list
from app.services.common import audit, now_str

router = APIRouter(tags=["证本"])


class CertIn(BaseModel):
    site_id: int
    fingerprint: str = Field(min_length=1)
    common_name: str = Field(min_length=1)
    role: str = "新证"
    not_before: str
    not_after: str


@router.get("/站点")
def list_sites():
    with db() as conn:
        return rows_to_list(conn.execute("SELECT * FROM sites ORDER BY id").fetchall())


@router.get("/证本")
def list_certs():
    with db() as conn:
        return rows_to_list(
            conn.execute(
                """
                SELECT c.*, s.code AS site_code, s.name AS site_name
                FROM certificates c JOIN sites s ON s.id = c.site_id
                ORDER BY c.id
                """
            ).fetchall()
        )


@router.post("/证本")
def add_cert(body: CertIn):
    if body.role not in ("现证", "新证", "旧证"):
        raise HTTPException(400, "角色不合法")
    with db() as conn:
        site = conn.execute("SELECT id FROM sites WHERE id=?", (body.site_id,)).fetchone()
        if not site:
            raise HTTPException(404, "站点不存在")
        try:
            cur = conn.execute(
                """
                INSERT INTO certificates(site_id, fingerprint, common_name, role, not_before, not_after, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    body.site_id,
                    body.fingerprint,
                    body.common_name,
                    body.role,
                    body.not_before,
                    body.not_after,
                    "待挂载" if body.role == "新证" else "有效",
                ),
            )
        except Exception as e:
            raise HTTPException(400, f"写入失败: {e}") from e
        cid = cur.lastrowid
        audit(conn, "证本", cid, "导入证书", body.fingerprint)
        return row_to_dict(conn.execute("SELECT * FROM certificates WHERE id=?", (cid,)).fetchone())
