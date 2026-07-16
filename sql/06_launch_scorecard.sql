-- Client question: what must be true before the company scales beyond the pilot?

SELECT kpi, definition, month_6_gate, unit, direction
FROM pilot_scorecard
ORDER BY CASE kpi
    WHEN 'Tier A reach' THEN 1
    WHEN 'New writer conversion' THEN 2
    WHEN 'Repeat writer rate' THEN 3
    WHEN 'Institutional access' THEN 4
    WHEN '90-day persistence' THEN 5
    ELSE 6 END;

-- Example scorecard logic. Replace illustrative actuals with monthly CRM,
-- claims and access tracker values during the pilot.
WITH illustrative_actuals(kpi, actual_value) AS (
    VALUES
        ('Tier A reach', 72.0),
        ('New writer conversion', 19.5),
        ('Repeat writer rate', 39.0),
        ('Institutional access', 58.0),
        ('Cost per incremental Rx', 910.0),
        ('90-day persistence', 66.0)
)
SELECT
    p.kpi,
    a.actual_value,
    p.month_6_gate,
    p.unit,
    CASE
        WHEN p.direction = 'Higher is better' AND a.actual_value >= p.month_6_gate THEN 'PASS'
        WHEN p.direction = 'Lower is better' AND a.actual_value <= p.month_6_gate THEN 'PASS'
        ELSE 'WATCH'
    END AS gate_status
FROM pilot_scorecard p
JOIN illustrative_actuals a USING (kpi);

