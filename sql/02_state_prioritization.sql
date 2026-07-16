-- Client question: where should the company launch first?
-- The score is already calculated transparently in src/generate_data.py.

SELECT
    opportunity_rank,
    state,
    region,
    ROUND(diabetes_population_mn, 2) AS diabetes_population_mn,
    addressable_patients,
    ROUND(opportunity_score, 1) AS opportunity_score,
    launch_wave
FROM state_market
ORDER BY opportunity_rank;

-- Wave 1 captures market burden and commercial readiness, not prevalence alone.
SELECT
    launch_wave,
    COUNT(*) AS states,
    SUM(addressable_patients) AS addressable_patients,
    ROUND(AVG(opportunity_score), 1) AS average_opportunity_score,
    ROUND(100.0 * SUM(addressable_patients) /
        (SELECT SUM(addressable_patients) FROM state_market), 1) AS addressable_share_pct
FROM state_market
GROUP BY launch_wave
ORDER BY launch_wave;

-- Sensitivity: states that are close enough to the Wave 1 threshold to merit
-- additional validation before committing field-force capacity.
WITH threshold AS (
    SELECT MIN(opportunity_score) AS wave_1_cutoff
    FROM state_market
    WHERE launch_wave = 'Wave 1'
)
SELECT s.state, s.opportunity_score, s.launch_wave,
       ROUND(s.opportunity_score - t.wave_1_cutoff, 1) AS points_vs_cutoff
FROM state_market s
CROSS JOIN threshold t
WHERE ABS(s.opportunity_score - t.wave_1_cutoff) <= 5
ORDER BY s.opportunity_score DESC;

