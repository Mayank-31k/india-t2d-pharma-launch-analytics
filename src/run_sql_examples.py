"""Execute decision SQL against the packaged SQLite database and export key results."""

from pathlib import Path
import sqlite3
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "launch_analytics.db"
OUT = ROOT / "sql" / "results"
OUT.mkdir(parents=True, exist_ok=True)

QUERIES = {
    "state_priority.csv": """
        SELECT opportunity_rank, state, region, addressable_patients,
               ROUND(opportunity_score, 1) AS opportunity_score, launch_wave
        FROM state_market
        ORDER BY opportunity_rank;
    """,
    "hcp_tier_summary.csv": """
        SELECT hcp_tier, COUNT(*) AS hcp_count,
               ROUND(AVG(priority_score), 1) AS avg_priority_score,
               SUM(monthly_t2d_patients) AS monthly_t2d_patients
        FROM hcp_universe
        GROUP BY hcp_tier
        ORDER BY hcp_tier;
    """,
    "forecast_scenarios.csv": """
        SELECT scenario, SUM(monthly_prescriptions) AS year_1_prescriptions,
               ROUND(MAX(cumulative_budget_inr) / 10000000.0, 2) AS displayed_cumulative_budget_crore
        FROM forecast_state_monthly
        WHERE launch_month <= 12
        GROUP BY scenario
        ORDER BY CASE scenario WHEN 'Conservative' THEN 1 WHEN 'Base' THEN 2 ELSE 3 END;
    """,
    "budget_channels.csv": """
        SELECT channel, ROUND(SUM(budget_inr) / 10000000.0, 2) AS budget_crore,
               SUM(expected_incremental_rx) AS expected_incremental_rx,
               ROUND(SUM(budget_inr) / NULLIF(SUM(expected_incremental_rx), 0), 0) AS inr_per_incremental_rx
        FROM budget_allocation
        GROUP BY channel
        ORDER BY SUM(budget_inr) DESC;
    """,
    "launch_scorecard.csv": """
        SELECT kpi, definition, month_6_gate, unit, direction
        FROM pilot_scorecard;
    """,
}


def main():
    with sqlite3.connect(DB) as conn:
        for filename, query in QUERIES.items():
            pd.read_sql_query(query, conn).to_csv(OUT / filename, index=False)
    print(f"Exported {len(QUERIES)} SQL review tables to {OUT}")


if __name__ == "__main__":
    main()
