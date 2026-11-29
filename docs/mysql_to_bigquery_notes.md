# MySQL -> BigQuery cheat sheet

This project runs on MySQL 8. The role you are applying for prefers BigQuery. The analytical logic (funnels, cohorts, retention, window functions) is identical; mostly syntax differs.

| Task | MySQL (this repo) | BigQuery Standard SQL |
|---|---|---|
| Table reference | `events_clean` | `` `project.dataset.events_clean` `` |
| Date difference (days) | `DATEDIFF(a, b)` | `DATE_DIFF(a, b, DAY)` |
| Add days | `DATE_ADD(d, INTERVAL 7 DAY)` | `DATE_ADD(d, INTERVAL 7 DAY)` (same) |
| Subtract days | `DATE_SUB(d, INTERVAL 6 DAY)` | `DATE_SUB(d, INTERVAL 6 DAY)` (same) |
| Date from timestamp | `DATE(ts)` | `DATE(ts)` (same) |
| Start of week (Mon) | `DATE_SUB(d, INTERVAL WEEKDAY(d) DAY)` | `DATE_TRUNC(d, WEEK(MONDAY))` |
| Format as month | `DATE_FORMAT(d, '%Y-%m')` | `FORMAT_DATE('%Y-%m', d)` |
| Boolean as number | `SUM(col = 1)`, `MAX(x = 'a')` | `SUM(CAST(col = 1 AS INT64))`, `MAX(CAST(x = 'a' AS INT64))` |
| Integer division | `FLOOR(a / b)` | `DIV(a, b)` or `FLOOR(a / b)` |
| Window functions / CTEs | supported (8.0+) | supported |
| De-duplicate | `ROW_NUMBER() OVER (...) = 1` | same, or `QUALIFY ROW_NUMBER() OVER (...) = 1` |
| Create table from query | `CREATE TABLE t AS SELECT ...` | same |
| Correlated sub-select for rolling windows | works, slow on big data | prefer window `RANGE` frames or a date-spine join |

## Concepts that exist only in BigQuery (worth learning next)
- **`UNNEST`**: GA4 and many event exports store event parameters as nested/repeated fields. You flatten them with `CROSS JOIN UNNEST(event_params) AS p`.
- **Partitioned and clustered tables**: cost is based on bytes scanned, so filter on the partition column (usually date) and select only needed columns.
- **Wildcard tables** (`events_*` with `_TABLE_SUFFIX`) for date-sharded exports.
- **Dry run / bytes processed**: check query cost in the console before running.

## Suggested practice
1. Open the BigQuery sandbox (free, no card needed) and query the public GA4 e-commerce sample dataset.
2. Re-write `04_funnel_overall.sql` and `07_retention_d1_d7_d30.sql` against it using the table above.
3. Then you can honestly add "BigQuery" to your skills.
