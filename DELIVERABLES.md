# Deliverable index

This file maps every requested portfolio component to the exact evidence in the repository.

| Requested component | Primary file or folder | What is included |
|---|---|---|
| GitHub repository | Repository root | Local Git history, MIT license, `.gitignore`, requirements and reproducible Make targets |
| SQL queries | `sql/` | Schema, data quality, state priority, HCP segmentation, scenarios, budget and launch-gate queries |
| SQL outputs | `sql/results/` | Five review-ready result tables generated from SQLite |
| Python notebooks | `notebooks/` | Four executed notebooks covering EDA, prioritisation, forecasting and budget/gates |
| Data dictionary | `data/reference/india_t2d_data_dictionary.xlsx` | Formatted workbook with Read Me, 86 fields, source register and editable assumptions |
| Raw dictionary | `data/reference/data_dictionary.csv` | Machine-readable field dictionary |
| Forecasting/model evaluation | `models/` | Rolling-origin folds, predictions, metrics, feature importance, scenario chart and model card |
| Clear README | `README.md` | Problem, workflow, results, recommendations, limitations, sources and setup |
| Power BI project | `powerbi/India_T2D_Launch.pbip` | Source-control-friendly PBIP starter with semantic model |
| DAX / Power Query / theme | `powerbi/` | Reusable measures, import queries and Monid-inspired JSON theme |
| Dashboard screenshots | `powerbi/screenshots/` | Executive overview, geography/HCP and forecast/budget/risk pages |
| Power BI build instructions | `powerbi/BUILD_GUIDE.md` | Exact page specification, refresh steps and PBIX save instructions |
| Client presentation | `presentation/india_t2d_launch_strategy_11_slides.pptx` | India-centric 11-slide recommendation deck prepared by Mayank Kumar |
| Methodology | `docs/METHODOLOGY.md` | Decision framing, scoring, validation, scenario and budget logic |
| Insights/recommendations | `docs/FINDINGS_AND_RECOMMENDATIONS.md` | Executive findings and launch actions |
| Limitations/risks | `docs/LIMITATIONS_AND_RISKS.md` | Market, model, access, compliance and measurement caveats |
| Interview narrative | `docs/INTERVIEW_WALKTHROUGH.md` | 60-second story and likely follow-up answers |
| Automated QA | `tests/test_outputs.py` | Seven reconciliation, model, notebook, SQL and Power BI package checks |

## Portfolio headline

Recommend an eight-state first wave, prioritise 569 Tier A/B synthetic HCPs, plan against a 310,697 Year-1 base scenario within a 118,931–671,889 range, allocate INR 20 crore across six channels, and gate Wave 2 on access, conversion, repeat writing, persistence and cost per incremental prescription.

## PBIX note

Power BI Desktop is required to refresh the PBIP and save it as a `.pbix`. The editable project source, data model, DAX, M queries, theme, build guide and page screenshots are already included; no renamed or counterfeit PBIX file is provided.
