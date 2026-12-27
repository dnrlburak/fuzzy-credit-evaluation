import csv
import unittest
from pathlib import Path

from fuzzy_system import (
    evaluate_applicant,
    evaluate_credit,
    evaluate_house,
    trapezoidal_membership,
    triangular_membership,
)


class FuzzyCreditTests(unittest.TestCase):
    def test_membership_boundaries(self):
        self.assertEqual(triangular_membership(10, 10, 20, 30), 0.0)
        self.assertEqual(triangular_membership(20, 10, 20, 30), 1.0)
        self.assertAlmostEqual(triangular_membership(15, 10, 20, 30), 0.5)
        self.assertEqual(trapezoidal_membership(0, 0, 0, 10, 20), 1.0)
        self.assertEqual(trapezoidal_membership(25, 0, 0, 10, 20), 0.0)

    def test_reference_example_matches_expected_credit(self):
        applicant, _, _ = evaluate_applicant(50000, 550000)
        house, _, _ = evaluate_house(400000, 7)
        credit, _, rules = evaluate_credit(50000, 5, applicant, house)
        self.assertGreater(len(rules), 0)
        self.assertAlmostEqual(credit, 327492.91897164506, places=4)

    def test_all_reference_scenarios_reproduce(self):
        ref_path = Path(__file__).resolve().parent.parent / "reference_results.csv"
        with ref_path.open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 6)
        for row in rows:
            income = float(row["Income"])
            assets = float(row["Assets"])
            market = float(row["Market value"])
            location = float(row["Location"])
            interest = float(row["Interest"])
            applicant, _, _ = evaluate_applicant(income, assets)
            house, _, _ = evaluate_house(market, location)
            credit, _, _ = evaluate_credit(income, interest, applicant, house)
            self.assertAlmostEqual(applicant, float(row["Applicant score"]), places=6)
            self.assertAlmostEqual(house, float(row["House score"]), places=6)
            self.assertAlmostEqual(credit, float(row["Credit amount"]), places=4)

    def test_out_of_range_inputs_raise_value_error(self):
        with self.assertRaises(ValueError):
            evaluate_applicant(-1, 100000)
        with self.assertRaises(ValueError):
            evaluate_house(500000, 11)
        with self.assertRaises(ValueError):
            evaluate_credit(50000, 12, 5.0, 5.0)


if __name__ == "__main__":
    unittest.main()
