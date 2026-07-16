"""Render portfolio dashboard previews from the Power BI-ready CSV layer."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
OUT = ROOT / "powerbi" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#F7F7F2"
CARD = "#FFFFFF"
INK = "#0B0B10"
MUTED = "#696B75"
BLUE = "#315DFF"
LIGHT_BLUE = "#9BB2FF"
YELLOW = "#FFD94A"
GREEN = "#27A17C"
RED = "#E65A5A"
BORDER = "#E2E1D9"


def style_ax(ax, grid=True):
    ax.set_facecolor(CARD)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)
    if grid:
        ax.grid(axis="x", color=BORDER, linewidth=0.8, alpha=0.8)
        ax.set_axisbelow(True)


def card(fig, x, y, w, h, title, value, note=""):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.008,rounding_size=0.012",
        transform=fig.transFigure,
        facecolor=CARD,
        edgecolor=BORDER,
        linewidth=1.0,
    )
    fig.patches.append(box)
    fig.text(x + 0.018, y + h - 0.035, title.upper(), color=MUTED, fontsize=8.5, weight="bold")
    fig.text(x + 0.018, y + 0.050, value, color=INK, fontsize=21, weight="bold")
    if note:
        fig.text(x + 0.018, y + 0.023, note, color=MUTED, fontsize=8)


def header(fig, page, title, subtitle):
    fig.text(0.045, 0.945, "MAYANK KUMAR  /  LAUNCH INTELLIGENCE", color=BLUE, fontsize=9, weight="bold", zorder=100, bbox={"facecolor": BG, "edgecolor": "none", "pad": 0.2})
    fig.text(0.955, 0.945, page, color=MUTED, fontsize=9, ha="right", zorder=100)
    fig.text(0.045, 0.888, title, color=INK, fontsize=24, weight="bold", zorder=100)
    fig.text(0.045, 0.855, subtitle, color=MUTED, fontsize=10.5, zorder=100)
    fig.lines.append(plt.Line2D([0.045, 0.955], [0.825, 0.825], transform=fig.transFigure, color=BORDER, lw=1))


def save(fig, name):
    fig.savefig(OUT / name, dpi=180, facecolor=BG, bbox_inches=None)
    plt.close(fig)


def page_executive(state, hcp, forecast):
    wave = state[state["launch_wave"] == "Wave 1"].copy()
    tier_ab = hcp[hcp["hcp_tier"].isin(["Tier A", "Tier B"])]
    year_1_forecast = forecast[forecast.launch_month <= 12].copy()
    y1 = year_1_forecast.groupby("scenario")["monthly_prescriptions"].sum()

    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    header(fig, "01 / 03", "Executive launch overview", "Where to launch, whom to activate, and what the first year could deliver")
    card(fig, 0.045, 0.665, 0.205, 0.125, "Wave 1 states", f"{len(wave)}", "Focused geographic pilot")
    card(fig, 0.265, 0.665, 0.205, 0.125, "Addressable patients", f"{wave.addressable_patients.sum()/1e6:.2f}M", "Modelled Wave 1 pool")
    card(fig, 0.485, 0.665, 0.205, 0.125, "Tier A + B HCPs", f"{len(tier_ab):,}", "Actionable prescriber universe")
    card(fig, 0.705, 0.665, 0.250, 0.125, "Base Year-1 Rx", f"{int(y1['Base']):,}", f"Range {int(y1['Conservative']/1000)}k–{int(y1['Upside']/1000)}k")

    ax1 = fig.add_axes([0.055, 0.285, 0.50, 0.325])
    top = wave.sort_values("opportunity_score", ascending=True)
    bars = ax1.barh(top["state"], top["opportunity_score"], color=[LIGHT_BLUE] * (len(top) - 3) + [BLUE] * 3, height=0.58)
    ax1.set_xlim(0, 90)
    ax1.set_title("Wave 1 opportunity score", loc="left", fontsize=12, weight="bold", color=INK, pad=14)
    ax1.set_xlabel("Weighted score / 100", color=MUTED, fontsize=9)
    style_ax(ax1)
    for b, v in zip(bars, top["opportunity_score"]):
        ax1.text(v + 1, b.get_y() + b.get_height()/2, f"{v:.1f}", va="center", fontsize=8.5, color=INK)

    ax2 = fig.add_axes([0.605, 0.345, 0.34, 0.265])
    cum = year_1_forecast.groupby(["scenario", "launch_month"], as_index=False)["monthly_prescriptions"].sum()
    cum["cumulative_rx"] = cum.groupby("scenario")["monthly_prescriptions"].cumsum()
    colors = {"Conservative": MUTED, "Base": BLUE, "Upside": GREEN}
    for scenario in ["Conservative", "Base", "Upside"]:
        d = cum[cum.scenario == scenario]
        ax2.plot(d.launch_month, d.cumulative_rx / 1000, lw=2.5, color=colors[scenario], label=scenario)
    ax2.set_title("Cumulative Year-1 prescription scenarios", loc="left", fontsize=12, weight="bold", color=INK, pad=14)
    ax2.set_ylabel("Rx (000s)", fontsize=9, color=MUTED)
    ax2.set_xticks([1, 3, 6, 9, 12])
    ax2.legend(frameon=False, ncol=3, fontsize=8, loc="upper left")
    style_ax(ax2)
    ax2.grid(axis="both", color=BORDER, lw=0.8)

    box = FancyBboxPatch((0.595, 0.185), 0.36, 0.11, boxstyle="round,pad=0.012,rounding_size=0.012", transform=fig.transFigure, facecolor=INK, edgecolor=INK)
    fig.patches.append(box)
    fig.text(0.618, 0.253, "DECISION", color=YELLOW, fontsize=8.5, weight="bold")
    fig.text(0.618, 0.222, "Launch a measured eight-state pilot; scale only after KPI gates.", color="white", fontsize=10.8, weight="bold")
    fig.text(0.618, 0.197, "Prioritise access + medical credibility before broad awareness spend.", color="#D6D7DE", fontsize=8.7)
    fig.text(0.045, 0.07, "Portfolio analysis • Synthetic commercial data • Not medical advice", color=MUTED, fontsize=8.5)
    save(fig, "01_executive_overview.png")


def page_geography_hcp(state, hcp):
    wave = state[state.launch_wave == "Wave 1"].sort_values("opportunity_score", ascending=False)
    target = hcp[hcp.hcp_tier.isin(["Tier A", "Tier B"])].copy()
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    header(fig, "02 / 03", "Geography and prescriber prioritisation", "Transparent scoring narrows a broad market into a field-executable target list")

    ax1 = fig.add_axes([0.055, 0.49, 0.43, 0.29])
    x = np.arange(len(wave))
    ax1.bar(x, wave.opportunity_score, color=[BLUE if i < 3 else LIGHT_BLUE for i in range(len(wave))], width=0.65)
    ax1.set_xticks(x, [s.replace(" ", "\n") for s in wave.state], fontsize=8)
    ax1.set_ylim(60, 85)
    ax1.set_title("Eight priority markets", loc="left", fontsize=12, weight="bold", color=INK, pad=14)
    ax1.set_ylabel("Opportunity score", fontsize=9, color=MUTED)
    style_ax(ax1, grid=False)
    ax1.grid(axis="y", color=BORDER, lw=0.8)
    for i, v in enumerate(wave.opportunity_score):
        ax1.text(i, v + 0.5, f"{v:.1f}", ha="center", fontsize=8, color=INK)

    ax2 = fig.add_axes([0.545, 0.49, 0.18, 0.29])
    tiers = hcp.hcp_tier.value_counts().reindex(["Tier A", "Tier B", "Tier C"])
    ax2.pie(tiers, labels=None, colors=[BLUE, YELLOW, "#D8D9DE"], startangle=90, wedgeprops={"width": 0.34, "edgecolor": BG})
    ax2.text(0, 0.08, f"{len(hcp):,}", ha="center", va="center", fontsize=18, weight="bold", color=INK)
    ax2.text(0, -0.12, "HCPs", ha="center", va="center", fontsize=8.5, color=MUTED)
    ax2.set_title("Target tier mix", loc="left", fontsize=12, weight="bold", color=INK, pad=14)
    y = 0.30
    for lab, col in zip(tiers.index, [BLUE, YELLOW, "#D8D9DE"]):
        fig.text(0.742, y + 0.36, "●", color=col, fontsize=11)
        fig.text(0.758, y + 0.36, f"{lab}  {tiers[lab]:,}", color=INK, fontsize=9)
        y -= 0.035

    ax3 = fig.add_axes([0.105, 0.17, 0.38, 0.23])
    specs = target.groupby("specialty").size().sort_values()
    ax3.barh(specs.index, specs.values, color=BLUE, height=0.48)
    ax3.set_title("Tier A/B HCPs by specialty", loc="left", fontsize=12, weight="bold", color=INK, pad=12)
    ax3.set_xlabel("Target HCP count", fontsize=9, color=MUTED)
    style_ax(ax3)
    for y_pos, v in enumerate(specs.values):
        ax3.text(v + 3, y_pos, f"{v}", va="center", fontsize=8.5, color=INK)

    ax4 = fig.add_axes([0.545, 0.17, 0.40, 0.23])
    by_state = target.groupby("state").agg(target_hcps=("hcp_id", "count"), mean_score=("priority_score", "mean"), avg_patients=("monthly_t2d_patients", "mean")).sort_values(["target_hcps", "mean_score"], ascending=False).head(7).reset_index()
    ax4.axis("off")
    ax4.set_title("Field planning summary", loc="left", fontsize=12, weight="bold", color=INK, pad=12)
    labels = ["State", "Tier A/B", "Avg score", "Avg T2D pts/mo"]
    values = [[r.state, f"{r.target_hcps:,.0f}", f"{r.mean_score:.1f}", f"{r.avg_patients:.0f}"] for r in by_state.itertuples()]
    table = ax4.table(cellText=values, colLabels=labels, cellLoc="left", colLoc="left", bbox=[0, 0, 1, 0.9])
    table.auto_set_font_size(False)
    table.set_fontsize(8.5)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor(BORDER)
        cell.set_linewidth(0.6)
        cell.set_facecolor(INK if row == 0 else CARD)
        cell.get_text().set_color("white" if row == 0 else INK)
        if row == 0:
            cell.get_text().set_weight("bold")

    fig.text(0.045, 0.07, "Priority score combines volume, current class use, access, digital engagement, influence and adoption propensity.", color=MUTED, fontsize=8.5)
    save(fig, "02_geography_hcp.png")


def page_forecast_budget(forecast, budget, scorecard, model_eval):
    fig = plt.figure(figsize=(16, 9), facecolor=BG)
    header(fig, "03 / 03", "Forecast, investment and launch controls", "The plan keeps uncertainty visible and ties budget release to measurable evidence")

    ax1 = fig.add_axes([0.055, 0.49, 0.39, 0.29])
    monthly = forecast[forecast.launch_month <= 12].groupby(["scenario", "launch_month"], as_index=False).monthly_prescriptions.sum()
    colors = {"Conservative": MUTED, "Base": BLUE, "Upside": GREEN}
    for scenario in ["Conservative", "Base", "Upside"]:
        d = monthly[monthly.scenario == scenario]
        ax1.plot(d.launch_month, d.monthly_prescriptions / 1000, marker="o", markersize=3, lw=2.2, color=colors[scenario], label=scenario)
    ax1.set_title("Monthly prescription scenarios", loc="left", fontsize=12, weight="bold", color=INK, pad=14)
    ax1.set_ylabel("Rx (000s)", fontsize=9, color=MUTED)
    ax1.set_xticks([1, 3, 6, 9, 12])
    ax1.legend(frameon=False, fontsize=8, ncol=3, loc="upper left")
    style_ax(ax1)
    ax1.grid(axis="both", color=BORDER, lw=0.8)

    ax2 = fig.add_axes([0.51, 0.49, 0.435, 0.29])
    channels = budget.groupby("channel", as_index=False).budget_inr.sum().sort_values("budget_inr")
    ax2.barh(channels.channel, channels.budget_inr / 1e7, color=[LIGHT_BLUE, LIGHT_BLUE, YELLOW, BLUE, BLUE, INK], height=0.55)
    ax2.set_title("INR 20 crore marketing allocation", loc="left", fontsize=12, weight="bold", color=INK, pad=14)
    ax2.set_xlabel("Budget (INR crore)", fontsize=9, color=MUTED)
    style_ax(ax2)
    for y_pos, v in enumerate(channels.budget_inr / 1e7):
        ax2.text(v + 0.08, y_pos, f"{v:.1f}", va="center", fontsize=8.5, color=INK)

    ax3 = fig.add_axes([0.095, 0.17, 0.35, 0.23])
    me = model_eval.copy().sort_values("wmape", ascending=True)
    labels = me.model.str.replace(" regression", "", regex=False).str.replace(" prior month", "", regex=False)
    ax3.barh(labels[::-1], (me.wmape * 100)[::-1], color=["#D8D9DE", "#D8D9DE", LIGHT_BLUE, BLUE], height=0.48)
    ax3.set_title("Analog backtest: lower WMAPE is better", loc="left", fontsize=12, weight="bold", color=INK, pad=12)
    ax3.set_xlabel("WMAPE (%)", fontsize=9, color=MUTED)
    style_ax(ax3)
    for y_pos, v in enumerate((me.wmape * 100)[::-1]):
        ax3.text(v + 0.15, y_pos, f"{v:.1f}%", va="center", fontsize=8.5, color=INK)

    ax4 = fig.add_axes([0.51, 0.17, 0.435, 0.23])
    ax4.axis("off")
    ax4.set_title("Month-6 scale-up gates", loc="left", fontsize=12, weight="bold", color=INK, pad=12)
    vals = [[r.kpi, f"{r.month_6_gate:g} {r.unit}", r.direction] for r in scorecard.itertuples()]
    table = ax4.table(cellText=vals, colLabels=["KPI", "Gate", "Direction"], cellLoc="left", colLoc="left", bbox=[0, 0, 1, 0.9])
    table.auto_set_font_size(False)
    table.set_fontsize(8.1)
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor(BORDER)
        cell.set_linewidth(0.6)
        cell.set_facecolor(INK if row == 0 else CARD)
        cell.get_text().set_color("white" if row == 0 else INK)
        if row == 0:
            cell.get_text().set_weight("bold")

    fig.text(0.045, 0.07, "Simple baseline wins the analog backtest. New-product volume remains scenario-based because the launch has no product history.", color=MUTED, fontsize=8.5)
    save(fig, "03_forecast_budget_risk.png")


def main():
    state = pd.read_csv(DATA / "state_market.csv")
    hcp = pd.read_csv(DATA / "hcp_universe.csv")
    forecast = pd.read_csv(DATA / "forecast_state_monthly.csv")
    budget = pd.read_csv(DATA / "budget_allocation.csv")
    scorecard = pd.read_csv(DATA / "pilot_scorecard.csv")
    model_eval = pd.read_csv(ROOT / "models" / "model_evaluation.csv")
    page_executive(state, hcp, forecast)
    page_geography_hcp(state, hcp)
    page_forecast_budget(forecast, budget, scorecard, model_eval)
    print(f"Rendered 3 dashboard pages to {OUT}")


if __name__ == "__main__":
    main()
