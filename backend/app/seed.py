from __future__ import annotations
from datetime import datetime, timedelta

from app.db import db, init_db
from app.services.common import audit, now_str


def seed_if_empty() -> None:
    init_db()
    with db() as conn:
        n = conn.execute("SELECT COUNT(*) AS c FROM sites").fetchone()["c"]
        if n:
            return
        now = now_str()
        soon = (datetime.now() + timedelta(days=12)).strftime("%Y-%m-%d")
        past = (datetime.now() - timedelta(days=350)).strftime("%Y-%m-%d")
        conn.execute(
            "INSERT INTO sites(code, name, host, status) VALUES ('站点甲', '门户主站', 'portal.example.local', '在册')"
        )
        site_id = conn.execute("SELECT id FROM sites WHERE code='站点甲'").fetchone()["id"]
        conn.execute(
            """
            INSERT INTO certificates(site_id, fingerprint, common_name, role, not_before, not_after, status)
            VALUES (?, '甲现证指纹001', 'portal.example.local', '现证', ?, ?, '有效')
            """,
            (site_id, past, soon),
        )
        conn.execute(
            """
            INSERT INTO settings(key, value) VALUES
              ('宽限天数', '7'),
              ('允许硬吊销', '否'),
              ('到期告警天数', '30')
            """
        )
        serial = f"换{datetime.now().strftime('%Y%m%d')}0001"
        old_id = conn.execute("SELECT id FROM certificates WHERE fingerprint='甲现证指纹001'").fetchone()["id"]
        conn.execute(
            """
            INSERT INTO renewals(serial, site_id, old_cert_id, status, note, created_at)
            VALUES (?, ?, ?, '待换证', '种子可开换证单', ?)
            """,
            (serial, site_id, old_id, now),
        )
        audit(conn, "系统", None, "种子初始化", "证更簿")
