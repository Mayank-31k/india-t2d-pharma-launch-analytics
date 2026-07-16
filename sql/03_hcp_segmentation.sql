-- Client question: which prescribers should receive high-touch engagement?

SELECT
    hcp_tier,
    COUNT(*) AS hcp_count,
    SUM(monthly_t2d_patients) AS monthly_t2d_patients,
    SUM(current_class_rx_monthly) AS current_class_rx,
    ROUND(AVG(priority_score), 1) AS mean_priority_score,
    ROUND(AVG(access_probability) * 100, 1) AS mean_access_pct
FROM hcp_universe
GROUP BY hcp_tier
ORDER BY CASE hcp_tier WHEN 'Tier A' THEN 1 WHEN 'Tier B' THEN 2 ELSE 3 END;

-- High-priority HCP list for Wave 1, deliberately anonymized.
SELECT
    h.hcp_id,
    h.state,
    h.city,
    h.specialty,
    h.practice_setting,
    h.monthly_t2d_patients,
    h.priority_score,
    h.hcp_tier,
    h.recommended_channel
FROM hcp_universe h
JOIN state_market s ON s.state_code = h.state_code
WHERE s.launch_wave = 'Wave 1'
  AND h.hcp_tier IN ('Tier A', 'Tier B')
ORDER BY h.priority_score DESC
LIMIT 100;

-- Coverage design by state and channel.
SELECT
    h.state,
    h.recommended_channel,
    COUNT(*) AS target_hcps,
    ROUND(AVG(h.priority_score), 1) AS mean_priority_score
FROM hcp_universe h
JOIN state_market s ON s.state_code = h.state_code
WHERE s.launch_wave = 'Wave 1'
  AND h.hcp_tier IN ('Tier A', 'Tier B')
GROUP BY h.state, h.recommended_channel
ORDER BY h.state, target_hcps DESC;

