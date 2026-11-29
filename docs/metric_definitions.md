# Metric definitions

Every metric below is computed in SQL (file references in brackets). Agreeing on definitions *before* analysing is what keeps numbers comparable.

| Metric | Definition | Where |
|---|---|---|
| **Event** | One logged action (`app_open`, `job_list_view`, `job_detail_view`, `apply_click`, `apply_submit`). Duplicates (same user, session, event, timestamp) are removed in `events_clean`. | `02_events_clean.sql` |
| **Session** | All events sharing a `session_id`. Session date = date of its first event. | `03_sessions.sql` |
| **Active user (day)** | A user with at least one session on that calendar day. | `user_activity_daily` |
| **Funnel step** | A session "reaches" a step if it contains that event. Steps are sequential by construction. | `04_funnel_overall.sql` |
| **Step conversion** | Sessions reaching step *k* / sessions reaching step *k-1*. | `04`, `05` |
| **Session apply rate** | Sessions with `apply_submit` / all `app_open` sessions. | `05` |
| **N-day retention (D1/D7/D14/D30)** | % of users active on exactly day N after signup. Only users whose day N is already observable are counted. | `07_retention_d1_d7_d30.sql` |
| **Weekly cohort retention** | % of a signup-week cohort active in week *k* after signup (week 0 = signup week). | `06_user_cohorts.sql` |
| **DAU / WAU / MAU** | Distinct active users per day / rolling 7 days / rolling 30 days. | `08_dau_wau_mau.sql` |
| **Stickiness** | Average DAU / MAU. | `08` |
| **Habit bucket** | Number of active days in the first 7 days after signup (1, 2, 3+). | `07` (`habit_formation`) |
| **Experiment primary metric** | User submitted >= 1 application within 7 days of signup (user-level, binary). | `09_experiment_results.sql` |
| **Experiment guardrail** | D7 retention by variant; must not drop. | `09` |

## Experiment design
- Unit of randomisation: new user (signed up on/after 1 Aug 2026), 50/50 split.
- Analysis unit equals randomisation unit (user), which avoids the common mistake of testing at session level with correlated sessions.
- Tests: sample-ratio-mismatch chi-square, pooled two-proportion z-test, unpooled 95% CI for the difference, power/sample-size calculation (`src/ab_testing.py`).
