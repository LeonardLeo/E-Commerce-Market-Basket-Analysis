import unittest
from datetime import date
from basket_uncertainty import lift_interval
from basket_report import build_payload, render


class ReportTests(unittest.TestCase):
    def test_cluster_resampling_is_reproducible(self):
        baskets = {("a", date(2015,1,1)): {"x","y"},
                   ("a", date(2015,1,2)): {"x","y"},
                   ("b", date(2015,1,1)): {"z"}}
        rules = [{"antecedent":"x","consequent":"y"},
                 {"antecedent":"y","consequent":"x"}]
        result = lift_interval(baskets, rules, repeats=100, seed=7)
        self.assertEqual(result, lift_interval(baskets, rules, repeats=100, seed=7))
        self.assertEqual(len(result), 1)
        self.assertLess(result[0]["valid"], 100)
        self.assertIsNone(result[0]["lower"])

    def test_constant_lift_has_degenerate_interval(self):
        baskets = {(str(i), date(2015,1,1)): {"x","y"} for i in range(5)}
        result = lift_interval(baskets, [{"antecedent":"x","consequent":"y"}], repeats=20)
        self.assertEqual((result[0]["lower"],result[0]["upper"]), (1,1))

    def test_report_aggregates_and_script_escaping(self):
        baskets = {("private-member", date(y,1,1)): {"x","</script>"} for y in (2014,2015)}
        payload = build_payload(baskets)
        self.assertEqual(len(payload["comparisons"]), 1)
        self.assertEqual(len(payload["periods"]["2014"]["rules"]), 2)
        html = render(payload)
        self.assertNotIn("private-member", html)
        self.assertIn(r"\u003c/script>", html)
        self.assertNotIn("__DATA__", html)


if __name__ == "__main__":
    unittest.main()
