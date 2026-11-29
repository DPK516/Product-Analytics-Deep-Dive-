-- 02_events_clean.sql : de-duplicated event table used by every downstream query
DROP TABLE IF EXISTS events_clean;

CREATE TABLE events_clean AS
SELECT event_id, user_id, session_id, event_ts, event_name, job_category
FROM (
    SELECT e.*,
           ROW_NUMBER() OVER (PARTITION BY user_id, session_id, event_name, event_ts ORDER BY event_id) AS rn
    FROM events e
) t
WHERE rn = 1;

ALTER TABLE events_clean
    ADD PRIMARY KEY (event_id),
    ADD INDEX idx_user_ts (user_id, event_ts),
    ADD INDEX idx_session (session_id);
