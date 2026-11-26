from __future__ import annotations
import sqlite3
from contextlib import contextmanager
from app.config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS sites (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  host TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT '在册' CHECK(status IN ('在册','换证中','双证并存','已吊销'))
);
CREATE TABLE IF NOT EXISTS certificates (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  site_id INTEGER NOT NULL,
  fingerprint TEXT NOT NULL UNIQUE,
  common_name TEXT NOT NULL,
  role TEXT NOT NULL CHECK(role IN ('现证','新证','旧证')),
  not_before TEXT NOT NULL,
  not_after TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT '有效'
    CHECK(status IN ('有效','待挂载','宽限中','已吊销','已过期')),
  FOREIGN KEY(site_id) REFERENCES sites(id)
);
CREATE TABLE IF NOT EXISTS renewals (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  serial TEXT NOT NULL UNIQUE,
  site_id INTEGER NOT NULL,
  old_cert_id INTEGER,
  new_cert_id INTEGER,
  status TEXT NOT NULL DEFAULT '待换证'
    CHECK(status IN ('待换证','换证中','双证并存','已换证','吊销中','已吊销','已作废')),
  note TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  finished_at TEXT,
  FOREIGN KEY(site_id) REFERENCES sites(id),
  FOREIGN KEY(old_cert_id) REFERENCES certificates(id),
  FOREIGN KEY(new_cert_id) REFERENCES certificates(id)
);
CREATE TABLE IF NOT EXISTS grace_windows (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  renewal_id INTEGER NOT NULL UNIQUE,
  site_id INTEGER NOT NULL,
  old_cert_id INTEGER NOT NULL,
  new_cert_id INTEGER NOT NULL,
  status TEXT NOT NULL DEFAULT '宽限开' CHECK(status IN ('宽限开','宽限关')),
  opens_at TEXT NOT NULL,
  closes_at TEXT NOT NULL,
  FOREIGN KEY(renewal_id) REFERENCES renewals(id),
  FOREIGN KEY(site_id) REFERENCES sites(id)
);
CREATE TABLE IF NOT EXISTS handshake_probes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  site_id INTEGER NOT NULL,
  cert_id INTEGER,
  renewal_id INTEGER,
  result TEXT NOT NULL CHECK(result IN ('探针绿','探针红')),
  detail TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  FOREIGN KEY(site_id) REFERENCES sites(id)
);
CREATE TABLE IF NOT EXISTS revoke_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  renewal_id INTEGER NOT NULL,
  cert_id INTEGER NOT NULL,
  action TEXT NOT NULL CHECK(action IN ('吊销','下线')),
  created_at TEXT NOT NULL,
  note TEXT NOT NULL DEFAULT '',
  FOREIGN KEY(renewal_id) REFERENCES renewals(id),
  FOREIGN KEY(cert_id) REFERENCES certificates(id)
);
CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,
  value TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ledger_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kind TEXT NOT NULL,
  ref_id INTEGER,
  action TEXT NOT NULL,
  created_at TEXT NOT NULL,
  note TEXT NOT NULL DEFAULT ''
);
"""


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def db():
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with db() as conn:
        conn.executescript(SCHEMA)


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    return dict(row) if row is not None else None


def rows_to_list(rows) -> list[dict]:
    return [dict(r) for r in rows]
