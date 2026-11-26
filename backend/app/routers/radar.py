from __future__ import annotations
from datetime import datetime

from fastapi import APIRouter
from app.db import db, rows_to_list

router = APIRouter(tags=["到期雷达"])


@router.get("/到期雷达")
def expiry_radar():
    with db() as conn:
        rows = conn.execute(
            """
            SELECT s.id AS site_id, s.code, s.name, s.host, s.status AS site_status,
                   c.id AS cert_id, c.fingerprint, c.not_after, c.status AS cert_status
            FROM sites s
            LEFT JOIN certificates c ON c.site_id = s.id AND c.role = '现证'
            ORDER BY c.not_after ASC
            """
        ).fetchall()
        today = datetime.now().date()
        warn_days = int(
            conn.execute("SELECT value FROM settings WHERE key='到期告警天数'").fetchone()["value"]
        )
        out = []
        for r in rows:
            item = dict(r)
            if item.get("not_after"):
                left = (datetime.strptime(item["not_after"], "%Y-%m-%d").date() - today).days
                item["剩余天数"] = left
                item["告警"] = "紧急" if left <= warn_days else "平静"
            else:
                item["剩余天数"] = None
                item["告警"] = "无现证"
            out.append(item)
        return out
