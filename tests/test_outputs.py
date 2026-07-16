import json
from pathlib import Path
import sqlite3
import unittest

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


class PortfolioOutputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = ROOT / "data" / "processed"
        cls.state = pd.read_csv(cls.data / "state_market.csv")
        cls.hcp = pd.read_csv(cls.data / "hcp_universe.csv")
        cls.forecast = pd.read_csv(cls.data / "forecast_state_monthly.csv")
        cls.budget = pd.read_csv(cls.data / "budget_allocation.csv")

    def test_launch_scope_and_budget_reconcile(self):
        self.assertEqual((self.state.launch_wave == "Wave 1").sum(), 8)
        self.assertAlmostEqual(self.budget.budget_inr.sum(), 200_000_000.0, places=2)

    def test_hcp_ids_are_unique_and_scores_bounded(self):
        self.assertFalse(self.hcp.hcp_id.duplicated().any())
        self.assertTrue(self.hcp.priority_score.between(0, 100).all())

    def test_scenario_ordering(self):
        totals = self.forecast[self.forecast.launch_month <= 12].groupby("scenario").monthly_prescriptions.sum()
        self.assertLess(totals["Conservative"], totals["Base"])
        self.assertLess(totals["Base"], totals["Upside"])
        self.assertEqual(int(totals["Base"]), 310_697)

    def test_model_evaluation_is_time_based_and_sensible(self):
        evaluation = pd.read_csv(ROOT / "models" / "model_evaluation.csv")
        self.assertTrue((evaluation.fold == "All rolling folds").all())
        self.assertLess(evaluation.wmape.min(), 0.10)
        self.assertEqual(evaluation.sort_values("wmape").iloc[0].model, "Naive prior month")

    def test_notebooks_are_valid_and_executed_without_errors(self):
        files = sorted((ROOT / "notebooks").glob("*.ipynb"))
        self.assertEqual(len(files), 4)
        for path in files:
            payload = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(payload["nbformat"], 4)
            code_cells = [c for c in payload["cells"] if c["cell_type"] == "code"]
            self.assertTrue(code_cells)
            for cell in code_cells:
                self.assertIsNotNone(cell.get("execution_count"))
                self.assertFalse(any(o.get("output_type") == "error" for o in cell.get("outputs", [])))

    def test_sqlite_decision_layer(self):
        with sqlite3.connect(self.data / "launch_analytics.db") as conn:
            tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            expected = {"state_market", "hcp_universe", "forecast_state_monthly", "budget_allocation", "pilot_scorecard"}
            self.assertTrue(expected.issubset(tables))
            total = conn.execute("SELECT ROUND(SUM(budget_inr), 2) FROM budget_allocation").fetchone()[0]
            self.assertEqual(total, 200_000_000.0)

    def test_powerbi_package_and_json(self):
        pb = ROOT / "powerbi"
        required = [
            pb / "India_T2D_Launch.pbip",
            pb / "India_T2D_Launch.Report/definition.pbir",
            pb / "India_T2D_Launch.Report/definition/report.json",
            pb / "India_T2D_Launch.SemanticModel/definition.pbism",
            pb / "India_T2D_Launch.SemanticModel/model.bim",
            pb / "theme.json",
        ]
        for path in required:
            self.assertTrue(path.exists(), str(path))
            json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(len(list((pb / "screenshots").glob("*.png"))), 3)


if __name__ == "__main__":
    unittest.main()
