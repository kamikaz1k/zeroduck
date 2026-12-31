"""Reject incomplete, unpaired and resource-inconsistent benchmark claims."""

import json
import unittest
from copy import deepcopy

from qa_pages import estimate, ranges
from qa_report import (
    DASHBOARD,
    ENGINES,
    LABELS,
    RESULTS,
    SCHEDULE,
    SF1_LABELS,
    dashboard,
    read,
    sf1,
    summarize,
)


class ReceiptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = read()
        cls.report = dashboard()

    def test_existing_dashboard(self):
        self.assertEqual(self.report, json.loads(DASHBOARD.read_bytes())["analytics"]["study"])
        self.assertEqual(set(self.report["cases"]), set(LABELS))
        self.assertEqual(len(self.evidence["rows"]), len(SCHEDULE) * len(ENGINES) * 4)
        self.assertEqual(self.report["metrics"]["object_writes"], 0)
        self.assertEqual(self.report["cases"]["missing"]["data"], 0)
        sales = self.report["cases"]["sales"]
        self.assertEqual(sales["hits"], 2 * sales["groups"])
        self.assertLess(sales["groups"], sales["total"])
        self.assertEqual(self.report["cases"]["accounts"]["zero"]["spill"], 0)
        self.assertGreater(self.report["cases"]["spill"]["zero"]["spill"], 0)

    def test_three_rounds(self):
        history = self.report["history"]
        self.assertEqual(len(history), 3)
        self.assertNotIn("witness", read(RESULTS / "initial.json.gz"))
        for name, case in self.report["cases"].items():
            for engine in ENGINES:
                self.assertEqual(history[-1]["ms"][name][engine], case[engine]["ms"])
        for metric in ("geomean", "sum_ratio"):
            self.assertEqual(self.report["metrics"][metric], history[-1][metric])
        self.assertEqual([h["sum_ratio"] for h in history[:2]], [1.547, 1.465])

    def test_lineitem(self):
        report = sf1()
        self.assertEqual(report, json.loads(DASHBOARD.read_bytes())["analytics"]["lineitem"])
        self.assertEqual(set(report["cases"]), set(SF1_LABELS))
        self.assertEqual(report["metrics"]["timed"], 40)
        self.assertEqual(report["metrics"]["object_writes"], 0)
        for name, case in report["cases"].items():
            self.assertEqual(case["zero"]["spill"], 0)
            self.assertEqual(case["total"], 96)
            if name != "one_day":
                self.assertEqual(case["reads"], 6_001_215)
        self.assertEqual(report["cases"]["q1"]["result"], 4)
        self.assertEqual(report["cases"]["q6"]["result"], 1)

    def test_lineitem_rejections(self):
        evidence = read(RESULTS / "lineitem.json.gz")
        for name, fn in {
            "wrong cents": lambda d: d["rows"][0].update(exact="0" * 64),
            "wrong average": lambda d: d["profiles"][0]["averages"].__setitem__(2, 1.0),
            "forged reference": lambda d: d["witness"]["q6"].update(exact="0" * 64),
            "missing worker": lambda d: d["rows"][0]["meters"].pop(),
            "changed input": lambda d: d["source"]["lineitem"]["meta"].update(size=1),
            "skipped groups": lambda d: d["rows"][0].update(groups=95),
            "wrong key": lambda d: d["rows"][0].update(key_count=1),
            "no proof of date lookup": lambda d: next(
                r for r in d["rows"] if r["name"] == "one_day"
            ).update(pruned=False),
            "uncounted bytes": lambda d: d["rows"][0]["storage"]["totals"]["data"].update(
                size=1
            ),
            "worker pairs reordered": lambda d: d["rows"].reverse(),
            "remote write": lambda d: d["profiles"][1].update(object_writes=1),
            "local spill": lambda d: d["rows"][0].update(worker_spill=2),
            "missing run": lambda d: d["rows"].pop(),
        }.items():
            with self.subTest(name):
                d = deepcopy(evidence)
                fn(d)
                with self.assertRaises(ValueError):
                    summarize(d, lineitem=True)

    def test_partial_page_estimate(self):
        # Required dictionary, a gap, unaligned column pages, and a hit
        # exactly at a page boundary. Each projected byte is charged once.
        chunks = [[4, 84, [[10, 0], [30, 4], [40, 6]]], [84, 98, [[8, 7], [6, 3]]]]
        self.assertEqual(ranges(chunks, [(4, 7)], 0), (2, 58))
        self.assertEqual(ranges(chunks, [(4, 7)], 30), (1, 88))
        self.assertEqual(ranges(chunks, [(4, 7), (4, 10)], 0), (2, 64))
        for k in ("features", "cells"):
            case = self.report["cases"][k]
            model = case["pages"]
            self.assertLess(model["bytes_0"], model["bytes_65536"])
            self.assertLess(model["bytes_65536"], case["data"])
            self.assertGreater(model["gets_0"], model["gets_65536"])
            self.assertGreater(model["gets_65536"], case["gets"] - case["index_gets"])
        pages = read(RESULTS / "layout.json.gz")
        pages[0][1][0][2]["cells"][0] = -1
        with self.assertRaises(ValueError):
            estimate(pages, self.evidence)

    def test_reject_changed_results(self):
        for name, fn in {
            "missing": lambda d: d["rows"].pop(),
            "missing bypass": lambda d: d["bypass"].pop(),
            "unvalidated bypass": lambda d: d["bypass"][0].update(pruned=True),
            "wrong aggregate": lambda d: d["rows"][0]["averages"].__setitem__(0, -123456.7),
            "wrong nullability": lambda d: d["witness"]["accounts"]["averages"].pop(),
            "order": lambda d: d["rows"].reverse(),
            "omitted profile": lambda d: d["profiles"].pop(),
            "meter included": lambda d: d["rows"][0].update(profile={}),
            "denominator": lambda d: d["nodes"]["cap"].update(cpu=2),
            "snapshot": lambda d: d["source"]["sales"]["meta"].update(rows=9),
            "unexpected origin": lambda d: d["nodes"]["mirror"].update(read_only=False),
            "on-disk fixture": lambda d: d["nodes"]["mirror"].update(host_binds=1),
            "unpaired": lambda d: d["rows"][0]["storage"].update(ranges="0" * 64),
            "deployed program": lambda d: d["rows"][1].update(image="1" * 64),
            "wrong result": lambda d: d["rows"][0].update(exact="2" * 64),
            "wrong reference": lambda d: d["rows"][1].update(expected="2" * 64),
            "request counts": lambda d: d["rows"][0].update(index_gets=101),
            "object write": lambda d: d["rows"][0].update(object_writes=1),
            "swap": lambda d: d["rows"][0]["mac"].update(swap_bytes=129 << 20),
            "over memory": lambda d: d["rows"][1]["meters"][0].update(peak_kib=300000),
            "unreported scratch": lambda d: d["profiles"][0].update(merge_spill=0),
            "network": lambda d: [m.update(tx=0) for m in d["rows"][0]["meters"]],
            "storage budget": lambda d: d["rows"][0]["budget"].update(scratch_mib=4000),
            "overlapping profiles": lambda d: d["profiles"][1].update(engine="zero"),
        }.items():
            with self.subTest(name):
                d = deepcopy(self.evidence)
                fn(d)
                with self.assertRaises(ValueError):
                    summarize(d)


if __name__ == "__main__":
    unittest.main()
