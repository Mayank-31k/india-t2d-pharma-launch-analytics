-- India T2D launch analytics: SQLite-compatible analytical schema.
-- CSV files in data/processed/ are the portable source of truth. The supplied
-- launch_analytics.db is already populated by src/run_analysis.py.

CREATE TABLE IF NOT EXISTS state_market (
    state_code TEXT PRIMARY KEY,
    state TEXT NOT NULL,
    region TEXT NOT NULL,
    adult_population_mn REAL NOT NULL,
    diabetes_prevalence_pct REAL NOT NULL,
    diagnosed_rate_pct REAL NOT NULL,
    treated_rate_pct REAL NOT NULL,
    addressable_patients INTEGER NOT NULL,
    opportunity_score REAL NOT NULL,
    opportunity_rank INTEGER NOT NULL,
    launch_wave TEXT NOT NULL,
    priority_flag INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS hcp_universe (
    hcp_id TEXT PRIMARY KEY,
    state_code TEXT NOT NULL,
    state TEXT NOT NULL,
    city TEXT NOT NULL,
    specialty TEXT NOT NULL,
    practice_setting TEXT NOT NULL,
    monthly_t2d_patients INTEGER NOT NULL,
    current_class_rx_monthly INTEGER NOT NULL,
    access_probability REAL NOT NULL,
    digital_engagement_score REAL NOT NULL,
    peer_influence_score REAL NOT NULL,
    adoption_propensity REAL NOT NULL,
    priority_score REAL NOT NULL,
    hcp_tier TEXT NOT NULL,
    recommended_channel TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS analog_monthly_rx (
    month TEXT NOT NULL,
    state_code TEXT NOT NULL,
    state TEXT NOT NULL,
    month_index INTEGER NOT NULL,
    field_calls INTEGER NOT NULL,
    digital_touches INTEGER NOT NULL,
    access_pct REAL NOT NULL,
    active_hcps INTEGER NOT NULL,
    competitor_share REAL NOT NULL,
    analog_prescriptions INTEGER NOT NULL,
    PRIMARY KEY (month, state_code)
);

CREATE TABLE IF NOT EXISTS forecast_state_monthly (
    scenario TEXT NOT NULL,
    launch_month INTEGER NOT NULL,
    state_code TEXT NOT NULL,
    state TEXT NOT NULL,
    launch_wave TEXT NOT NULL,
    adoption_rate REAL NOT NULL,
    access_rate REAL NOT NULL,
    persistence_rate REAL NOT NULL,
    monthly_prescriptions INTEGER NOT NULL,
    cumulative_budget_inr REAL NOT NULL,
    PRIMARY KEY (scenario, launch_month, state_code)
);

CREATE TABLE IF NOT EXISTS budget_allocation (
    state_code TEXT NOT NULL,
    state TEXT NOT NULL,
    launch_wave TEXT NOT NULL,
    channel TEXT NOT NULL,
    budget_inr REAL NOT NULL,
    budget_crore REAL NOT NULL,
    expected_incremental_rx INTEGER NOT NULL,
    PRIMARY KEY (state_code, channel)
);

