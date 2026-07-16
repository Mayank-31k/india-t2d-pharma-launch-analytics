# Power BI build guide

This folder contains a Power BI Project (`India_T2D_Launch.pbip`), a generated semantic model, reusable DAX, Power Query M, a report theme and three pixel-perfect page previews.

## Open and refresh

1. Install a current version of Power BI Desktop and enable the Power BI Project save format if it is still shown as a preview feature.
2. Open `India_T2D_Launch.pbip`.
3. In **Transform data**, edit the `RepoRoot` parameter so it points to the repository root on your computer and ends with a slash.
4. Refresh the seven imported tables.
5. Import `theme.json` from **View > Themes > Browse for themes**.
6. Add the measures in `measures.dax` to a dedicated Measures table.

If Desktop does not accept the generated semantic model on your installed version, create a blank PBIX and load the query blocks in `power_query_m/LoadAllTables.m`. The table and measure names match the visual specification below.

## Page 1 — Executive overview

Headline: **Where to launch, whom to activate, and what the first year could deliver**

- KPI cards: `Wave 1 States`, `Wave 1 Addressable Patients`, `Tier A + B HCPs`, `Base Year 1 Rx`.
- Horizontal bar: State Market[state] by State Market[opportunity_score], filtered to Wave 1.
- Line: Forecast[launch_month] by `Cumulative Rx`, legend Forecast[scenario].
- Decision callout: launch an eight-state pilot and scale only after KPI gates.

Reference: `screenshots/01_executive_overview.png`.

## Page 2 — Geography & HCP prioritisation

Headline: **Transparent scoring narrows a broad market into a field-executable target list**

- Column chart: State Market[state] by State Market[opportunity_score], filtered to Wave 1.
- Donut: HCP Universe[hcp_tier] by HCP count.
- Horizontal bar: HCP Universe[specialty] by `Tier A + B HCPs`.
- Table: state, target HCP count, mean priority score and average monthly T2D patients.
- Slicers: region, state, specialty, practice setting and HCP tier.

Reference: `screenshots/02_geography_hcp.png`.

## Page 3 — Forecast, budget & risk

Headline: **The plan keeps uncertainty visible and ties budget release to measurable evidence**

- Line: Forecast[launch_month] by `Selected Scenario Rx`, legend Forecast[scenario].
- Horizontal bar: Budget[channel] by `Total Budget Crore`.
- Horizontal bar: Model Evaluation[model] by Model Evaluation[wmape], sorted ascending.
- Table: Pilot Scorecard[kpi], [month_6_gate], [unit], [direction].
- Slicers: scenario, launch wave and state.

Reference: `screenshots/03_forecast_budget_risk.png`.

## Create the `.pbix`

After refresh and visual QA, use **File > Save As > Power BI file (.pbix)**. Microsoft documents that conversion between PBIP and PBIX is performed in Power BI Desktop, so the repository supplies the editable project source instead of a renamed or counterfeit `.pbix` file.

## Portfolio talking points

- The simple prior-month model wins the analog backtest; it is retained because the evidence does not justify added complexity.
- A new drug has no product history, so scenario forecasts are more defensible than a single-point machine-learning forecast.
- The dashboard is designed for decisions: geographic sequencing, target HCPs, resource allocation and explicit launch gates.
