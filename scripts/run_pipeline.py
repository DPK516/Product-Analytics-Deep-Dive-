"""
End-to-end build:  schema -> synthetic data -> load -> clean/sessions tables -> dashboard views.

Usage:  python scripts/run_pipeline.py
Needs a running MySQL 8 server (see README) and credentials in .env (or defaults).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.load_data import load  # noqa: E402
from src import config, db  # noqa: E402


def main():
    print("1/4 Creating schema ...")
    db.run_sql_file(db.get_engine(with_database=False), config.SQL_DIR / "00_schema.sql")
    engine = db.get_engine()

    print("2/4 Generating + loading synthetic data ...")
    load(engine)

    print("3/4 Building events_clean, sessions, user_activity_daily ...")
    for f in ["02_events_clean.sql", "03_sessions.sql"]:
        db.run_sql_file(engine, config.SQL_DIR / f)
        print(f"   ran {f}")

    print("4/4 Creating dashboard views ...")
    db.run_sql_file(engine, config.SQL_DIR / "10_dashboard_views.sql")
    print("Done. Next: python scripts/run_analysis.py")


if __name__ == "__main__":
    main()
