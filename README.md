# Product Analytics Deep-Dive: funnel, retention and A/B testing (MySQL)

An end-to-end product-analytics project for a **Lokal-style local-jobs app**: SQL (MySQL 8) -> funnel and retention analysis -> A/B test -> dashboard -> one-page recommendation memo.

> **Important:** the data is **synthetic** (Lokal's real data is private). Findings demonstrate the method, not real-world results. See [`docs/assumptions_and_limitations.md`](docs/assumptions_and_limitations.md).

## Problem statement
Digital products lose most users between first visit and a meaningful action, and most never return. This project answers, for a job-seeker app:
1. **Conversion:** where do users drop off between opening the app and submitting an application, and for which segments?
2. **Retention:** what share of new users return on D1/D7/D30, and what separates habitual users from one-time visitors?
3. **Decision-making:** if we test a fix for the weakest step, is the result trustworthy, and should we ship?

## Headline results (synthetic data, 12,000 users, ~0.4M events)
| Question | Result |
|---|---|
| Biggest funnel leak | Only **27.6%** of job-detail views lead to an *Apply* tap (72% drop) |
| Hardest-hit segments | Detail -> Apply is **21.8%** on low-end phones vs **33.3%** on high-end; **24.0%** in tier-4 cities vs 29.7% in tier-2 |
| Retention | D1 **33%**, D7 **19%**, D30 **6.6%**; D30 is **10.3%** for referral users vs **2.5%** for paid-ads users |
| Early habit signal | 3+ active days in week 1 -> **39%** D30 retention vs 19% for one-day users (correlational) |
| A/B test `apply_cta_redesign` | 7-day apply rate **25.2% -> 28.6%** (+3.4 pp, p = 0.019, 95% CI +0.6 to +6.2 pp); no SRM; D7-retention guardrail clean |
| Recommendation | Staged rollout of the redesign; next test = lighter job-detail screen for low-end devices ([memo](reports/insights_memo.pdf)) |

![funnel](dashboard/screenshots/funnel.png)
![retention](dashboard/screenshots/retention.png)

## Quick start
**Prerequisites:** Python 3.10+, MySQL 8.0 (local install, or `docker compose up -d` using the included `docker-compose.yml`).

```bash
git clone <your-repo-url> && cd product-analytics-deep-dive
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env            # edit if your MySQL credentials differ
# Local MySQL only (run once as root; Docker users can skip this):
#   CREATE USER 'analyst'@'%' IDENTIFIED BY 'analyst_pw';
#   GRANT ALL ON lokal_analytics.* TO 'analyst'@'%';

python scripts/run_pipeline.py     # schema -> synthetic data -> load -> clean/sessions tables -> views
python scripts/run_analysis.py     # run all queries, A/B stats, save CSVs + charts
python scripts/build_memo.py       # regenerate reports/insights_memo.{md,pdf}
streamlit run dashboard/app.py     # interactive dashboard
pytest -q                          # unit tests
jupyter notebook notebooks/        # walk-through notebooks
```
The data generator is seeded (`SEED = 42`), so results are reproducible.

## Project structure
```
product-analytics-deep-dive/
├── README.md
├── requirements.txt, .env.example, docker-compose.yml, .gitignore
├── sql/                      # the core: numbered, run in order
│   ├── 00_schema.sql            raw tables
│   ├── 01_explore_data.sql      row counts, event types, data-quality checks
│   ├── 02_events_clean.sql      de-duplicated events (ROW_NUMBER)
│   ├── 03_sessions.sql          session table with funnel flags + daily activity table
│   ├── 04_funnel_overall.sql    funnel with LAG / FIRST_VALUE window functions
│   ├── 05_funnel_by_segment.sql device, city tier, language, acquisition source
│   ├── 06_user_cohorts.sql      weekly cohorts and cohort retention
│   ├── 07_retention_d1_d7_d30.sql  N-day retention, by source, habit formation
│   ├── 08_dau_wau_mau.sql       rolling active users and stickiness
│   ├── 09_experiment_results.sql   primary metric, guardrail, mechanism check
│   └── 10_dashboard_views.sql   views for BI tools
├── notebooks/                # 01 funnel, 02 retention, 03 A/B test (executed, with outputs)
├── src/                      # config, db helpers, data generator, ab_testing, plots
├── scripts/                  # run_pipeline, run_analysis, build_memo, load/generate data
├── dashboard/                # Streamlit app + chart PNGs
├── reports/                  # insights_memo.pdf/.md and results/*.csv
├── tests/                    # pytest: A/B maths, generator
└── docs/                     # metric definitions, limitations, MySQL -> BigQuery notes
```

## SQL techniques demonstrated
CTEs, window functions (`ROW_NUMBER`, `LAG`, `FIRST_VALUE`), de-duplication, self-contained cohort and retention logic with observability checks, conditional aggregation, `UNION ALL` segment reports, rolling-window correlated sub-queries, views, indexes.

## Statistics demonstrated
Sample-ratio-mismatch test, two-proportion z-test, confidence interval for a difference, power / sample size, guardrail metrics, honest treatment of wide CIs and underpowered tests.

## Design choices
- **MySQL, not BigQuery:** runs anywhere for free. [`docs/mysql_to_bigquery_notes.md`](docs/mysql_to_bigquery_notes.md) maps each construct to BigQuery.
- **Named queries:** each `.sql` file marks queries with `-- name: xyz`, so the same SQL powers notebooks, the dashboard and the CSV exports.
- **Baseline vs treatment:** experiment sessions are excluded from the baseline funnel to avoid contamination.
- **Metric definitions** are written down in [`docs/metric_definitions.md`](docs/metric_definitions.md).

## Limitations
Synthetic data with planted effects; no real traffic, revenue or multi-device identity. See [`docs/assumptions_and_limitations.md`](docs/assumptions_and_limitations.md).
