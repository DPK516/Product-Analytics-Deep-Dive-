"""Generate synthetic data and save CSV copies in data/ (optional, for inspection)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config, data_generator  # noqa: E402

if __name__ == "__main__":
    users, events, assign = data_generator.generate()
    config.DATA_DIR.mkdir(exist_ok=True)
    users.to_csv(config.DATA_DIR / "users.csv", index=False)
    events.to_csv(config.DATA_DIR / "events.csv", index=False)
    assign.to_csv(config.DATA_DIR / "experiment_assignments.csv", index=False)
    print(f"users={len(users):,} events={len(events):,} assignments={len(assign):,}")
