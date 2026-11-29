-- 01_explore_data.sql : first look + data-quality checks (run in MySQL Workbench or via the notebooks)

-- name: table_row_counts
SELECT 'users' AS table_name, COUNT(*) AS row_count FROM users
UNION ALL SELECT 'events', COUNT(*) FROM events
UNION ALL SELECT 'experiment_assignments', COUNT(*) FROM experiment_assignments;

-- name: event_types
SELECT event_name, COUNT(*) AS events, COUNT(DISTINCT user_id) AS users
FROM events
GROUP BY event_name
ORDER BY events DESC;

-- name: date_range
SELECT (SELECT MIN(event_ts)    FROM events) AS first_event,
       (SELECT MAX(event_ts)    FROM events) AS last_event,
       (SELECT MIN(signup_date) FROM users)  AS first_signup,
       (SELECT MAX(signup_date) FROM users)  AS last_signup;

-- name: dq_duplicate_events
-- Same user + session + event + timestamp appearing more than once = duplicate logging.
SELECT COUNT(*) AS duplicate_rows
FROM (
    SELECT event_id,
           ROW_NUMBER() OVER (PARTITION BY user_id, session_id, event_name, event_ts ORDER BY event_id) AS rn
    FROM events
) t
WHERE rn > 1;

-- name: dq_events_before_signup
SELECT COUNT(*) AS events_before_signup
FROM events e JOIN users u USING (user_id)
WHERE DATE(e.event_ts) < u.signup_date;

-- name: dq_null_checks
SELECT SUM(user_id IS NULL) AS null_user, SUM(session_id IS NULL) AS null_session,
       SUM(event_ts IS NULL) AS null_ts, SUM(event_name IS NULL) AS null_event
FROM events;
