-- 03_sessions.sql : one row per session with funnel flags, plus a daily-activity table

DROP TABLE IF EXISTS sessions;

CREATE TABLE sessions AS
SELECT
    e.session_id,
    e.user_id,
    MIN(e.event_ts)                                AS session_start,
    DATE(MIN(e.event_ts))                          AS session_date,
    DATEDIFF(DATE(MIN(e.event_ts)), u.signup_date) AS days_since_signup,
    ea.variant                                     AS exp_variant,   -- NULL if not in the experiment
    MAX(e.event_name = 'app_open')                 AS reached_open,
    MAX(e.event_name = 'job_list_view')            AS reached_list,
    MAX(e.event_name = 'job_detail_view')          AS reached_detail,
    MAX(e.event_name = 'apply_click')              AS reached_click,
    MAX(e.event_name = 'apply_submit')             AS reached_submit
FROM events_clean e
JOIN users u ON u.user_id = e.user_id
LEFT JOIN experiment_assignments ea ON ea.user_id = e.user_id
GROUP BY e.session_id, e.user_id, u.signup_date, ea.variant;

ALTER TABLE sessions
    ADD PRIMARY KEY (session_id),
    ADD INDEX idx_user_date (user_id, session_date);

DROP TABLE IF EXISTS user_activity_daily;

-- A user is "active" on a day if they have at least one session that day.
CREATE TABLE user_activity_daily AS
SELECT DISTINCT user_id, session_date AS activity_date
FROM sessions;

ALTER TABLE user_activity_daily
    ADD PRIMARY KEY (user_id, activity_date),
    ADD INDEX idx_date (activity_date);
