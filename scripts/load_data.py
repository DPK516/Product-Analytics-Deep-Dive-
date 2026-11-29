"""Generate synthetic data and load it into the MySQL raw tables (users, events, experiment_assignments)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import data_generator, db  # noqa: E402


def load(engine) -> None:
    users, events, assign = data_generator.generate()
    users.to_sql("users", engine, if_exists="append", index=False, chunksize=5000, method="multi")
    events.to_sql("events", engine, if_exists="append", index=False, chunksize=10000, method="multi")
    assign.to_sql("experiment_assignments", engine, if_exists="append", index=False, chunksize=5000, method="multi")
    print(f"Loaded users={len(users):,}  events={len(events):,}  assignments={len(assign):,}")


if __name__ == "__main__":
    load(db.get_engine())
