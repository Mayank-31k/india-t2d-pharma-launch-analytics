# Interview walkthrough

## 60-second opening

“I treated the problem as a sequence of client decisions rather than a modelling contest. I first separated public evidence from assumptions, then built state and HCP prioritization, validated forecasting discipline on a synthetic analog panel, constructed launch scenarios for a product with no history, allocated a fixed INR 20 crore budget and ended with measurable scale gates. The recommendation is an eight-state pilot, 569 Tier A/B HCPs and a 310,697 Year-1 base scenario.”

## Five-minute structure

1. **Problem and constraints:** no proprietary claims, new-product uncertainty, India-specific access and pricing.
2. **Method:** transparent scoring, time-based validation and scenario forecasting.
3. **Finding:** Wave 1 states and focused HCP universe.
4. **Decision:** budget mix and launch roadmap.
5. **Risk:** wide forecast range and scale gates.

## Questions to expect

### Why synthetic data?

Commercial prescription, HCP and access data are proprietary. I made the limitation explicit and designed a reproducible schema that can accept real data without changing the decision logic.

### Why did the naive model win?

The analog series is stable and highly autocorrelated. The result is a useful reminder that added complexity must earn its place. I would retain the naive model as the operational baseline and challenger-test more complex models after enough launch history accumulates.

### Why not rank states by diabetes prevalence?

Prevalence alone ignores population, diagnosis/treatment, prescriber capacity, access, affordability and competition. The weighted score balances market potential with execution feasibility.

### How would you validate budget incrementality?

I would phase investment across comparable geographies and use matched controls or randomized HCP-level tests where compliant, then update channel response curves using observed incremental prescriptions and uncertainty intervals.

### What would you do with real client data?

Add longitudinal claims, HCP affiliations, account/formulary access, CRM activity, price/net-sales, inventory and campaign exposure; rebuild the feature store; run leakage-safe time splits; and monitor calibration and drift monthly.

