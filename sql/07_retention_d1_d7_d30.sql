-- 07_retention_d1_d7_d30.sql : classic "N-day" retention (active exactly on day N after signup)

-- name: retention_overall
WITH n_days AS (SELECT 1 AS n UNION ALL SELECT 7 UNION ALL SELECT 14 UNION ALL SELECT 30),
max_d AS (SELECT MAX(activity_date) AS max_date FROM user_activity_daily),
eligible AS (
    SELECT u.user_id, u.signup_date, nd.n
    FROM users u
    CROSS JOIN n_days nd
    CROSS JOIN max_d m
    WHERE DATE_ADD(u.signup_date, INTERVAL nd.n DAY) <= m.max_date   -- day N must be observable
)
SELECT CONCAT('D', e.n) AS metric, e.n AS day_n,
       COUNT(*) AS eligible_users,
       SUM(a.user_id IS NOT NULL) AS retained_users,
       ROUND(100 * SUM(a.user_id IS NOT NULL) / COUNT(*), 2) AS retention_pct
FROM eligible e
LEFT JOIN user_activity_daily a
       ON a.user_id = e.user_id
      AND a.activity_date = DATE_ADD(e.signup_date, INTERVAL e.n DAY)
GROUP BY e.n
ORDER BY e.n;

-- name: retention_by_source
WITH n_days AS (SELECT 1 AS n UNION ALL SELECT 7 UNION ALL SELECT 30),
max_d AS (SELECT MAX(activity_date) AS max_date FROM user_activity_daily),
eligible AS (
    SELECT u.user_id, u.signup_date, u.acquisition_source, nd.n
    FROM users u
    CROSS JOIN n_days nd
    CROSS JOIN max_d m
    WHERE DATE_ADD(u.signup_date, INTERVAL nd.n DAY) <= m.max_date
)
SELECT e.acquisition_source, CONCAT('D', e.n) AS metric, e.n AS day_n,
       COUNT(*) AS eligible_users,
       ROUND(100 * SUM(a.user_id IS NOT NULL) / COUNT(*), 2) AS retention_pct
FROM eligible e
LEFT JOIN user_activity_daily a
       ON a.user_id = e.user_id
      AND a.activity_date = DATE_ADD(e.signup_date, INTERVAL e.n DAY)
GROUP BY e.acquisition_source, e.n
ORDER BY e.n, retention_pct DESC;

-- name: habit_formation
-- Does being active on 3+ of the first 7 days predict still being around at D30?
WITH first7 AS (
    SELECT u.user_id, u.signup_date, COUNT(a.activity_date) AS active_days_first7
    FROM users u
    LEFT JOIN user_activity_daily a
           ON a.user_id = u.user_id
          AND DATEDIFF(a.activity_date, u.signup_date) BETWEEN 0 AND 6
    GROUP BY u.user_id, u.signup_date
)
SELECT CASE WHEN f.active_days_first7 >= 3 THEN '3+ active days'
            WHEN f.active_days_first7 = 2  THEN '2 active days'
            ELSE '1 active day' END AS first_week_bucket,
       COUNT(*) AS users,
       ROUND(100 * AVG(d30.user_id IS NOT NULL), 2) AS retained_d30_pct
FROM first7 f
LEFT JOIN user_activity_daily d30
       ON d30.user_id = f.user_id
      AND d30.activity_date BETWEEN DATE_ADD(f.signup_date, INTERVAL 28 DAY)
                                AND DATE_ADD(f.signup_date, INTERVAL 32 DAY)
GROUP BY first_week_bucket
ORDER BY retained_d30_pct DESC;
