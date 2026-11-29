"""
Synthetic event data for a Lokal-style local-jobs app.

WHY SYNTHETIC: Lokal's real data is private, and this project is a portfolio piece.
The generator encodes known behaviours (segment differences, a retention curve, and a
small experiment effect) so the SQL/statistics can be demonstrated end to end.
Findings from this data are therefore ILLUSTRATIVE, not real-world discoveries.

Session funnel:  app_open -> job_list_view -> job_detail_view -> apply_click -> apply_submit
"""
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd

from . import config

SEED = 42
N_USERS = 12_000
FIRST_SIGNUP = date(2026, 6, 1)
SIGNUP_WINDOW_DAYS = 90          # signups spread over 90 days
DATA_END = date(2026, 10, 31)    # observation ends here (every user observable for D30)
EXPERIMENT_START = date(2026, 8, 1)
TREATMENT_SUBMIT_LIFT = 1.12     # +12% relative lift on click -> submit for treatment users
DUPLICATE_RATE = 0.003           # injected duplicate events (data-quality realism)

DEVICES = (["low", "mid", "high"], [0.40, 0.42, 0.18])
CITIES = (["tier2", "tier3", "tier4"], [0.30, 0.45, 0.25])
LANGS = (["hi", "te", "ta", "kn", "mr", "bn"], [0.38, 0.16, 0.12, 0.10, 0.12, 0.12])
SOURCES = (["organic", "whatsapp_share", "paid_ads", "referral"], [0.35, 0.25, 0.25, 0.15])
CATEGORIES = ["delivery", "driver", "sales", "security", "retail", "office_admin", "factory"]

# Daily return curve per acquisition source: p(day) = floor + (p1 - floor) * exp(-(day-1)/tau)
RETENTION = {
    "organic": dict(p1=0.30, floor=0.04, tau=9),
    "whatsapp_share": dict(p1=0.38, floor=0.06, tau=12),
    "paid_ads": dict(p1=0.20, floor=0.02, tau=6),
    "referral": dict(p1=0.40, floor=0.07, tau=12),
}
BASE_STEP = dict(list=0.93, detail=0.64, click=0.30, submit=0.55)
HOUR_WEIGHTS = np.array([1, 1, 1, 1, 1, 2, 4, 8, 9, 7, 5, 5, 6, 6, 5, 5, 6, 8, 10, 11, 10, 8, 4, 2], float)
HOUR_WEIGHTS /= HOUR_WEIGHTS.sum()


def _step_probs(device, city, lang, source, treated):
    p = dict(BASE_STEP)
    if device == "low":
        p["detail"] *= 0.88; p["click"] *= 0.75
    elif device == "high":
        p["detail"] *= 1.05; p["click"] *= 1.10
    if city == "tier4":
        p["click"] *= 0.85; p["detail"] *= 0.95
    elif city == "tier2":
        p["click"] *= 1.05
    if lang == "te":
        p["detail"] *= 1.08
    elif lang == "mr":
        p["detail"] *= 0.90
    elif lang == "bn":
        p["list"] *= 0.96
    if source == "paid_ads":
        p["detail"] *= 0.90; p["click"] *= 0.85
    elif source == "referral":
        p["click"] *= 1.15
    elif source == "whatsapp_share":
        p["detail"] *= 1.05
    if treated:
        p["submit"] *= TREATMENT_SUBMIT_LIFT
    return {k: min(v, 0.97) for k, v in p.items()}


def generate(seed: int = SEED, n_users: int = N_USERS):
    """Return (users, events, experiment_assignments) DataFrames."""
    rng = np.random.default_rng(seed)

    signup_offsets = rng.integers(0, SIGNUP_WINDOW_DAYS, n_users)
    users = pd.DataFrame({
        "user_id": np.arange(1, n_users + 1),
        "signup_date": [FIRST_SIGNUP + timedelta(days=int(o)) for o in signup_offsets],
        "device_tier": rng.choice(DEVICES[0], n_users, p=DEVICES[1]),
        "city_tier": rng.choice(CITIES[0], n_users, p=CITIES[1]),
        "language": rng.choice(LANGS[0], n_users, p=LANGS[1]),
        "acquisition_source": rng.choice(SOURCES[0], n_users, p=SOURCES[1]),
    })

    # Experiment: new users from EXPERIMENT_START onward are randomised 50/50
    eligible = users["signup_date"] >= EXPERIMENT_START
    variants = np.where(rng.random(n_users) < 0.5, "control", "treatment")
    assign = users.loc[eligible, ["user_id", "signup_date"]].copy()
    assign["experiment_name"] = config.EXPERIMENT_NAME
    assign["variant"] = variants[eligible.values]
    assign = assign.rename(columns={"signup_date": "assigned_date"})[
        ["user_id", "experiment_name", "variant", "assigned_date"]]
    treated_ids = set(assign.loc[assign["variant"] == "treatment", "user_id"])

    rows, session_id = [], 0
    for u in users.itertuples(index=False):
        r = RETENTION[u.acquisition_source]
        n_days = (DATA_END - u.signup_date).days
        d = np.arange(n_days + 1)
        mult = rng.lognormal(0, 0.35)
        p = r["floor"] + (r["p1"] - r["floor"]) * np.exp(-(d - 1) / r["tau"])
        p = np.clip(p * mult, 0, 0.95)
        active = rng.random(n_days + 1) < p
        active[0] = True
        probs = _step_probs(u.device_tier, u.city_tier, u.language, u.acquisition_source,
                            u.user_id in treated_ids)
        for day in d[active]:
            for _ in range(1 + rng.poisson(0.35)):
                session_id += 1
                hour = rng.choice(24, p=HOUR_WEIGHTS)
                ts = datetime.combine(u.signup_date + timedelta(days=int(day)), datetime.min.time())
                ts += timedelta(hours=int(hour), minutes=int(rng.integers(0, 60)), seconds=int(rng.integers(0, 60)))
                cat = CATEGORIES[rng.integers(0, len(CATEGORIES))]
                rows.append((u.user_id, session_id, ts, "app_open", None))
                if rng.random() > probs["list"]:
                    continue
                ts += timedelta(seconds=int(rng.integers(2, 20)))
                rows.append((u.user_id, session_id, ts, "job_list_view", cat))
                if rng.random() > probs["detail"]:
                    continue
                ts += timedelta(seconds=int(rng.integers(5, 60)))
                rows.append((u.user_id, session_id, ts, "job_detail_view", cat))
                if rng.random() > probs["click"]:
                    continue
                ts += timedelta(seconds=int(rng.integers(5, 45)))
                rows.append((u.user_id, session_id, ts, "apply_click", cat))
                if rng.random() > probs["submit"]:
                    continue
                ts += timedelta(seconds=int(rng.integers(10, 90)))
                rows.append((u.user_id, session_id, ts, "apply_submit", cat))

    events = pd.DataFrame(rows, columns=["user_id", "session_id", "event_ts", "event_name", "job_category"])
    dupes = events.sample(frac=DUPLICATE_RATE, random_state=seed)
    events = pd.concat([events, dupes], ignore_index=True)
    events = events.sort_values(["event_ts", "user_id", "session_id"], kind="stable").reset_index(drop=True)
    events.insert(0, "event_id", np.arange(1, len(events) + 1))
    return users, events, assign
