import unittest
from pathlib import Path

from review import Run, load, replay


class ReviewTest(unittest.TestCase):
    def test_sample_compares_policies_and_surfaces_missed_workflow(self):
        runs = load(Path(__file__).with_name("sample.csv"))
        report = replay(runs, 0.375)
        self.assertEqual(report["slots"], 3)
        self.assertEqual(report["risk_first"]["overall"]["recall"], 0.75)
        self.assertEqual(report["fifo"]["overall"]["recall"], 0.25)
        self.assertEqual(report["risk_first"]["workflows"]["returns"]["missed"], ["r04"])

    def test_ties_sort_by_id_and_zero_failures_has_no_recall(self):
        runs = [Run("b", 0.5, False, "a"), Run("a", 0.5, True, "b")]
        report = replay(runs, 0.5)
        self.assertEqual(report["risk_first"]["overall"]["recall"], 1)
        self.assertIsNone(report["risk_first"]["workflows"]["a"]["recall"])

    def test_budget_rounds_down_and_rejects_invalid_values(self):
        runs = [Run("a", 0.75, True, "lookup")]
        self.assertEqual(replay(runs, 0.99)["slots"], 0)
        self.assertEqual(replay(runs, 1)["risk_first"]["overall"]["recall"], 1)
        with self.assertRaises(ValueError):
            replay(runs, 1.01)


if __name__ == "__main__":
    unittest.main()
