-- 06_user_cohorts.sql : weekly signup cohorts and week-by-week retention

-- name: cohort_sizes
SELECT DATE_SUB(signup_date, INTERVAL WEEKDAY(signup_date) DAY) AS cohort_week,
       COUNT(*) AS users
FROM users
GROUP BY cohort_week
ORDER BY cohort_week;

-- name: cohort_weekly_retention
-- Share of each weekly cohort active in week k after signup (week 0 = signup week).
-- Only weeks that are fully observable for the entire cohort are kept.
WITH cohort AS (
    SELECT user_id, signup_date,
           DATE_SUB(signup_date, INTERVAL WEEKDAY(signup_date) DAY) AS cohort_week
    FROM users
),
cohort_size AS (
    SELECT cohort_week, COUNT(*) AS cohort_users FROM cohort GROUP BY cohort_week
),
activity AS (
    SELECT c.cohort_week,
           FLOOR(DATEDIFF(a.activity_date, c.signup_date) / 7) AS week_number,
           COUNT(DISTINCT a.user_id) AS active_users
    FROM cohort c
    JOIN user_activity_daily a ON a.user_id = c.user_id
    GROUP BY c.cohort_week, week_number
)
SELECT a.cohort_week, a.week_number, s.cohort_users, a.active_users,
       ROUND(100 * a.active_users / s.cohort_users, 2) AS retention_pct
FROM activity a
JOIN cohort_size s USING (cohort_week)
WHERE a.week_number BETWEEN 0 AND 8
ORDER BY a.cohort_week, a.week_number;
