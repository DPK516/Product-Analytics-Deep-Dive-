"""Central configuration: database credentials (from env / .env) and project paths."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "sql"
RESULTS_DIR = ROOT / "reports" / "results"
CHARTS_DIR = ROOT / "dashboard" / "screenshots"
DATA_DIR = ROOT / "data"


def _load_dotenv():
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


_load_dotenv()

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "analyst")
DB_PASSWORD = os.getenv("DB_PASSWORD", "analyst_pw")
DB_NAME = os.getenv("DB_NAME", "lokal_analytics")

EXPERIMENT_NAME = "apply_cta_redesign"
