import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import data_generator  # noqa: E402


def test_generator_is_deterministic_and_well_formed():
    u1, e1, a1 = data_generator.generate(seed=1, n_users=150)
    u2, e2, a2 = data_generator.generate(seed=1, n_users=150)
    assert e1.equals(e2) and u1.equals(u2) and a1.equals(a2)
    assert e1["event_id"].is_unique
    assert set(e1["event_name"]) <= {"app_open", "job_list_view", "job_detail_view", "apply_click", "apply_submit"}
    assert set(a1["variant"]) <= {"control", "treatment"}
    # no events before the user's signup date
    merged = e1.merge(u1, on="user_id")
    assert (merged["event_ts"].dt.date >= merged["signup_date"]).all()
