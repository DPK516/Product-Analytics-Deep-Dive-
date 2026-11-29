-- 05_funnel_by_segment.sql : step conversion by device, city tier, language and acquisition source

-- name: funnel_by_segment
SELECT dimension, segment, sessions,
       ROUND(100 * list_n   / sessions, 1)             AS open_to_list_pct,
       ROUND(100 * detail_n / NULLIF(list_n, 0), 1)    AS list_to_detail_pct,
       ROUND(100 * click_n  / NULLIF(detail_n, 0), 1)  AS detail_to_click_pct,
       ROUND(100 * submit_n / NULLIF(click_n, 0), 1)   AS click_to_submit_pct,
       ROUND(100 * submit_n / sessions, 2)             AS session_apply_rate_pct
FROM (
    SELECT 'device_tier' AS dimension, u.device_tier AS segment, COUNT(*) AS sessions,
           SUM(s.reached_list) AS list_n, SUM(s.reached_detail) AS detail_n,
           SUM(s.reached_click) AS click_n, SUM(s.reached_submit) AS submit_n
    FROM sessions s JOIN users u USING (user_id)
    WHERE COALESCE(s.exp_variant, 'control') = 'control'
    GROUP BY u.device_tier
    UNION ALL
    SELECT 'city_tier', u.city_tier, COUNT(*), SUM(s.reached_list), SUM(s.reached_detail),
           SUM(s.reached_click), SUM(s.reached_submit)
    FROM sessions s JOIN users u USING (user_id)
    WHERE COALESCE(s.exp_variant, 'control') = 'control'
    GROUP BY u.city_tier
    UNION ALL
    SELECT 'language', u.language, COUNT(*), SUM(s.reached_list), SUM(s.reached_detail),
           SUM(s.reached_click), SUM(s.reached_submit)
    FROM sessions s JOIN users u USING (user_id)
    WHERE COALESCE(s.exp_variant, 'control') = 'control'
    GROUP BY u.language
    UNION ALL
    SELECT 'acquisition_source', u.acquisition_source, COUNT(*), SUM(s.reached_list), SUM(s.reached_detail),
           SUM(s.reached_click), SUM(s.reached_submit)
    FROM sessions s JOIN users u USING (user_id)
    WHERE COALESCE(s.exp_variant, 'control') = 'control'
    GROUP BY u.acquisition_source
) seg
ORDER BY dimension, session_apply_rate_pct DESC;
