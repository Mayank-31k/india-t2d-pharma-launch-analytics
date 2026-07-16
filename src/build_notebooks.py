"""Create and execute four dependency-light Jupyter notebooks.

The builder writes valid nbformat v4 JSON without requiring nbformat/jupyter in
the build environment. Code cells are executed in a shared namespace and their
stdout is stored as notebook output, so the repository ships with reviewed
results while remaining fully rerunnable in JupyterLab.
"""

from __future__ import annotations

from contextlib import redirect_stdout
from pathlib import Path
import io
import json
import traceback


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "notebooks"


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


def code(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.splitlines(keepends=True),
    }


def execute(cells: list[dict]) -> None:
    namespace: dict = {"__name__": "__main__"}
    execution_count = 1
    for cell in cells:
        if cell["cell_type"] != "code":
            continue
        source = "".join(cell["source"])
        buffer = io.StringIO()
        try:
            with redirect_stdout(buffer):
                exec(compile(source, "<notebook-cell>", "exec"), namespace)
            output = buffer.getvalue()
            if output:
                cell["outputs"] = [{"name": "stdout", "output_type": "stream", "text": output.splitlines(keepends=True)}]
        except Exception as exc:
            cell["outputs"] = [{
                "ename": type(exc).__name__,
                "evalue": str(exc),
                "output_type": "error",
                "traceback": traceback.format_exc().splitlines(),
            }]
            raise
        cell["execution_count"] = execution_count
        execution_count += 1


def write(name: str, title: str, cells: list[dict]) -> None:
    execute(cells)
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3"},
            "title": title,
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    (OUT / name).write_text(json.dumps(notebook, indent=1), encoding="utf-8")


def notebook_1() -> list[dict]:
    return [
        md("""# 01 - Data quality and exploratory analysis

**Client question:** Is the analytical foundation reliable enough to support a launch decision?

All records are synthetic and anonymized. This notebook checks table shape, missingness, score ranges, HCP uniqueness and the fixed-budget reconciliation before reviewing the market distribution."""),
        code("""from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path.cwd()
if not (ROOT / 'data').exists():
    ROOT = ROOT.parent
DATA = ROOT / 'data' / 'processed'

states = pd.read_csv(DATA / 'state_market.csv')
hcps = pd.read_csv(DATA / 'hcp_universe.csv')
analog = pd.read_csv(DATA / 'analog_monthly_rx.csv')
budget = pd.read_csv(DATA / 'budget_allocation.csv')
print({'states': states.shape, 'hcps': hcps.shape, 'analog_state_months': analog.shape, 'budget_rows': budget.shape})"""),
        code("""checks = {
    'duplicate_hcp_ids': int(hcps.hcp_id.duplicated().sum()),
    'missing_state_cells': int(states.isna().sum().sum()),
    'missing_hcp_cells': int(hcps.isna().sum().sum()),
    'state_scores_outside_0_100': int((~states.opportunity_score.between(0, 100)).sum()),
    'hcp_scores_outside_0_100': int((~hcps.priority_score.between(0, 100)).sum()),
    'budget_total_inr': round(budget.budget_inr.sum(), 2),
    'wave_1_states': int(states.launch_wave.eq('Wave 1').sum()),
}
print(pd.Series(checks).to_string())
assert checks['duplicate_hcp_ids'] == 0
assert checks['missing_state_cells'] == 0
assert checks['missing_hcp_cells'] == 0
assert checks['budget_total_inr'] == 200_000_000.00
assert checks['wave_1_states'] == 8"""),
        code("""eda = states[['opportunity_rank','state','region','addressable_patients','opportunity_score','launch_wave']].sort_values('opportunity_rank')
print(eda.head(10).to_string(index=False))
print('\\nAddressable patients by wave:')
print(states.groupby('launch_wave').addressable_patients.agg(['sum','mean']).round().astype(int).to_string())"""),
        md("""## Interpretation

The dataset passes the portfolio QA gates. Wave 1 is deliberately not the eight highest-prevalence locations; the score balances burden with prescriber capacity, access, digital readiness and competitive headroom."""),
    ]


def notebook_2() -> list[dict]:
    return [
        md("""# 02 - State and HCP prioritization

**Client question:** Where should the company launch first, and which prescribers should receive high-touch coverage?

The analysis uses transparent weighted scores so a client can challenge the assumptions rather than accept a black box."""),
        code("""from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path.cwd()
if not (ROOT / 'data').exists():
    ROOT = ROOT.parent
DATA = ROOT / 'data' / 'processed'
states = pd.read_csv(DATA / 'state_market.csv')
hcps = pd.read_csv(DATA / 'hcp_universe.csv')"""),
        code("""wave1 = states.query("launch_wave == 'Wave 1'").sort_values('opportunity_rank')
print(wave1[['opportunity_rank','state','addressable_patients','opportunity_score']].to_string(index=False))
print(f"\\nWave 1 addressable patients: {wave1.addressable_patients.sum():,.0f}")"""),
        code("""tier_summary = hcps.groupby('hcp_tier').agg(
    hcp_count=('hcp_id','nunique'),
    patient_volume=('monthly_t2d_patients','sum'),
    current_class_rx=('current_class_rx_monthly','sum'),
    mean_score=('priority_score','mean')
).reindex(['Tier A','Tier B','Tier C'])
tier_summary['patient_share'] = tier_summary.patient_volume / tier_summary.patient_volume.sum()
print(tier_summary.round({'mean_score':1,'patient_share':3}).to_string())"""),
        code("""# Weight sensitivity: increase access emphasis from 20% to 30% and reduce burden from 35% to 25%.
states['access_heavy_score'] = 100 * (
    0.25 * states.burden_component +
    0.25 * states.prescriber_component +
    0.30 * states.access_component +
    0.10 * states.digital_component +
    0.10 * states.competition_headroom_component
)
states['access_heavy_rank'] = states.access_heavy_score.rank(method='first', ascending=False).astype(int)
sensitivity = states[['state','opportunity_rank','access_heavy_rank']].copy()
sensitivity['rank_change'] = sensitivity.opportunity_rank - sensitivity.access_heavy_rank
print(sensitivity.sort_values('access_heavy_rank').head(10).to_string(index=False))"""),
        code("""top_hcps = hcps.query("hcp_tier == 'Tier A'")[['hcp_id','state','city','specialty','priority_score','recommended_channel']].head(20)
print(top_hcps.to_string(index=False))"""),
        md("""## Recommendation

Launch in the eight Wave 1 states, but validate the cutoff with real claims and account-access data. Use Tier A for high-touch hybrid coverage, Tier B for scaled hybrid/digital programs and Tier C primarily for low-cost digital reach."""),
    ]


def notebook_3() -> list[dict]:
    return [
        md("""# 03 - Forecasting and model evaluation

**Client question:** What prescription range should the company plan for, and how much confidence should it place in the model?

The analog evaluation is separated from the new-product scenario model. This avoids false precision when the launched product has no history."""),
        code("""from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path.cwd()
if not (ROOT / 'data').exists():
    ROOT = ROOT.parent
DATA = ROOT / 'data' / 'processed'
MODELS = ROOT / 'models'
evaluation = pd.read_csv(MODELS / 'model_evaluation.csv')
folds = pd.read_csv(MODELS / 'backtest_metrics_by_fold.csv')
forecast = pd.read_csv(DATA / 'forecast_summary.csv')"""),
        code("""metrics = evaluation[['model','mae','rmse','mape','wmape','r2']].copy()
for col in ['mape','wmape']:
    metrics[col] = metrics[col] * 100
print(metrics.round({'mae':0,'rmse':0,'mape':2,'wmape':2,'r2':3}).to_string(index=False))
winner = evaluation.sort_values('wmape').iloc[0]
print(f"\\nSelected operational baseline: {winner.model} ({winner.wmape:.2%} WMAPE)")"""),
        code("""fold_view = folds.pivot(index='fold', columns='model', values='wmape') * 100
print(fold_view.round(2).to_string())"""),
        code("""year1 = forecast.query('launch_month <= 12').groupby('scenario').monthly_prescriptions.sum().reindex(['Conservative','Base','Upside'])
print('Year-1 scenario prescriptions:')
print(year1.map(lambda x: f'{x:,.0f}').to_string())

fig, ax = plt.subplots(figsize=(9, 4.8))
colors = {'Conservative':'#9DB4FF','Base':'#2D5BFF','Upside':'#0A0A0F'}
for scenario, group in forecast.groupby('scenario'):
    ax.plot(group.launch_month, group.cumulative_prescriptions, label=scenario, color=colors[scenario], linewidth=2.5)
ax.set(title='Cumulative prescription scenarios', xlabel='Launch month', ylabel='30-day prescription equivalents')
ax.spines[['top','right']].set_visible(False)
ax.legend(frameon=False)
fig.tight_layout()
path = MODELS / 'forecast_scenarios.png'
fig.savefig(path, dpi=180, facecolor='white')
plt.close(fig)
print(f'Chart saved to {path.relative_to(ROOT)}')"""),
        md("""## Interpretation

The simple prior-month baseline wins the analog backtest. For the new product, the scenario range—not a single model output—should drive supply and budget planning until real launch data permits Bayesian or rolling updates."""),
    ]


def notebook_4() -> list[dict]:
    return [
        md("""# 04 - Budget allocation and launch gates

**Client question:** How should the fixed budget be deployed, and what evidence should release Wave 2 funding?

The response model is directional. It is designed to support test-and-learn allocation, not to claim causal channel lift."""),
        code("""from pathlib import Path
import pandas as pd

ROOT = Path.cwd()
if not (ROOT / 'data').exists():
    ROOT = ROOT.parent
DATA = ROOT / 'data' / 'processed'
budget = pd.read_csv(DATA / 'budget_allocation.csv')
scorecard = pd.read_csv(DATA / 'pilot_scorecard.csv')
states = pd.read_csv(DATA / 'state_market.csv')"""),
        code("""channel = budget.groupby('channel', as_index=False).agg(
    budget_inr=('budget_inr','sum'),
    expected_incremental_rx=('expected_incremental_rx','sum')
)
channel['budget_crore'] = channel.budget_inr / 10_000_000
channel['budget_share_pct'] = 100 * channel.budget_inr / channel.budget_inr.sum()
channel['cost_per_incremental_rx'] = channel.budget_inr / channel.expected_incremental_rx
print(channel[['channel','budget_crore','budget_share_pct','expected_incremental_rx','cost_per_incremental_rx']]
      .sort_values('budget_crore', ascending=False)
      .round({'budget_crore':2,'budget_share_pct':1,'cost_per_incremental_rx':0})
      .to_string(index=False))"""),
        code("""state_budget = budget.groupby(['state','launch_wave'], as_index=False).budget_inr.sum()
state_budget['budget_crore'] = state_budget.budget_inr / 10_000_000
print(state_budget.sort_values('budget_inr', ascending=False)[['state','launch_wave','budget_crore']].head(10).round(2).to_string(index=False))"""),
        code("""print(scorecard[['kpi','month_6_gate','unit','direction']].to_string(index=False))
print('\\nScale rule: no Wave 2 release if repeat writer rate, institutional access or 90-day persistence misses its gate.')"""),
        md("""## Recommendation

Keep the INR 20 crore envelope fixed, protect measurement funding, and reallocate activation spend only after observed incremental results are available. The launch team should distinguish leading indicators (reach, trial) from durable indicators (repeat writing, access and persistence)."""),
    ]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    write("01_data_quality_and_eda.ipynb", "Data quality and EDA", notebook_1())
    write("02_state_and_hcp_prioritization.ipynb", "State and HCP prioritization", notebook_2())
    write("03_forecasting_and_model_evaluation.ipynb", "Forecasting and model evaluation", notebook_3())
    write("04_budget_allocation_and_launch_gates.ipynb", "Budget allocation and launch gates", notebook_4())
    print("Built and executed 4 notebooks.")


if __name__ == "__main__":
    main()
