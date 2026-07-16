# Methodology

## 1. Frame the decision

The case is structured around four client decisions: where to launch, whom to target, how much volume to plan for and how to allocate a constrained budget. A fifth layer defines what evidence is required before scaling.

## 2. Separate evidence from assumptions

Public evidence establishes the magnitude and heterogeneity of the Indian diabetes burden. The analytical rows themselves are synthetic because state-level commercial prescriptions, HCP affiliation, access and response data are proprietary. Every modelled field is labelled in the data dictionary and source register.

## 3. State prioritization

All inputs are min-max normalized. The state score is:

```text
35% burden + 25% prescriber capacity + 20% access
+ 10% digital readiness + 10% competition headroom
```

The top eight states form Wave 1. Before a real investment, score stability should be tested against alternative weights and replaced with audited claims, HCP and access data.

## 4. HCP prioritization

The HCP score combines monthly T2D patient volume, current-class prescribing, access probability, digital engagement, peer influence and adoption propensity. The top 15% are Tier A, the next 35% Tier B and the remainder Tier C. All HCP identifiers are synthetic.

## 5. Analog forecasting evaluation

The analog dataset contains 36 monthly observations for each of 16 states. Three rolling-origin holdouts are used:

- July-December 2023;
- January-June 2024; and
- July-December 2024.

Four methods are compared: prior-month naive, ridge regression, gradient boosting and random forest. WMAPE is the primary selection metric because it is interpretable at portfolio level and reduces distortion from small states. MAE, RMSE, MAPE and R-squared are also reported.

## 6. New-product scenario forecast

A new drug has no product history, so a scenario model is more defensible than extrapolating an analog point forecast. Monthly prescriptions are driven by:

```text
addressable patients x adoption curve x access x persistence
x state readiness adjustment
```

Wave 1 begins in Month 1 and Wave 2 is held until Month 10. Conservative, base and upside cases vary peak adoption, Month-12 access, persistence and ramp speed.

## 7. Budget allocation

INR 20 crore is allocated across states using opportunity-weighted launch-wave multipliers and across six channels using an explicit channel mix. Expected incremental prescriptions are a directional response model—not causal lift. A real launch should replace it with matched-market or randomized experimentation.

## 8. Decision gates

The pilot scorecard covers Tier A reach, new-writer conversion, repeat writing, institutional access, cost per incremental prescription and 90-day persistence. Wave 2 should not scale if critical access and repeat-use gates fail, even if early trial is high.

