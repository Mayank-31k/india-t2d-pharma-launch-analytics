# Analog demand model card

## Intended use

Demonstrate defensible forecasting evaluation and provide an operational baseline for monitoring a comparable launch. The model is not a clinical model and does not predict individual patient treatment.

## Data

- 16 synthetic Indian state markets;
- 36 monthly observations per state from January 2022 to December 2024;
- 576 state-month rows;
- target: monthly analog prescription equivalents;
- features: state, month index, field calls, digital touches, access, active HCPs and competitor share.

## Validation design

Three rolling six-month holdouts are used. Model selection is based primarily on WMAPE, supported by MAE, RMSE, MAPE and R-squared.

| Model | Rolling WMAPE | R-squared |
|---|---:|---:|
| Naive prior month | 4.26% | 0.975 |
| Ridge regression | 5.77% | 0.957 |
| Gradient boosting | 9.14% | 0.896 |
| Random forest | 10.43% | 0.865 |

## Selection

The prior-month naive model is the operational baseline. It wins the rolling holdouts and is easier to monitor and explain. More complex models remain challengers; they should not replace the baseline until they demonstrate sustained out-of-time improvement.

## New-product forecast

The new product is forecast with explicit conservative/base/upside adoption scenarios rather than by directly applying the analog model. This separation avoids false precision when the product has no launch history.

## Risks and monitoring

- Synthetic data limits external validity.
- WMAPE can hide poor performance in small states, so state-level errors should also be monitored.
- Structural changes in access, competition, price or supply can break the prior-month relationship.
- Monitor monthly WMAPE, bias, state-level residuals, access calibration and scenario coverage.

