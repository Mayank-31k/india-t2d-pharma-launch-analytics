"""Run scoring summaries, time-based model evaluation and database build."""

from __future__ import annotations

from pathlib import Path
import json
import sqlite3

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
MODELS = ROOT / "models"
SQL_RESULTS = ROOT / "sql" / "results"

FEATURES = [
    "state_code", "month_index", "field_calls", "digital_touches",
    "access_pct", "active_hcps", "competitor_share",
]
TARGET = "analog_prescriptions"


def make_encoder() -> OneHotEncoder:
    try:
        return OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    except TypeError:  # scikit-learn < 1.2
        return OneHotEncoder(handle_unknown="ignore", sparse=False)


def model_registry() -> dict[str, Pipeline]:
    numeric = [c for c in FEATURES if c != "state_code"]
    transformer_scaled = ColumnTransformer([
        ("state", make_encoder(), ["state_code"]),
        ("numeric", StandardScaler(), numeric),
    ])
    transformer_tree = ColumnTransformer([
        ("state", make_encoder(), ["state_code"]),
        ("numeric", "passthrough", numeric),
    ])
    return {
        "Ridge regression": Pipeline([
            ("features", transformer_scaled),
            ("model", Ridge(alpha=8.0)),
        ]),
        "Random forest": Pipeline([
            ("features", transformer_tree),
            ("model", RandomForestRegressor(
                n_estimators=350,
                min_samples_leaf=3,
                max_features=0.80,
                random_state=20260716,
                n_jobs=-1,
            )),
        ]),
        "Gradient boosting": Pipeline([
            ("features", transformer_tree),
            ("model", GradientBoostingRegressor(
                n_estimators=180,
                learning_rate=0.035,
                max_depth=3,
                loss="huber",
                random_state=20260716,
            )),
        ]),
    }


def metric_row(model: str, actual: np.ndarray, predicted: np.ndarray, fold: str) -> dict:
    error = actual - predicted
    nonzero = np.maximum(np.abs(actual), 1)
    return {
        "model": model,
        "fold": fold,
        "observations": len(actual),
        "mae": mean_absolute_error(actual, predicted),
        "rmse": mean_squared_error(actual, predicted) ** 0.5,
        "mape": np.mean(np.abs(error) / nonzero),
        "wmape": np.sum(np.abs(error)) / np.sum(np.abs(actual)),
        "r2": r2_score(actual, predicted),
    }


def backtest_models(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    panel = panel.sort_values(["month", "state_code"]).copy()
    panel["month"] = pd.to_datetime(panel.month)
    folds = [
        ("2023 H2", pd.Timestamp("2023-07-01"), pd.Timestamp("2023-12-01")),
        ("2024 H1", pd.Timestamp("2024-01-01"), pd.Timestamp("2024-06-01")),
        ("2024 H2", pd.Timestamp("2024-07-01"), pd.Timestamp("2024-12-01")),
    ]
    metrics, predictions = [], []
    for fold_name, start, end in folds:
        train = panel[panel.month < start]
        test = panel[(panel.month >= start) & (panel.month <= end)].copy()

        # Rolling one-step naive baseline uses the immediately prior actual month by state.
        lookup = panel.set_index(["state_code", "month"])[TARGET]
        naive = []
        for row in test.itertuples(index=False):
            previous_month = row.month - pd.offsets.MonthBegin(1)
            naive.append(float(lookup.loc[(row.state_code, previous_month)]))
        naive = np.asarray(naive)
        actual = test[TARGET].to_numpy(dtype=float)
        metrics.append(metric_row("Naive prior month", actual, naive, fold_name))
        for idx, pred in zip(test.index, naive):
            predictions.append({"model": "Naive prior month", "fold": fold_name, "row_index": int(idx), "predicted": pred})

        for name, model in model_registry().items():
            model.fit(train[FEATURES], train[TARGET])
            pred = model.predict(test[FEATURES])
            metrics.append(metric_row(name, actual, pred, fold_name))
            for idx, value in zip(test.index, pred):
                predictions.append({"model": name, "fold": fold_name, "row_index": int(idx), "predicted": float(value)})

    metrics_df = pd.DataFrame(metrics)
    predictions_df = pd.DataFrame(predictions).merge(
        panel.reset_index().rename(columns={"index": "row_index"})[["row_index", "month", "state_code", "state", TARGET]],
        on="row_index",
        how="left",
    )
    overall_rows = []
    for model_name, group in predictions_df.groupby("model"):
        overall_rows.append(metric_row(
            model_name,
            group[TARGET].to_numpy(dtype=float),
            group.predicted.to_numpy(dtype=float),
            "All rolling folds",
        ))
    overall = pd.DataFrame(overall_rows).sort_values("wmape").reset_index(drop=True)

    # Fit the best tree model to all history for interpretable feature importance.
    forest = model_registry()["Random forest"]
    forest.fit(panel[FEATURES], panel[TARGET])
    transformed_names = forest.named_steps["features"].get_feature_names_out()
    importance = pd.DataFrame({
        "feature": [name.replace("state__", "").replace("numeric__", "") for name in transformed_names],
        "importance": forest.named_steps["model"].feature_importances_,
    }).sort_values("importance", ascending=False)
    return metrics_df, overall, predictions_df, importance


def build_summaries(states: pd.DataFrame, hcps: pd.DataFrame, budget: pd.DataFrame, forecast: pd.DataFrame) -> dict[str, pd.DataFrame]:
    hcp_segments = (
        hcps.groupby(["hcp_tier", "recommended_channel"], as_index=False)
        .agg(
            hcp_count=("hcp_id", "nunique"),
            monthly_t2d_patients=("monthly_t2d_patients", "sum"),
            current_class_rx=("current_class_rx_monthly", "sum"),
            mean_priority_score=("priority_score", "mean"),
        )
    )
    state_hcp = (
        hcps.groupby(["state_code", "state", "hcp_tier"], as_index=False)
        .agg(hcp_count=("hcp_id", "nunique"), current_class_rx=("current_class_rx_monthly", "sum"))
    )
    channel_budget = (
        budget.groupby("channel", as_index=False)
        .agg(budget_inr=("budget_inr", "sum"), expected_incremental_rx=("expected_incremental_rx", "sum"))
    )
    channel_budget["budget_share"] = channel_budget.budget_inr / channel_budget.budget_inr.sum()
    channel_budget["cost_per_incremental_rx"] = channel_budget.budget_inr / channel_budget.expected_incremental_rx

    base_y1 = forecast[(forecast.scenario == "Base") & (forecast.launch_month <= 12)]
    base_state = (
        base_y1.groupby(["state_code", "state", "launch_wave"], as_index=False)
        .agg(year_1_prescriptions=("monthly_prescriptions", "sum"))
    )
    state_summary = states.merge(base_state, on=["state_code", "state", "launch_wave"], how="left")
    return {
        "hcp_segment_summary": hcp_segments,
        "state_hcp_summary": state_hcp,
        "channel_budget_summary": channel_budget,
        "state_decision_summary": state_summary,
    }


def build_database(tables: dict[str, pd.DataFrame]) -> Path:
    db_path = DATA / "launch_analytics.db"
    with sqlite3.connect(db_path) as conn:
        for name, frame in tables.items():
            clean = frame.copy()
            for col in clean.columns:
                if pd.api.types.is_bool_dtype(clean[col]):
                    clean[col] = clean[col].astype(int)
            clean.to_sql(name, conn, if_exists="replace", index=False)
        conn.executescript("""
            CREATE INDEX IF NOT EXISTS idx_hcp_state_tier ON hcp_universe(state_code, hcp_tier);
            CREATE INDEX IF NOT EXISTS idx_analog_month_state ON analog_monthly_rx(month, state_code);
            CREATE INDEX IF NOT EXISTS idx_forecast_scenario_month ON forecast_state_monthly(scenario, launch_month);
            CREATE INDEX IF NOT EXISTS idx_budget_state_channel ON budget_allocation(state_code, channel);
            CREATE VIEW IF NOT EXISTS vw_wave1_hcps AS
            SELECT h.* FROM hcp_universe h
            JOIN state_market s ON s.state_code = h.state_code
            WHERE s.launch_wave = 'Wave 1' AND h.hcp_tier IN ('Tier A', 'Tier B');
        """)
    return db_path


def main() -> None:
    MODELS.mkdir(parents=True, exist_ok=True)
    SQL_RESULTS.mkdir(parents=True, exist_ok=True)
    states = pd.read_csv(DATA / "state_market.csv")
    hcps = pd.read_csv(DATA / "hcp_universe.csv")
    analog = pd.read_csv(DATA / "analog_monthly_rx.csv")
    budget = pd.read_csv(DATA / "budget_allocation.csv")
    forecast = pd.read_csv(DATA / "forecast_state_monthly.csv")

    fold_metrics, overall, predictions, importance = backtest_models(analog)
    fold_metrics.to_csv(MODELS / "backtest_metrics_by_fold.csv", index=False)
    overall.to_csv(MODELS / "model_evaluation.csv", index=False)
    predictions.to_csv(MODELS / "backtest_predictions.csv", index=False)
    importance.to_csv(MODELS / "feature_importance.csv", index=False)

    summaries = build_summaries(states, hcps, budget, forecast)
    for name, frame in summaries.items():
        frame.to_csv(DATA / f"{name}.csv", index=False)

    all_tables = {
        "state_market": states,
        "hcp_universe": hcps,
        "analog_monthly_rx": analog,
        "budget_allocation": budget,
        "forecast_state_monthly": forecast,
        "forecast_summary": pd.read_csv(DATA / "forecast_summary.csv"),
        "scenario_assumptions": pd.read_csv(DATA / "scenario_assumptions.csv"),
        "pilot_scorecard": pd.read_csv(DATA / "pilot_scorecard.csv"),
        "model_evaluation": overall,
        **summaries,
    }
    db_path = build_database(all_tables)

    first_wave = states.loc[states.launch_wave.eq("Wave 1")].sort_values("opportunity_rank")
    tier_counts = hcps.hcp_tier.value_counts()
    scenario_totals = (
        forecast[forecast.launch_month <= 12]
        .groupby("scenario").monthly_prescriptions.sum()
        .astype(int)
        .to_dict()
    )
    summary = {
        "first_wave_states": first_wave.state.tolist(),
        "first_wave_addressable_patients": int(first_wave.addressable_patients.sum()),
        "tier_a_hcps": int(tier_counts.get("Tier A", 0)),
        "tier_b_hcps": int(tier_counts.get("Tier B", 0)),
        "base_year_1_prescriptions": int(scenario_totals["Base"]),
        "scenario_year_1_prescriptions": scenario_totals,
        "marketing_budget_inr": float(budget.budget_inr.sum()),
        "best_analog_model": overall.iloc[0].model,
        "best_analog_wmape": float(overall.iloc[0].wmape),
        "database": str(db_path.relative_to(ROOT)),
    }
    (MODELS / "analysis_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
