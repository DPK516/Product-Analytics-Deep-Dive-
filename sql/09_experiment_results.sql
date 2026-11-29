-- 09_experiment_results.sql : apply_cta_redesign (new users, 50/50 split)
-- Primary metric : user submitted at least one application within 7 days of signup
-- Guardrail      : D7 retention must not drop

-- name: experiment_primary
WITH user_outcome AS (
    SELECT ea.user_id, ea.variant,
           MAX(CASE WHEN e.event_name = 'apply_submit'
                     AND DATEDIFF(DATE(e.event_ts), u.signup_date) BETWEEN 0 AND 6
                    THEN 1 ELSE 0 END) AS applied_7d
    FROM experiment_assignments ea
    JOIN users u ON u.user_id = ea.user_id
    LEFT JOIN events_clean e ON e.user_id = ea.user_id
    WHERE ea.experiment_name = 'apply_cta_redesign'
    GROUP BY ea.user_id, ea.variant
)
SELECT variant,
       COUNT(*)        AS users,
       SUM(applied_7d) AS converters,
       ROUND(100 * AVG(applied_7d), 2) AS conversion_pct
FROM user_outcome
GROUP BY variant
ORDER BY variant;

-- name: experiment_guardrail_d7
SELECT ea.variant,
       COUNT(*) AS users,
       SUM(a.user_id IS NOT NULL) AS retained_d7,
       ROUND(100 * SUM(a.user_id IS NOT NULL) / COUNT(*), 2) AS retention_d7_pct
FROM experiment_assignments ea
JOIN users u ON u.user_id = ea.user_id
LEFT JOIN user_activity_daily a
       ON a.user_id = ea.user_id
      AND a.activity_date = DATE_ADD(u.signup_date, INTERVAL 7 DAY)
WHERE ea.experiment_name = 'apply_cta_redesign'
GROUP BY ea.variant
ORDER BY ea.variant;

-- name: experiment_session_step
-- Mechanism check: click -> submit conversion should move, earlier steps should not.
SELECT exp_variant AS variant,
       ROUND(100 * SUM(reached_list)   / SUM(reached_open),   2) AS open_to_list_pct,
       ROUND(100 * SUM(reached_detail) / SUM(reached_list),   2) AS list_to_detail_pct,
       ROUND(100 * SUM(reached_click)  / SUM(reached_detail), 2) AS detail_to_click_pct,
       ROUND(100 * SUM(reached_submit) / SUM(reached_click),  2) AS click_to_submit_pct
FROM sessions
WHERE exp_variant IS NOT NULL
GROUP BY exp_variant
ORDER BY exp_variant;
