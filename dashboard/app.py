"""
Streamlit dashboard on top of the MySQL tables/queries.

Run:  streamlit run dashboard/app.py
(Prerequisite: python scripts/run_pipeline.py)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from src import ab_testing, config, db  # noqa: E402

st.set_page_config(page_title="Product Analytics Deep-Dive", layout="wide")


@st.cache_data(show_spinner="Querying MySQL ...")
def load_all() -> dict:
    engine = db.get_engine()
    out = {}
    for f in ["04_funnel_overall.sql", "05_funnel_by_segment.sql", "06_user_cohorts.sql",
              "07_retention_d1_d7_d30.sql", "08_dau_wau_mau.sql", "09_experiment_results.sql"]:
        out.update(db.run_named_queries(engine, config.SQL_DIR / f))
    out["kpis"] = db.read_sql(engine, "SELECT COUNT(DISTINCT user_id) AS users, COUNT(*) AS sessions, "
                                      "SUM(reached_submit) AS applications FROM sessions")
    return out


st.title("Product Analytics Deep-Dive")
st.caption("Synthetic Lokal-style local-jobs app data (MySQL). Numbers illustrate the method, not real Lokal metrics.")

try:
    d = load_all()
except Exception as exc:  # noqa: BLE001
    st.error(f"Could not read from MySQL: {exc}\n\nRun `python scripts/run_pipeline.py` first and check your `.env`.")
    st.stop()

k = d["kpis"].iloc[0]
ret = d["retention_overall"].set_index("metric")["retention_pct"]
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Users", f"{int(k.users):,}")
c2.metric("Sessions", f"{int(k.sessions):,}")
c3.metric("Applications", f"{int(k.applications):,}")
c4.metric("D1 / D7 retention", f"{ret['D1']:.0f}% / {ret['D7']:.0f}%")
c5.metric("D30 retention", f"{ret['D30']:.1f}%")

tab_f, tab_r, tab_s, tab_e = st.tabs(["Funnel", "Retention", "Stickiness", "Experiment"])

with tab_f:
    funnel = d["funnel_overall"]
    st.subheader("Session funnel (baseline sessions)")
    st.bar_chart(funnel.set_index("step")["pct_of_sessions"])
    st.dataframe(funnel, hide_index=True, width="stretch")
    st.subheader("Funnel by segment")
    seg = d["funnel_by_segment"]
    dim = st.selectbox("Dimension", sorted(seg["dimension"].unique()))
    st.dataframe(seg[seg["dimension"] == dim].drop(columns="dimension"), hide_index=True, width="stretch")

with tab_r:
    by_src = d["retention_by_source"].pivot(index="acquisition_source", columns="metric", values="retention_pct")
    st.subheader("Retention by acquisition source (%)")
    st.dataframe(by_src[["D1", "D7", "D30"]], width="stretch")
    st.bar_chart(by_src[["D1", "D7", "D30"]])
    st.subheader("Weekly cohort retention (%)")
    coh = d["cohort_weekly_retention"].pivot(index="cohort_week", columns="week_number", values="retention_pct")
    st.dataframe(coh.style.background_gradient(cmap="Blues", axis=None).format("{:.0f}"), width="stretch")
    st.subheader("Habit formation: active days in week 1 vs D30 retention")
    st.dataframe(d["habit_formation"], hide_index=True, width="stretch")

with tab_s:
    daily = d["dau_wau_mau_daily"].set_index("activity_date")
    st.subheader("DAU / WAU / MAU")
    st.line_chart(daily[["dau", "wau", "mau"]])
    st.dataframe(d["stickiness_monthly"], hide_index=True, width="stretch")

with tab_e:
    prim = d["experiment_primary"].set_index("variant")
    c, t = prim.loc["control"], prim.loc["treatment"]
    res = ab_testing.two_proportion_ztest(int(c.converters), int(c.users), int(t.converters), int(t.users))
    st.subheader("apply_cta_redesign: applied within 7 days")
    st.dataframe(prim.reset_index(), hide_index=True, width="stretch")
    m1, m2, m3 = st.columns(3)
    m1.metric("Absolute lift", f"{res['abs_lift'] * 100:+.2f} pp")
    m2.metric("p-value", f"{res['p_value']:.3f}")
    m3.metric("95% CI", f"{res['ci_low'] * 100:+.1f} to {res['ci_high'] * 100:+.1f} pp")
    st.caption("Mechanism check (click -> submit should move, earlier steps should not):")
    st.dataframe(d["experiment_session_step"], hide_index=True, width="stretch")
    st.caption("Guardrail: D7 retention by variant")
    st.dataframe(d["experiment_guardrail_d7"], hide_index=True, width="stretch")
