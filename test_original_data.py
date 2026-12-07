"""Independent reference calculations against the complete original CSV."""
import csv
import unittest
from collections import defaultdict
from itertools import combinations
from math import ceil

from association_analysis import evaluate, mine
from basket_data import SOURCE, read_baskets


class OriginalDataTests(unittest.TestCase):
    def test_original_rules_against_inverted_index(self):
        with SOURCE.open(encoding="utf-8-sig", newline="") as stream:
            source_rows = list(csv.DictReader(stream))
        self.assertEqual(len(source_rows), 38765)
        baskets, rows = read_baskets(SOURCE, require_original=True)
        self.assertEqual(rows, len(source_rows))
        expected_counts = {"2014": 7981, "2015": 6982, "combined": 14963}
        results = {}
        index_by_period = {}
        for period in ("2014", "2015", "combined"):
            index = defaultdict(set)
            basket_keys = set()
            for row in source_rows:
                if period != "combined" and not row["Date"].endswith(period):
                    continue
                key = (row["Member_number"].strip(), row["Date"])
                basket_keys.add(key)
                index[row["itemDescription"].strip()].add(key)
            count = len(basket_keys)
            self.assertEqual(count, expected_counts[period])
            actual_baskets = [items for (_, day), items in baskets.items()
                              if period == "combined" or str(day.year) == period]
            self.assertEqual(len(actual_baskets), count)
            threshold = 0.003 if period == "combined" else 0.005
            reference = {}
            for a, b in combinations(sorted(index), 2):
                joint = len(index[a] & index[b])
                if joint < ceil(count * threshold):
                    continue
                for left, right in ((a, b), (b, a)):
                    confidence = joint / len(index[left])
                    if confidence >= 0.01:
                        reference[left, right] = (joint, joint / count, confidence,
                                                  joint * count / (len(index[left]) * len(index[right])))
            actual = mine(actual_baskets, threshold)
            self.assertEqual(set(reference), {(r["antecedent"], r["consequent"]) for r in actual})
            for rule in actual:
                expected = reference[rule["antecedent"], rule["consequent"]]
                self.assertEqual(rule["joint_count"], expected[0])
                for field, value in zip(("support", "confidence", "lift"), expected[1:]):
                    self.assertAlmostEqual(rule[field], value)
            results[period] = actual
            index_by_period[period] = index

        heldout = evaluate(results["2014"], [items for (_, day), items in baskets.items()
                                              if day.year == 2015])
        later_index = index_by_period["2015"]
        for rule in heldout:
            a, b = rule["antecedent"], rule["consequent"]
            self.assertEqual(rule["holdout_joint_count"], len(later_index[a] & later_index[b]))
        self.assertEqual(sum(r["holdout_lift"] is not None and r["holdout_lift"] > 1
                             for r in heldout), 0)


if __name__ == "__main__":
    unittest.main()
