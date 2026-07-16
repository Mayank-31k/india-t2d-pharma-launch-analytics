-- Client question: what is the prescription range, and what drives it?

SELECT
    scenario,
    SUM(CASE WHEN launch_month <= 12 THEN monthly_prescriptions ELSE 0 END) AS year_1_prescriptions,
    SUM(monthly_prescriptions) AS month_18_cumulative_prescriptions,
    MAX(CASE WHEN launch_month = 12 THEN monthly_prescriptions END) AS month_12_run_rate
FROM forecast_summary
GROUP BY scenario
ORDER BY CASE scenario WHEN 'Conservative' THEN 1 WHEN 'Base' THEN 2 ELSE 3 END;

-- Base case contribution by state.
SELECT
    state,
    launch_wave,
    SUM(monthly_prescriptions) AS year_1_prescriptions,
    ROUND(100.0 * SUM(monthly_prescriptions) /
        (SELECT SUM(monthly_prescriptions)
         FROM forecast_state_monthly
         WHERE scenario = 'Base' AND launch_month <= 12), 1) AS share_pct
FROM forecast_state_monthly
WHERE scenario = 'Base' AND launch_month <= 12
GROUP BY state, launch_wave
ORDER BY year_1_prescriptions DESC;

-- Monthly base-case path for Power BI.
SELECT
    launch_month,
    SUM(monthly_prescriptions) AS monthly_prescriptions,
    SUM(SUM(monthly_prescriptions)) OVER (ORDER BY launch_month) AS cumulative_prescriptions
FROM forecast_state_monthly
WHERE scenario = 'Base'
GROUP BY launch_month
ORDER BY launch_month;

