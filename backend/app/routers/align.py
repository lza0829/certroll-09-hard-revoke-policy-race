from __future__ import annotations
from fastapi import APIRouter
from app.db import db

router = APIRouter(tags=["对齐核读"])


@router.get("/对齐核读")
def align_read():
    with db() as conn:
        renewals_total = conn.execute("SELECT COUNT(*) AS c FROM renewals").fetchone()["c"]
        renewals_done = conn.execute(
            "SELECT COUNT(*) AS c FROM renewals WHERE status IN ('已换证','已吊销')"
        ).fetchone()["c"]
        grace_open = conn.execute(
            "SELECT COUNT(*) AS c FROM grace_windows WHERE status='宽限开'"
        ).fetchone()["c"]
        probes_green = conn.execute(
            "SELECT COUNT(*) AS c FROM handshake_probes WHERE result='探针绿'"
        ).fetchone()["c"]
        probes_red = conn.execute(
            "SELECT COUNT(*) AS c FROM handshake_probes WHERE result='探针红'"
        ).fetchone()["c"]
        revoked = conn.execute("SELECT COUNT(*) AS c FROM revoke_events").fetchone()["c"]
        live_certs = conn.execute(
            "SELECT COUNT(*) AS c FROM certificates WHERE status IN ('有效','宽限中')"
        ).fetchone()["c"]
        return {
            "换证单总数": renewals_total,
            "已收口换证单": renewals_done,
            "宽限开窗数": grace_open,
            "探针绿次数": probes_green,
            "探针红次数": probes_red,
            "吊销事件数": revoked,
            "有效在册证数": live_certs,
            "核读口吻": "换证申请、握手与吊销是否同命运，以现场证本为准",
        }
