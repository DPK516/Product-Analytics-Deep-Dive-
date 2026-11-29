-- 10_dashboard_views.sql : views that feed the dashboard (also usable from Looker Studio / Power BI via MySQL connector)

CREATE OR REPLACE VIEW vw_sessions_enriched AS
SELECT s.session_id, s.user_id, s.session_start, s.session_date, s.days_since_signup, s.exp_variant,
       s.reached_open, s.reached_list, s.reached_detail, s.reached_click, s.reached_submit,
       u.signup_date, u.device_tier, u.city_tier, u.language, u.acquisition_source
FROM sessions s
JOIN users u ON u.user_id = s.user_id;

CREATE OR REPLACE VIEW vw_daily_kpis AS
SELECT session_date,
       COUNT(DISTINCT user_id)  AS active_users,
       COUNT(*)                 AS sessions,
       SUM(reached_submit)      AS applications,
       ROUND(100 * SUM(reached_submit) / COUNT(*), 2) AS session_apply_rate_pct
FROM sessions
GROUP BY session_date;
