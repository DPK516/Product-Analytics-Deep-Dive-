-- 08_dau_wau_mau.sql : activity and stickiness (DAU/MAU)

-- name: dau_wau_mau_daily
-- Rolling 7-day (WAU) and 30-day (MAU) distinct active users per day.
SELECT d.activity_date,
       d.dau,
       (SELECT COUNT(DISTINCT a.user_id) FROM user_activity_daily a
         WHERE a.activity_date BETWEEN DATE_SUB(d.activity_date, INTERVAL 6 DAY)  AND d.activity_date) AS wau,
       (SELECT COUNT(DISTINCT a.user_id) FROM user_activity_daily a
         WHERE a.activity_date BETWEEN DATE_SUB(d.activity_date, INTERVAL 29 DAY) AND d.activity_date) AS mau
FROM (
    SELECT activity_date, COUNT(*) AS dau
    FROM user_activity_daily
    GROUP BY activity_date
) d
ORDER BY d.activity_date;

-- name: stickiness_monthly
-- Average DAU/MAU per calendar month. June is overstated (the 30-day MAU window is not full yet);
-- later months fall because no new users are acquired after the last signup date (cohort decay).
WITH daily AS (
    SELECT d.activity_date, d.dau,
           (SELECT COUNT(DISTINCT a.user_id) FROM user_activity_daily a
             WHERE a.activity_date BETWEEN DATE_SUB(d.activity_date, INTERVAL 29 DAY) AND d.activity_date) AS mau
    FROM (SELECT activity_date, COUNT(*) AS dau FROM user_activity_daily GROUP BY activity_date) d
)
SELECT DATE_FORMAT(activity_date, '%Y-%m') AS month,
       ROUND(AVG(dau)) AS avg_dau,
       ROUND(AVG(mau)) AS avg_mau,
       ROUND(100 * AVG(dau / mau), 2) AS dau_mau_pct
FROM daily
GROUP BY month
ORDER BY month;
