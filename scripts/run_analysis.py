"""
Run every analysis query, save CSV results, run the A/B test statistics, and render charts.

Usage:  python scripts/run_analysis.py      (after scripts/run_pipeline.py)
Outputs: reports/results/*.csv, reports/results/ab_test_summary.json, dashboard/screenshots/*.png
"""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: write PNGs without opening windows

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import ab_testing, config, db, plots  # noqa: E402

ANALYSIS_FILES = [
    "01_explore_data.sql", "04_funnel_overall.sql", "05_funnel_by_segment.sql", "06_user_cohorts.sql",
    "07_retention_d1_d7_d30.sql", "08_dau_wau_mau.sql", "09_experiment_results.sql",
]


def run_ab_test(results: dict) -> dict:
    prim = results["experiment_primary"].set_index("variant")
    c, t = prim.loc["control"], prim.loc["treatment"]
    test = ab_testing.two_proportion_ztest(int(c.converters), int(c.users), int(t.converters), int(t.users))
    srm = ab_testing.srm_check(int(c.users), int(t.users))
    needed = ab_testing.required_sample_size(test["p_control"], 0.02)
    guard = results["experiment_guardrail_d7"].set_index("variant")
    g = ab_testing.two_proportion_ztest(int(guard.loc["control", "retained_d7"]), int(guard.loc["control", "users"]),
                                        int(guard.loc["treatment", "retained_d7"]), int(guard.loc["treatment", "users"]))
    return {
        "n_control": int(c.users), "n_treatment": int(t.users),
        "primary": {k: (v if isinstance(v, bool) else float(v)) for k, v in test.items()},
        "srm": {k: (v if isinstance(v, bool) else float(v)) for k, v in srm.items()},
        "guardrail_d7": {k: (v if isinstance(v, bool) else float(v)) for k, v in g.items()},
        "users_per_arm_needed_for_2pp_mde": needed,
    }


def main():
    config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    config.CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    engine = db.get_engine()

    results = {}
    for f in ANALYSIS_FILES:
        results.update(db.run_named_queries(engine, config.SQL_DIR / f))
    for name, df in results.items():
        df.to_csv(config.RESULTS_DIR / f"{name}.csv", index=False)
    print(f"Saved {len(results)} result tables to {config.RESULTS_DIR}")

    ab = run_ab_test(results)
    (config.RESULTS_DIR / "ab_test_summary.json").write_text(json.dumps(ab, indent=2))
    print(f"A/B: lift {ab['primary']['abs_lift']*100:+.2f} pp, p={ab['primary']['p_value']:.4f}")

    plots.funnel_chart(results["funnel_overall"], config.CHARTS_DIR / "funnel.png")
    plots.segment_chart(results["funnel_by_segment"], config.CHARTS_DIR / "segments.png")
    plots.retention_chart(results["retention_by_source"], results["cohort_weekly_retention"],
                          config.CHARTS_DIR / "retention.png")
    plots.stickiness_chart(results["dau_wau_mau_daily"], config.CHARTS_DIR / "stickiness.png")
    plots.experiment_chart(ab["primary"], config.CHARTS_DIR / "experiment.png")
    print(f"Charts saved to {config.CHARTS_DIR}")


if __name__ == "__main__":
    main()
