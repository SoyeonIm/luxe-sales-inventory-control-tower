from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from luxe_control_tower.analysis import analyse  # noqa: E402


class ControlTowerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.result = analyse(ROOT / "data")
        cls.metrics = cls.result["metrics"]

    def test_all_business_checks_pass(self) -> None:
        self.assertEqual(self.result["model_status"], "PASS")
        self.assertEqual(len(self.result["checks"]), 11)
        self.assertTrue(all(check["status"] == "PASS" for check in self.result["checks"]))

    def test_executive_metrics(self) -> None:
        self.assertAlmostEqual(self.metrics["fy_outlook"], 7_339_896, places=2)
        self.assertAlmostEqual(self.metrics["variance_to_budget"], 0.0367163817, places=8)
        self.assertAlmostEqual(self.metrics["latest_wape"], 0.0496850945, places=8)
        self.assertAlmostEqual(self.metrics["forecast_value_add"], 0.0089639775, places=8)

    def test_service_and_commercial_exceptions(self) -> None:
        self.assertAlmostEqual(self.metrics["service_fill_rate"], 0.6769230769, places=8)
        self.assertAlmostEqual(self.metrics["revenue_at_risk"], 50_293.44, places=2)
        self.assertEqual(self.metrics["constrained_skus"], 6)
        self.assertEqual(self.metrics["pricing_exceptions"], 7)
        self.assertEqual(self.metrics["promotion_exceptions"], 3)

    def test_scenario_ordering(self) -> None:
        scenarios = self.metrics["scenarios"]
        self.assertLess(scenarios["downside"], scenarios["base"])
        self.assertLess(scenarios["base"], scenarios["upside"])


if __name__ == "__main__":
    unittest.main()
