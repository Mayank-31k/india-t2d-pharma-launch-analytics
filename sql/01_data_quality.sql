-- Data quality and reconciliation checks. Every result should return zero rows
-- or a PASS status before the analytical outputs are used.

SELECT 'duplicate_hcp_id' AS check_name, hcp_id, COUNT(*) AS occurrences
FROM hcp_universe
GROUP BY hcp_id
HAVING COUNT(*) > 1;

SELECT 'invalid_state_score' AS check_name, state_code, opportunity_score
FROM state_market
WHERE opportunity_score < 0 OR opportunity_score > 100;

SELECT 'invalid_hcp_score' AS check_name, hcp_id, priority_score
FROM hcp_universe
WHERE priority_score < 0 OR priority_score > 100;

SELECT 'invalid_probability' AS check_name, hcp_id, access_probability
FROM hcp_universe
WHERE access_probability < 0 OR access_probability > 1;

SELECT
    'budget_reconciliation' AS check_name,
    ROUND(SUM(budget_inr), 2) AS actual_budget_inr,
    200000000.00 AS expected_budget_inr,
    CASE WHEN ABS(SUM(budget_inr) - 200000000.00) < 0.01 THEN 'PASS' ELSE 'FAIL' END AS status
FROM budget_allocation;

SELECT
    'wave_1_state_count' AS check_name,
    SUM(CASE WHEN launch_wave = 'Wave 1' THEN 1 ELSE 0 END) AS actual_count,
    8 AS expected_count,
    CASE WHEN SUM(CASE WHEN launch_wave = 'Wave 1' THEN 1 ELSE 0 END) = 8 THEN 'PASS' ELSE 'FAIL' END AS status
FROM state_market;

