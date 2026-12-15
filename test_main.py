"""Run with python3 -m unittest -v from the Kaveri folder."""

import io
import unittest
from contextlib import redirect_stdout

import main


class IrrigationTests(unittest.TestCase):
    def test_week_actions(self):
        week = list(main.read_week())
        self.assertEqual([d for d, m, f, r in week if main.reactive(m)], ["D1", "D5", "D7"])
        self.assertEqual([d for d, m, f, r in week if main.deliberative(m, f)], ["D1"])

    def test_week_totals(self):
        with redirect_stdout(io.StringIO()):
            totals = main.simulate(main.read_week())
        self.assertEqual(totals["Reactive"], {"mm": 60, "waste": 1, "cost": 2700})
        self.assertEqual(totals["Deliberative"], {"mm": 20, "waste": 0, "cost": 900})

    def test_moisture_boundary(self):
        self.assertFalse(main.reactive(32))
        self.assertFalse(main.deliberative(32, 10))
        self.assertEqual(main.cost_decision(32, 0), "Skip")

    def test_forecast_boundary(self):
        self.assertTrue(main.deliberative(31, 59))
        self.assertFalse(main.deliberative(31, 60))

    def test_waste_requires_both_conditions(self):
        self.assertFalse(main.wasted(True, 9))
        self.assertTrue(main.wasted(True, 10))
        self.assertFalse(main.wasted(False, 22))

    def test_expected_cost_boundary(self):
        self.assertEqual(main.BREAK_EVEN, 77.5)
        self.assertEqual(main.skip_cost(77.5), main.PUMP_COST)
        self.assertEqual(main.cost_decision(31, 77.5), "Tie")
        self.assertEqual(main.cost_decision(31, 77.4), "Irrigate")
        self.assertEqual(main.cost_decision(31, 77.6), "Skip")

    def test_calibrated_d7(self):
        estimate = main.adjusted_probability(60)
        self.assertEqual(estimate, 70)
        self.assertEqual(main.skip_cost(estimate), 48)
        self.assertEqual(main.cost_decision(31, estimate), "Irrigate")

    def test_hypothetical_group_rate(self):
        self.assertEqual(main.adjusted_probability(59, 85), 59)
        self.assertEqual(main.adjusted_probability(60, 85), 85)
        self.assertEqual(main.cost_decision(31, 85), "Skip")


if __name__ == "__main__":
    unittest.main()
