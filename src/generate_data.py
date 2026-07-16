"""Generate deterministic, portfolio-safe data for the India T2D launch case.

The project intentionally avoids claiming access to proprietary prescription,
HCP, payer, or patient-level data. Public evidence is used only to calibrate the
overall scale and variation; every row used for modelling is synthetic.
"""

from __future__ import annotations

from pathlib import Path
import math
import random

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
REFERENCE = ROOT / "data" / "reference"
SEED = 20260716


STATE_INPUTS = [
    # code, state, region, adult pop mn, diabetes %, diagnosed %, treated %,
    # urban %, specialist, GP, affordability, insurance, digital, access,
    # competition, current monthly class prescriptions
    ("MH", "Maharashtra", "West", 87.0, 12.5, 56, 73, 46, 86, 82, 79, 72, 84, 78, 88, 920000),
    ("TN", "Tamil Nadu", "South", 55.0, 14.4, 60, 77, 52, 91, 84, 77, 69, 83, 81, 86, 710000),
    ("KA", "Karnataka", "South", 48.0, 12.0, 57, 74, 41, 85, 79, 78, 70, 86, 77, 84, 605000),
    ("TG", "Telangana", "South", 27.0, 14.0, 58, 75, 46, 83, 76, 75, 66, 85, 76, 83, 408000),
    ("DL", "Delhi", "North", 15.0, 17.8, 67, 82, 98, 94, 88, 86, 82, 91, 87, 92, 330000),
    ("GJ", "Gujarat", "West", 45.0, 10.5, 52, 71, 43, 76, 78, 76, 66, 79, 73, 80, 470000),
    ("WB", "West Bengal", "East", 70.0, 10.2, 49, 69, 32, 74, 72, 66, 57, 72, 69, 79, 510000),
    ("KL", "Kerala", "South", 25.0, 18.5, 65, 80, 48, 89, 86, 74, 73, 81, 84, 87, 395000),
    ("UP", "Uttar Pradesh", "North", 155.0, 4.8, 36, 61, 24, 48, 58, 51, 41, 58, 49, 63, 540000),
    ("RJ", "Rajasthan", "North", 57.0, 8.1, 43, 65, 25, 60, 66, 61, 48, 66, 58, 69, 335000),
    ("AP", "Andhra Pradesh", "South", 39.0, 13.2, 54, 72, 30, 73, 74, 67, 58, 72, 69, 76, 360000),
    ("PB", "Punjab", "North", 22.0, 12.7, 58, 76, 38, 72, 75, 75, 62, 75, 73, 81, 255000),
    ("HR", "Haryana", "North", 21.0, 12.0, 55, 73, 35, 69, 72, 78, 65, 77, 70, 82, 245000),
    ("MP", "Madhya Pradesh", "Central", 59.0, 7.5, 41, 64, 28, 55, 63, 56, 45, 62, 55, 68, 305000),
    ("BR", "Bihar", "East", 86.0, 6.1, 34, 59, 12, 40, 52, 45, 35, 50, 43, 58, 245000),
    ("OD", "Odisha", "East", 34.0, 7.2, 42, 66, 18, 56, 61, 54, 43, 59, 56, 64, 210000),
]


STATE_CITIES = {
    "MH": ["Mumbai", "Pune", "Nagpur", "Nashik"],
    "TN": ["Chennai", "Coimbatore", "Madurai", "Tiruchirappalli"],
    "KA": ["Bengaluru", "Mysuru", "Mangaluru", "Hubballi"],
    "TG": ["Hyderabad", "Warangal", "Nizamabad"],
    "DL": ["New Delhi", "South Delhi", "Dwarka"],
    "GJ": ["Ahmedabad", "Surat", "Vadodara", "Rajkot"],
    "WB": ["Kolkata", "Howrah", "Siliguri", "Durgapur"],
    "KL": ["Kochi", "Thiruvananthapuram", "Kozhikode", "Thrissur"],
    "UP": ["Lucknow", "Noida", "Kanpur", "Varanasi"],
    "RJ": ["Jaipur", "Jodhpur", "Udaipur", "Kota"],
    "AP": ["Visakhapatnam", "Vijayawada", "Guntur", "Tirupati"],
    "PB": ["Ludhiana", "Amritsar", "Jalandhar", "Patiala"],
    "HR": ["Gurugram", "Faridabad", "Panipat", "Ambala"],
    "MP": ["Indore", "Bhopal", "Jabalpur", "Gwalior"],
    "BR": ["Patna", "Gaya", "Muzaffarpur", "Bhagalpur"],
    "OD": ["Bhubaneswar", "Cuttack", "Rourkela", "Sambalpur"],
}


def minmax(series: pd.Series) -> pd.Series:
    low, high = float(series.min()), float(series.max())
    if math.isclose(low, high):
        return pd.Series(np.ones(len(series)), index=series.index)
    return (series - low) / (high - low)


def build_state_market() -> pd.DataFrame:
    columns = [
        "state_code", "state", "region", "adult_population_mn",
        "diabetes_prevalence_pct", "diagnosed_rate_pct", "treated_rate_pct",
        "urban_share_pct", "specialist_density_index", "gp_density_index",
        "affordability_index", "private_insurance_index", "digital_readiness_index",
        "access_score", "competitor_intensity_index", "current_class_rx_monthly",
    ]
    df = pd.DataFrame(STATE_INPUTS, columns=columns)
    df["diabetes_population_mn"] = df.adult_population_mn * df.diabetes_prevalence_pct / 100
    df["diagnosed_treated_population_mn"] = (
        df.diabetes_population_mn * df.diagnosed_rate_pct / 100 * df.treated_rate_pct / 100
    )
    # Hypothetical product is assumed to be relevant to 42% of diagnosed/treated patients.
    df["addressable_patients"] = (
        df.diagnosed_treated_population_mn * 1_000_000 * 0.42
    ).round().astype(int)

    df["burden_component"] = minmax(np.log1p(df.addressable_patients))
    df["prescriber_component"] = minmax(0.55 * df.specialist_density_index + 0.45 * df.gp_density_index)
    df["access_component"] = minmax(0.55 * df.access_score + 0.25 * df.affordability_index + 0.20 * df.private_insurance_index)
    df["digital_component"] = minmax(df.digital_readiness_index)
    df["competition_headroom_component"] = 1 - minmax(df.competitor_intensity_index)
    df["opportunity_score"] = (
        100 * (
            0.35 * df.burden_component
            + 0.25 * df.prescriber_component
            + 0.20 * df.access_component
            + 0.10 * df.digital_component
            + 0.10 * df.competition_headroom_component
        )
    ).round(1)
    df["opportunity_rank"] = df.opportunity_score.rank(method="first", ascending=False).astype(int)
    df["launch_wave"] = np.where(df.opportunity_rank <= 8, "Wave 1", "Wave 2")
    df["priority_flag"] = df.launch_wave.eq("Wave 1")
    return df.sort_values("opportunity_rank").reset_index(drop=True)


def build_hcps(states: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    random.seed(SEED)
    specialties = ["Diabetologist", "Endocrinologist", "Internal Medicine", "General Physician", "Cardiologist"]
    specialty_probs = [0.12, 0.09, 0.34, 0.38, 0.07]
    specialty_volume = {
        "Diabetologist": 1.55,
        "Endocrinologist": 1.45,
        "Internal Medicine": 1.12,
        "General Physician": 0.82,
        "Cardiologist": 0.72,
    }
    rows = []
    hcp_number = 1
    for state in states.itertuples(index=False):
        count = int(np.clip(24 + state.adult_population_mn * 0.65 + state.specialist_density_index * 0.20, 40, 115))
        cities = STATE_CITIES[state.state_code]
        for _ in range(count):
            specialty = rng.choice(specialties, p=specialty_probs)
            setting = rng.choice(["Private clinic", "Corporate hospital", "Nursing home", "Public hospital"], p=[0.47, 0.24, 0.16, 0.13])
            setting_access = {"Private clinic": 4, "Corporate hospital": 9, "Nursing home": 1, "Public hospital": -8}[setting]
            years = int(np.clip(rng.normal(14, 7), 2, 38))
            volume = int(np.clip(rng.lognormal(mean=4.15, sigma=0.42) * specialty_volume[specialty], 25, 420))
            current_rx = int(np.clip(volume * rng.uniform(0.18, 0.52), 6, 175))
            access = float(np.clip((state.access_score + setting_access + rng.normal(0, 9)) / 100, 0.12, 0.98))
            digital = float(np.clip((state.digital_readiness_index + rng.normal(0, 15)) / 100, 0.05, 1.0))
            influence = float(np.clip((18 + years * 1.6 + (specialty in ["Diabetologist", "Endocrinologist"]) * 18 + rng.normal(0, 12)) / 100, 0.02, 1.0))
            adoption = float(np.clip(0.18 + 0.25 * digital + 0.25 * access + 0.16 * influence + rng.normal(0, 0.10), 0.05, 0.96))
            rows.append({
                "hcp_id": f"HCP{hcp_number:04d}",
                "state_code": state.state_code,
                "state": state.state,
                "city": random.choice(cities),
                "specialty": specialty,
                "practice_setting": setting,
                "years_in_practice": years,
                "monthly_t2d_patients": volume,
                "current_class_rx_monthly": current_rx,
                "access_probability": round(access, 4),
                "digital_engagement_score": round(digital * 100, 1),
                "peer_influence_score": round(influence * 100, 1),
                "adoption_propensity": round(adoption, 4),
            })
            hcp_number += 1
    df = pd.DataFrame(rows)
    components = {
        "patient_volume": minmax(df.monthly_t2d_patients),
        "class_rx": minmax(df.current_class_rx_monthly),
        "access": df.access_probability,
        "digital": df.digital_engagement_score / 100,
        "influence": df.peer_influence_score / 100,
        "adoption": df.adoption_propensity,
    }
    df["priority_score"] = (
        100 * (
            0.27 * components["patient_volume"]
            + 0.18 * components["class_rx"]
            + 0.16 * components["access"]
            + 0.10 * components["digital"]
            + 0.14 * components["influence"]
            + 0.15 * components["adoption"]
        )
    ).round(1)
    q85, q50 = df.priority_score.quantile([0.85, 0.50])
    df["hcp_tier"] = np.select(
        [df.priority_score >= q85, df.priority_score >= q50],
        ["Tier A", "Tier B"],
        default="Tier C",
    )
    df["recommended_channel"] = np.select(
        [
            df.hcp_tier.eq("Tier A"),
            df.digital_engagement_score.ge(70),
            df.practice_setting.eq("Public hospital"),
        ],
        ["Hybrid field + medical", "Digital-first + field", "Institutional access"],
        default="Scaled digital",
    )
    return df.sort_values(["hcp_tier", "priority_score"], ascending=[True, False]).reset_index(drop=True)


def build_analog_monthly(states: pd.DataFrame, hcps: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(SEED + 1)
    months = pd.date_range("2022-01-01", "2024-12-01", freq="MS")
    counts = hcps.groupby("state_code").size().to_dict()
    rows = []
    for state in states.itertuples(index=False):
        for idx, month in enumerate(months, 1):
            seasonal = 1 + 0.035 * math.sin(2 * math.pi * month.month / 12) + (0.025 if month.month in [1, 2, 11] else 0)
            field_calls = int((counts[state.state_code] * 4.2 + state.opportunity_score * 2.4) * (0.90 + 0.018 * idx) + rng.normal(0, 25))
            digital_touches = int((counts[state.state_code] * 7.5 + state.digital_readiness_index * 3.8) * (0.92 + 0.020 * idx) + rng.normal(0, 45))
            access_pct = float(np.clip((state.access_score - 9 + idx * 0.28 + rng.normal(0, 1.4)) / 100, 0.28, 0.94))
            active_hcps = int(np.clip(counts[state.state_code] * (0.60 + idx * 0.008 + rng.normal(0, 0.015)), 15, counts[state.state_code]))
            competitor_share = float(np.clip((state.competitor_intensity_index + 4 - idx * 0.12 + rng.normal(0, 1.2)) / 100, 0.45, 0.96))
            trend = 0.76 + idx * 0.0105
            signal = (
                state.current_class_rx_monthly * 0.105 * trend * seasonal
                + field_calls * 7.8
                + digital_touches * 2.2
                + active_hcps * 120
                + access_pct * 23500
                - competitor_share * 14500
            )
            prescriptions = int(max(1000, signal * rng.normal(1.0, 0.035)))
            rows.append({
                "month": month.strftime("%Y-%m-%d"),
                "state_code": state.state_code,
                "state": state.state,
                "month_index": idx,
                "field_calls": max(0, field_calls),
                "digital_touches": max(0, digital_touches),
                "access_pct": round(access_pct, 4),
                "active_hcps": active_hcps,
                "competitor_share": round(competitor_share, 4),
                "analog_prescriptions": prescriptions,
            })
    return pd.DataFrame(rows)


def build_budget(states: pd.DataFrame) -> pd.DataFrame:
    total_budget = 200_000_000  # INR 20 crore
    channel_mix = {
        "Field force": 0.35,
        "Medical education / KOL": 0.20,
        "Digital HCP engagement": 0.18,
        "Institutional access": 0.15,
        "Patient support": 0.08,
        "Analytics and measurement": 0.04,
    }
    wave_weights = np.where(states.launch_wave.eq("Wave 1"), states.opportunity_score * 1.8, states.opportunity_score * 0.40)
    state_share = wave_weights / wave_weights.sum()
    rows = []
    for state, share in zip(states.itertuples(index=False), state_share):
        for channel, channel_share in channel_mix.items():
            amount = total_budget * float(share) * channel_share
            response_multiplier = {
                "Field force": 1.00,
                "Medical education / KOL": 0.78,
                "Digital HCP engagement": 1.20,
                "Institutional access": 0.88,
                "Patient support": 0.62,
                "Analytics and measurement": 0.20,
            }[channel]
            incremental = amount / 1000 * response_multiplier * (0.38 + state.opportunity_score / 115)
            rows.append({
                "state_code": state.state_code,
                "state": state.state,
                "launch_wave": state.launch_wave,
                "channel": channel,
                "budget_inr": round(amount, 2),
                "budget_crore": round(amount / 10_000_000, 4),
                "expected_incremental_rx": int(incremental),
            })
    result = pd.DataFrame(rows)
    # Remove any paise-level drift introduced by row rounding so the allocation
    # reconciles exactly to the INR 20 crore constraint.
    difference = total_budget - result.budget_inr.sum()
    result.loc[result.index[-1], "budget_inr"] = round(result.loc[result.index[-1], "budget_inr"] + difference, 2)
    result["budget_crore"] = (result.budget_inr / 10_000_000).round(4)
    return result


def build_forecast(states: pd.DataFrame, budget: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    assumptions = pd.DataFrame([
        {"scenario": "Conservative", "peak_adoption_pct": 1.2, "month_12_access_pct": 45, "persistence_pct": 62, "ramp_speed": 0.34},
        {"scenario": "Base", "peak_adoption_pct": 2.0, "month_12_access_pct": 60, "persistence_pct": 72, "ramp_speed": 0.38},
        {"scenario": "Upside", "peak_adoption_pct": 3.2, "month_12_access_pct": 72, "persistence_pct": 80, "ramp_speed": 0.43},
    ])
    state_budget = budget.groupby("state_code", as_index=False).budget_inr.sum().set_index("state_code").budget_inr
    rows = []
    for scenario in assumptions.itertuples(index=False):
        for state in states.itertuples(index=False):
            start_month = 1 if state.launch_wave == "Wave 1" else 10
            for month in range(1, 19):
                elapsed = month - start_month + 1
                if elapsed <= 0:
                    adoption = access = prescriptions = 0.0
                else:
                    logistic = 1 / (1 + math.exp(-scenario.ramp_speed * (elapsed - 7)))
                    adoption = (scenario.peak_adoption_pct / 100) * logistic
                    access = min(scenario.month_12_access_pct / 100, (scenario.month_12_access_pct / 100) * elapsed / 12)
                    prescriptions = state.addressable_patients * adoption * access * (scenario.persistence_pct / 100)
                    prescriptions *= 0.85 + 0.30 * (state.opportunity_score / 100)
                rows.append({
                    "scenario": scenario.scenario,
                    "launch_month": month,
                    "state_code": state.state_code,
                    "state": state.state,
                    "launch_wave": state.launch_wave,
                    "adoption_rate": round(adoption, 6),
                    "access_rate": round(access, 6),
                    "persistence_rate": scenario.persistence_pct / 100,
                    "monthly_prescriptions": int(round(prescriptions)),
                    "cumulative_budget_inr": round(float(state_budget[state.state_code]) * min(month, 12) / 12, 2),
                })
    detail = pd.DataFrame(rows)
    summary = (
        detail.groupby(["scenario", "launch_month"], as_index=False)
        .agg(monthly_prescriptions=("monthly_prescriptions", "sum"), active_states=("state_code", lambda x: int((detail.loc[x.index, "monthly_prescriptions"] > 0).sum())))
    )
    summary["cumulative_prescriptions"] = summary.groupby("scenario").monthly_prescriptions.cumsum()
    return detail, summary


def build_scorecard() -> pd.DataFrame:
    return pd.DataFrame([
        {"kpi": "Tier A reach", "definition": "% of Tier A HCPs with 2+ meaningful engagements", "month_6_gate": 70, "unit": "%", "direction": "Higher is better"},
        {"kpi": "New writer conversion", "definition": "% of reached target HCPs writing at least once", "month_6_gate": 18, "unit": "%", "direction": "Higher is better"},
        {"kpi": "Repeat writer rate", "definition": "% of new writers prescribing again within 60 days", "month_6_gate": 42, "unit": "%", "direction": "Higher is better"},
        {"kpi": "Institutional access", "definition": "% of priority institutions with formulary / procurement access", "month_6_gate": 55, "unit": "%", "direction": "Higher is better"},
        {"kpi": "Cost per incremental Rx", "definition": "Launch investment divided by modelled incremental prescriptions", "month_6_gate": 950, "unit": "INR", "direction": "Lower is better"},
        {"kpi": "90-day persistence", "definition": "% of initiated patients with an Rx at day 90 proxy", "month_6_gate": 68, "unit": "%", "direction": "Higher is better"},
    ])


def write_dictionary(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    definitions = {
        "state_market": "Synthetic state-level market, access and prioritization table.",
        "hcp_universe": "Synthetic anonymized HCP universe for segmentation and targeting.",
        "analog_monthly_rx": "Synthetic analog-launch monthly panel for time-based model evaluation.",
        "budget_allocation": "INR 20 crore allocation by state and channel.",
        "forecast_state_monthly": "Scenario forecast by state and launch month.",
        "forecast_summary": "National scenario roll-up by launch month.",
        "scenario_assumptions": "Editable forecast assumptions.",
        "pilot_scorecard": "Pilot KPI definitions and scale-up gates.",
    }
    column_notes = {
        "adult_population_mn": "Synthetic adult population proxy, millions.",
        "diabetes_prevalence_pct": "Synthetic state prevalence proxy calibrated to published interstate variation; not an official estimate.",
        "addressable_patients": "Diagnosed-treated population multiplied by hypothetical 42% clinical eligibility.",
        "opportunity_score": "Weighted 0-100 score: burden 35%, prescriber 25%, access 20%, digital 10%, competition headroom 10%.",
        "priority_score": "Weighted 0-100 HCP score using volume, current class Rx, access, digital, influence and adoption propensity.",
        "analog_prescriptions": "Synthetic prescriptions for a comparable launch; model-training target only.",
        "expected_incremental_rx": "Illustrative response estimate, not causal lift.",
        "monthly_prescriptions": "Scenario-based 30-day prescription equivalents.",
        "cumulative_budget_inr": "Planned cumulative spend through the launch month.",
    }
    rows = []
    for table_name, frame in tables.items():
        for col in frame.columns:
            dtype = str(frame[col].dtype)
            rows.append({
                "table": table_name,
                "table_definition": definitions.get(table_name, "Analytical output table."),
                "column": col,
                "data_type": dtype,
                "definition": column_notes.get(col, col.replace("_", " ").capitalize()),
                "unit_or_domain": "See README / values",
                "source_class": "Synthetic / modelled",
                "pii_flag": "No",
            })
    dictionary = pd.DataFrame(rows)
    dictionary.to_csv(REFERENCE / "data_dictionary.csv", index=False)
    return dictionary


def write_source_register() -> None:
    pd.DataFrame([
        {"source": "ZS Decision Analytics Associate campus JD", "url": "Local uploaded file: DDA JD.pdf", "used_for": "Role skills and portfolio alignment", "accessed": "2026-07-16"},
        {"source": "ZS - About", "url": "https://www.zs.com/about/offices", "used_for": "Client impact, data/science/technology positioning", "accessed": "2026-07-16"},
        {"source": "IDF Diabetes Atlas - India", "url": "https://diabetesatlas.org/data-by-location/country/india/", "used_for": "National burden context: 89.8m adults in 2024 and 156.7m projected in 2050", "accessed": "2026-07-16"},
        {"source": "ICMR-INDIAB-17 (PubMed 37301218)", "url": "https://pubmed.ncbi.nlm.nih.gov/37301218/", "used_for": "11.4% national diabetes prevalence and interstate variation context", "accessed": "2026-07-16"},
        {"source": "CDSCO New Drugs and Clinical Trials Rules", "url": "https://cdsco.gov.in/opencms/opencms/en/Acts-and-rules/New-Drugs/", "used_for": "Regulatory risk framework", "accessed": "2026-07-16"},
        {"source": "NPPA DPCO overview", "url": "https://www.nppaindia.nic.in/proactivedisclosure", "used_for": "India price-control and NLEM risk context", "accessed": "2026-07-16"},
        {"source": "Microsoft Power BI Projects", "url": "https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview", "used_for": "PBIP handoff structure and PBIX conversion limitation", "accessed": "2026-07-16"},
    ]).to_csv(REFERENCE / "source_register.csv", index=False)


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    REFERENCE.mkdir(parents=True, exist_ok=True)
    states = build_state_market()
    hcps = build_hcps(states)
    analog = build_analog_monthly(states, hcps)
    budget = build_budget(states)
    forecast_detail, forecast_summary = build_forecast(states, budget)
    assumptions = pd.DataFrame([
        {"scenario": "Conservative", "peak_adoption_pct": 1.2, "month_12_access_pct": 45, "persistence_pct": 62, "ramp_speed": 0.34},
        {"scenario": "Base", "peak_adoption_pct": 2.0, "month_12_access_pct": 60, "persistence_pct": 72, "ramp_speed": 0.38},
        {"scenario": "Upside", "peak_adoption_pct": 3.2, "month_12_access_pct": 72, "persistence_pct": 80, "ramp_speed": 0.43},
    ])
    scorecard = build_scorecard()

    tables = {
        "state_market": states,
        "hcp_universe": hcps,
        "analog_monthly_rx": analog,
        "budget_allocation": budget,
        "forecast_state_monthly": forecast_detail,
        "forecast_summary": forecast_summary,
        "scenario_assumptions": assumptions,
        "pilot_scorecard": scorecard,
    }
    for name, frame in tables.items():
        frame.to_csv(DATA / f"{name}.csv", index=False)
    write_dictionary(tables)
    write_source_register()
    print(f"Generated {len(tables)} analytical tables; HCP rows={len(hcps):,}; analog rows={len(analog):,}.")


if __name__ == "__main__":
    main()
