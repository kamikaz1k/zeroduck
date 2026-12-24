"""Cross-check the instruction study against saved dispatches and benchmark CSVs."""
from copy import deepcopy
import csv
import json
import lzma
from pathlib import Path
import sys
from unittest import TestCase, main

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"))
from footprint import report as r
from footprint import concentration as c


class TestCounts(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = r.checked(verify=True)
        with lzma.open(r.ARCHIVE,"rt") as f:
            cls.raw = json.load(f)

    def test_join_totals(self):
        joins = [row for key,row in self.data["cases"].items() if key.startswith("join-")]
        self.assertEqual(len(joins),18)
        self.assertEqual(sum(x["native"]["pairs"] for x in joins),432)
        def total(key):
            return sum(sum(run[key]["total"] for run in x["trials"]) for x in joins)
        self.assertAlmostEqual(total("duck")/total("sql"),1.895669,places=6)
        us = lambda key: sum(row["native"][key] for row in joins)
        self.assertAlmostEqual(us("duck")/us("sql"),1.575114,places=6)
        taxi=self.data["cases"]["join-taxi"]
        self.assertGreater(taxi["native"]["ratio"],1)
        for item in taxi["trials"]:
            self.assertLess(item["duck"]["total"],item["sql"]["total"])

    def test_hotset(self):
        # Independently expand frequencies. The count immediately below
        # each reported threshold must still fall short.
        for key,row in self.data["cases"].items():
            for trial,profile in zip(row["trials"],self.raw["cases"][key],strict=True):
                for engine,v in trial.items():
                    hits=sorted((n for gap,width,n in profile[engine]["runs"]
                                 for _ in range(width)),reverse=True)
                    self.assertEqual(sum(hits),v["main"])
                    self.assertEqual(len(hits),v["sites"])
                    for k in (50,90,99):
                        count = v["hot"+str(k)]
                        needed = k*v["main"]
                        self.assertLess(100*sum(hits[:count-1]),needed)
                        self.assertGreaterEqual(100*sum(hits[:count]),needed)

    def test_bad_profiles(self):
        source=self.raw["cases"]["taxi"][0]["sql"]
        skip=r.noncode()
        for corruption in ("retag","move","outside","workers","bad-header"):
            with self.subTest(corruption=corruption), self.assertRaises(AssertionError):
                rec=deepcopy(source)
                if corruption=="retag": rec["sha256"]="0"*64
                if corruption=="move": rec["runs"][-1][0]+=1
                if corruption=="outside": rec["external"]=1
                if corruption=="workers": rec["workers"].pop()
                if corruption=="bad-header": rec["runs"][0][0]=0
                r.stats(rec,"sql",skip,verify=True)

    def test_functions(self):
        spans=json.loads((r.OUT/"functions.json").read_text())
        table=c.calculate(r.OUT,spans)
        self.assertEqual(table,(r.OUT/"functions.csv").read_text())
        rows=list(csv.DictReader(table.splitlines()))
        self.assertEqual(len(rows),44)
        for name,symbol,want in (("lineitem","Snappy::DecompressBranchless",65.77),
                                 ("adcount","DictionaryDecoder::Filter",43.22)):
            sums=lambda key: sum(int(v[key]) for v in rows if v["case"]==name)
            self.assertAlmostEqual(100*sums(symbol)/sums("main_dispatches"),want,places=2)

    def test_replay(self):
        replay=r.checked(source=r.OUT/"replay")
        self.assertEqual(replay["sizes"],self.data["sizes"])
        initial=self.data["cases"]
        cases=replay["cases"]
        self.assertEqual(list(initial),list(cases))
        for key,v in cases.items():
            self.assertEqual(v["native"],initial[key]["native"])
        for trial in cases["join-taxi"]["trials"]:
            self.assertLess(trial["duck"]["total"],trial["sql"]["total"])
        def total(engine):
            return sum(v["avg"][engine]["total"] for key,v in cases.items() if key.startswith("join-"))
        self.assertAlmostEqual(total("duck")/total("sql"),1.896962,places=6)
        for engine,worst in (("duck",2.69),("sql",0.91)):
            change=max(abs(v["avg"][engine]["total"]/initial[k]["avg"][engine]["total"]-1)
                       for k,v in cases.items())
            self.assertAlmostEqual(100*change,worst,places=2)


if __name__=="__main__":
    if not __debug__: sys.exit("Enable assertions")
    main()
