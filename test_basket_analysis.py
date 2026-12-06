import tempfile
import unittest
from pathlib import Path

from association_analysis import evaluate, mine
from basket_data import read_baskets
from run_basket_analysis import run

CSV = """Member_number,Date,itemDescription
1,01-01-2014,milk
1,01-01-2014,milk
1,01-01-2014,bread
2,01-01-2014,milk
1,01-01-2015,tea
2,01-01-2015,tea
2,01-01-2015,bread
"""


class BasketTests(unittest.TestCase):
    def test_duplicate_item_and_year_separation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.csv"
            path.write_text(CSV)
            baskets, rows = read_baskets(path)
            self.assertEqual(rows, 7)
            self.assertEqual(len(baskets), 4)
            self.assertEqual(sum(map(len, baskets.values())), 6)
            self.assertEqual({next(iter(items)) for (_, day), items in baskets.items()
                              if day.year == 2015 and len(items) == 1}, {"tea"})

    def test_rule_arithmetic(self):
        rules = mine([{"milk", "bread"}, {"milk"}, {"tea"}, {"tea"}], 0.25)
        rule = next(r for r in rules if r["antecedent"] == "milk")
        self.assertEqual(rule["support"], 0.25)
        self.assertEqual(rule["confidence"], 0.5)
        self.assertEqual(rule["lift"], 2.0)

    def test_holdout_zero_and_undefined(self):
        rules = mine([{"a", "b"}])
        tested = evaluate(rules, [{"a"}, {"c"}])
        self.assertTrue(all(r["holdout_joint_count"] == 0 for r in tested))
        self.assertTrue(all(r["holdout_lift"] is None for r in tested))

    def test_bad_threshold(self):
        with self.assertRaises(ValueError):
            mine([{"a"}], 0)

    def test_source_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.csv"
            path.write_text(CSV)
            with self.assertRaises(ValueError):
                read_baskets(path, require_original=True)

    def test_full_fixture_pipeline(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "fixture.csv"
            path.write_text(CSV)
            output = Path(tmp) / "results"
            result = run(path, output, require_original=False)
            self.assertEqual(result["periods"]["2014"]["baskets"], 2)
            self.assertEqual(result["periods"]["2015"]["baskets"], 2)
            self.assertTrue((output / "holdout.csv").is_file())
            self.assertTrue((output / "summary.json").is_file())


if __name__ == "__main__":
    unittest.main()
