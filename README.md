# India Type 2 Diabetes Pharma Launch Analytics

An end-to-end decision analytics portfolio project for a hypothetical Type 2 diabetes therapy launching in India. The project converts an ambiguous commercial question into a traceable recommendation: **pilot in eight priority states, focus high-touch effort on Tier A/B prescribers, plan against a 310,697 Year-1 base prescription scenario, and release scale-up funding only when access, conversion, repeat writing and persistence gates are met.**

> Portfolio safety: all state, HCP, prescription, response and budget rows are synthetic. Public sources calibrate the national context and risk framework; no patient-level or proprietary commercial data is used.

![Executive launch overview](powerbi/screenshots/01_executive_overview.png)

## Portfolio at a glance

| Decision | Recommendation |
|---|---|
| Where to launch | Eight-state first wave led by Maharashtra and Tamil Nadu |
| Whom to activate | 172 Tier A and 397 Tier B synthetic HCPs |
| What to plan for | 310,697 Year-1 base prescriptions within a 118,931–671,889 range |
| How to invest | INR 20 crore across field, medical, digital, access, support and measurement |
| When to scale | Only after access, conversion, repeat-writing, persistence and efficiency gates |

## Client problem

A pharmaceutical company plans to launch a new Type 2 diabetes product in India. It needs to:

1. identify the highest-potential states and launch clusters;
2. prioritize prescribers without exposing personal information;
3. forecast a credible prescription range for a new product with no history;
4. allocate a fixed INR 20 crore marketing budget;
5. manage competition, access, pricing, regulatory and adoption risk; and
6. define measurable gates for scaling beyond the pilot.

## Recommendation

- **Wave 1:** Maharashtra, Tamil Nadu, Kerala, Karnataka, Delhi, Telangana, Gujarat and West Bengal.
- **HCP focus:** 172 Tier A and 397 Tier B synthetic HCPs, using channel recommendations matched to access and engagement behaviour.
- **Forecast range:** 118,931 conservative, 310,697 base and 671,889 upside Year-1 30-day prescription equivalents.
- **Budget:** 35% field force, 20% medical education/KOL, 18% digital HCP engagement, 15% institutional access, 8% patient support and 4% measurement.
- **Decision rule:** scale Wave 2 only after the pilot reaches the access, conversion, repeat-writing, persistence and cost-per-incremental-Rx gates in `data/processed/pilot_scorecard.csv`.

## Why this is relevant to a ZS Decision Analytics Associate role

The uploaded campus JD emphasizes robust analytical models, actionable healthcare insight, client decisions, custom solutioning, communication and comfort with ambiguity. This project demonstrates each capability through a reproducible model, SQL decision layer, executive Power BI design and a client-ready presentation.

| Role capability | Evidence in this repository |
|---|---|
| Robust analytical modelling | Rolling-origin backtest of four forecasting approaches; scenario model; transparent state/HCP scoring |
| Tell stories with data | Executive dashboard screenshots and 11-slide recommendation deck |
| Drive client decisions | Wave selection, budget allocation and explicit launch gates |
| Custom solutioning | India-specific access, NPPA pricing and CDSCO regulatory considerations |
| Tech savvy | Python, SQL, SQLite, Power BI project source, DAX and reproducible tests |
| Critical thinking | Simple naive model wins the analog backtest; complexity is not chosen without evidence |

## Analytical workflow

```text
Public evidence + explicit assumptions
                |
                v
Synthetic state, HCP and analog-launch data
                |
       +--------+---------+
       |                  |
State/HCP scoring   Time-based backtest
       |                  |
       +--------+---------+
                |
    Scenario forecast + budget allocation
                |
                v
       Pilot recommendation and KPI gates
```

### Scoring logic

- State score: burden 35%, prescriber capacity 25%, access 20%, digital readiness 10%, competition headroom 10%.
- HCP score: patient volume 27%, current-class Rx 18%, access 16%, digital 10%, peer influence 14%, adoption propensity 15%.
- Wave 1 is the top eight states by the weighted score; the score is a decision aid, not a clinical estimate.

### Forecasting logic

- Model evaluation uses 36 months of synthetic analog-launch state data and three rolling six-month holdouts.
- Random forest, gradient boosting, ridge regression and a prior-month naive baseline are compared using MAE, RMSE, MAPE, WMAPE and R-squared.
- The **naive prior-month baseline wins with 4.26% WMAPE**. This result is retained instead of forcing a more complex algorithm.
- New-product forecasts are scenario based because a new launch has no product history. Adoption, access and persistence are independently adjustable.

## Repository structure

```text
data/processed/        Power BI-ready CSVs and SQLite database
data/reference/        Data dictionary and source register
docs/                  Methodology, findings, risks and interview walkthrough
models/                Backtest metrics, predictions, feature importance and model card
notebooks/             Four portfolio notebooks
powerbi/               PBIP starter, DAX, Power Query, theme and screenshots
presentation/          India launch recommendation deck
sql/                   Schema, QA and six decision-oriented query modules
src/                   Reproducible data, model, notebook, dashboard and PBIP builders
tests/                 Output and reconciliation checks
```

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/generate_data.py
python src/run_analysis.py
python src/build_notebooks.py
python src/run_sql_examples.py
python src/render_dashboards.py
python src/build_powerbi_project.py
python -m unittest discover -s tests -v
```

The repository also includes `data/processed/launch_analytics.db`, so the SQL can be reviewed immediately:

```bash
sqlite3 data/processed/launch_analytics.db < sql/02_state_prioritization.sql
```

## Power BI deliverable

`powerbi/India_T2D_Launch.pbip` is a source-control-friendly Power BI Project starter connected to the semantic-model folder. The folder also contains the import-ready CSVs, Power Query M, DAX measures, a Monid-inspired theme and three high-resolution dashboard screenshots.

Microsoft documents that PBIP/PBIX conversion can only be completed inside Power BI Desktop. Open the PBIP, follow `powerbi/BUILD_GUIDE.md`, refresh the data, and use **File > Save As > Power BI file (.pbix)**. A fake `.pbix` is intentionally not included.

### Dashboard gallery

| Geography and HCP prioritisation | Forecast, investment and launch controls |
|---|---|
| ![Geography and HCP prioritisation](powerbi/screenshots/02_geography_hcp.png) | ![Forecast, investment and launch controls](powerbi/screenshots/03_forecast_budget_risk.png) |

## Important insights

- Wave 1 contains approximately 8.49 million modelled addressable patients.
- Tier A/B HCPs are the smallest actionable universe that preserves high patient and current-class-Rx coverage.
- The base scenario reaches 310,697 Year-1 prescription equivalents; the wide scenario interval is driven by access and adoption uncertainty.
- Digital HCP engagement has the lowest modelled cost per incremental Rx among scalable activation channels, but the response values are directional rather than causal.
- Pricing and access cannot be treated as a late launch task: NPPA/DPCO exposure, institutional procurement and affordability are explicit decision gates.

## Limitations

- State prevalence, HCP and prescription rows are synthetic proxies, not official market estimates.
- The analog backtest evaluates forecasting discipline, not the efficacy or commercial performance of a real molecule.
- Budget response is a scenario assumption; no causal incrementality experiment is available.
- Real deployment requires commercial claims or audit data, CRM activity, formulary/access status, net price, supply capacity and compliance review.
- The work is commercial analytics only and is not medical advice or a clinical recommendation.

## Sources

- [IDF Diabetes Atlas - India](https://diabetesatlas.org/data-by-location/country/india/)
- [ICMR-INDIAB-17 study](https://pubmed.ncbi.nlm.nih.gov/37301218/)
- [CDSCO New Drugs and Clinical Trials Rules](https://cdsco.gov.in/opencms/opencms/en/Acts-and-rules/New-Drugs/)
- [NPPA DPCO overview](https://www.nppaindia.nic.in/proactivedisclosure)
- [ZS - About](https://www.zs.com/about/offices)
- [Microsoft Power BI Projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)

Detailed provenance is in `data/reference/source_register.csv`.

## Deliverable index

Open [`DELIVERABLES.md`](DELIVERABLES.md) for a one-page map from every requested portfolio component to its exact repository path.
