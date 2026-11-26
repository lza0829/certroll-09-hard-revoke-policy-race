from __future__ import annotations
import os
from pathlib import Path

PROJECT_NAME = "证更簿"
DB_PATH = Path(os.environ.get("CERTROLL_DB", str(Path(__file__).resolve().parents[2] / "data" / "certroll.db")))
