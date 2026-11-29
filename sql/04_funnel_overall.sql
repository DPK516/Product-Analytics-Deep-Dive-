-- 04_funnel_overall.sql : session-level funnel, baseline sessions only
-- Treatment-arm sessions are excluded so the experiment does not contaminate the baseline funnel.

-- name: funnel_overall
SELECT
    step_order,
    step,
    sessions,
    ROUND(100 * sessions / FIRST_VALUE(sessions) OVER (ORDER BY step_order), 2) AS pct_of_sessions,
    ROUND(100 * sessions / LAG(sessions) OVER (ORDER BY step_order), 2)        AS step_conversion_pct,
    ROUND(100 - 100 * sessions / LAG(sessions) OVER (ORDER BY step_order), 2)  AS step_dropoff_pct
FROM (
    SELECT 1 AS step_order, 'app_open'        AS step, SUM(reached_open)   AS sessions FROM sessions WHERE COALESCE(exp_variant, 'control') = 'control'
    UNION ALL
    SELECT 2, 'job_list_view',   SUM(reached_list)   FROM sessions WHERE COALESCE(exp_variant, 'control') = 'control'
    UNION ALL
    SELECT 3, 'job_detail_view', SUM(reached_detail) FROM sessions WHERE COALESCE(exp_variant, 'control') = 'control'
    UNION ALL
    SELECT 4, 'apply_click',     SUM(reached_click)  FROM sessions WHERE COALESCE(exp_variant, 'control') = 'control'
    UNION ALL
    SELECT 5, 'apply_submit',    SUM(reached_submit) FROM sessions WHERE COALESCE(exp_variant, 'control') = 'control'
) f
ORDER BY step_order;
