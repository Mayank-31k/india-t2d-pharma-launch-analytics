-- Client question: how should the INR 20 crore launch budget be allocated?

SELECT
    channel,
    ROUND(SUM(budget_inr) / 10000000.0, 2) AS budget_crore,
    ROUND(100.0 * SUM(budget_inr) / (SELECT SUM(budget_inr) FROM budget_allocation), 1) AS budget_share_pct,
    SUM(expected_incremental_rx) AS expected_incremental_rx,
    ROUND(SUM(budget_inr) / NULLIF(SUM(expected_incremental_rx), 0), 0) AS cost_per_incremental_rx_inr
FROM budget_allocation
GROUP BY channel
ORDER BY budget_crore DESC;

SELECT
    state,
    launch_wave,
    ROUND(SUM(budget_inr) / 10000000.0, 2) AS budget_crore,
    SUM(expected_incremental_rx) AS expected_incremental_rx,
    ROUND(SUM(budget_inr) / NULLIF(SUM(expected_incremental_rx), 0), 0) AS cost_per_incremental_rx_inr
FROM budget_allocation
GROUP BY state, launch_wave
ORDER BY budget_crore DESC;

-- Reallocation candidates: channels above portfolio-average cost per Rx.
WITH channel_efficiency AS (
    SELECT channel,
           SUM(budget_inr) AS budget_inr,
           SUM(expected_incremental_rx) AS incremental_rx,
           SUM(budget_inr) / NULLIF(SUM(expected_incremental_rx), 0) AS cpi
    FROM budget_allocation
    GROUP BY channel
), portfolio AS (
    SELECT SUM(budget_inr) / NULLIF(SUM(incremental_rx), 0) AS portfolio_cpi
    FROM channel_efficiency
)
SELECT c.channel, ROUND(c.cpi, 0) AS channel_cpi_inr,
       ROUND(p.portfolio_cpi, 0) AS portfolio_cpi_inr,
       CASE WHEN c.cpi > p.portfolio_cpi THEN 'Review / test-and-learn' ELSE 'Protect / scale' END AS action
FROM channel_efficiency c
CROSS JOIN portfolio p
ORDER BY c.cpi;

