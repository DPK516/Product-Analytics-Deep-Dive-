# Assumptions and limitations

**Read this before quoting any number from this repository.**

1. **The data is synthetic.** Lokal's real data is private. `src/data_generator.py` simulates a local-jobs app with a funnel, segment differences, a decaying retention curve and one experiment. Because those behaviours are *written into the generator*, the "findings" demonstrate that the SQL and statistics recover them correctly; they are **not** discoveries about real users or about Lokal.
2. **The experiment effect is planted** (+12% relative on click -> submit for treatment users). The notebook shows how to analyse an experiment properly; it does not show a real lift.
3. **The habit-formation result is correlational.** Users who return more in week 1 are probably more motivated overall; the analysis cannot show that nudging a user to a third day would cause retention.
4. **Stickiness is distorted by the data window.** No users are acquired after 29 Aug, so DAU/MAU falls as cohorts decay, and June looks inflated because the 30-day MAU window is not yet full.
5. **Simplifications:** one event stream, no revenue, no paid-ads cost, no notification data, no multi-device identity, no bots, no timezone handling (all timestamps are one timezone).
6. **Injected data-quality issue:** ~0.3% duplicate events, handled in `02_events_clean.sql`. Real logs have many more problems (late events, schema changes, test accounts).
7. **MySQL, not BigQuery.** The analysis uses MySQL 8; see `mysql_to_bigquery_notes.md` for how each query translates.

## How to describe this honestly on a CV
"Built an end-to-end product-analytics project on a **simulated** local-jobs app dataset (MySQL): funnel, retention, cohort and A/B-test analysis with a dashboard and recommendation memo." Do not present the numbers as real-world results.
