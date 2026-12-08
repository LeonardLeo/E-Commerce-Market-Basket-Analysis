import unittest
from datetime import date
from basket_workbench_data import composition, screening, pair_stats
from basket_data import SOURCE, read_baskets
from collections import Counter

class WorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.baskets={("a",date(2014,1,1)):{"x","y"},("b",date(2014,1,1)):{"x"},
                      ("a",date(2015,1,1)):{"x","z"},("b",date(2015,1,1)):{"y"}}
    def test_pair_counts(self):
        p=pair_stats(10,Counter(x=5,y=4),Counter({("x","y"):3}),"x","y")
        self.assertEqual(p["expected"],2)
        self.assertEqual(p["lift"],1.5)
        self.assertEqual(p["confidence_ab"],.6)
        self.assertEqual(p["confidence_ba"],.75)
    def test_composition_reconciles(self):
        d=composition(self.baskets)
        self.assertEqual(d["sizes"]["combined"]["counts"],[2,2,0,0,0,0])
        self.assertEqual(sum(d["sizes"]["2014"]["counts"]),2)
        p=next(p for p in d["matrix"] if {p["a"],p["b"]}=={"x","y"})
        self.assertEqual(p["periods"]["2015"]["joint"],0)
        self.assertEqual(p["periods"]["2015"]["lift"],0)
    def test_screening_no_later_selection(self):
        result=screening(self.baskets)
        a=next(x for x in result if x["support"]==.005 and x["lift"]==0)
        self.assertEqual(a["selected"],1)
        self.assertEqual(a["positive"],0)
        self.assertEqual(a["observed"],0)
        self.assertEqual(a["rows"][0]["joint_2014"],1)
        self.assertEqual(a["rows"][0]["joint_2015"],0)
        b=next(x for x in result if x["support"]==.005 and x["lift"]==1)
        self.assertEqual(b["selected"],0)
    def test_original_reconciles(self):
        baskets,_=read_baskets(SOURCE,True)
        d=composition(baskets)
        self.assertEqual(len(d["matrix"]),45)
        self.assertEqual(sum(d["sizes"]["combined"]["counts"]),14963)
        s=screening(baskets)
        a=next(x for x in s if x["support"]==.005 and x["lift"]==0)
        self.assertEqual((a["selected"],a["observed"],a["positive"]),(9,9,0))
        self.assertTrue(all(x["positive"]<=x["observed"]<=x["selected"] for x in s))
        self.assertTrue(all(x["undefined"]<=x["selected"] for x in s))
