"""Reject incomplete, unpaired and resource-inconsistent benchmark claims."""

import json
import unittest
from copy import deepcopy
from unittest.mock import Mock

from qa_join_report import report as local_report
from qa_join_study import STOP, await_capacity
from qa_join_work import audit_work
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
from qa_text_report import audit as audit_strings
from qa_text_report import dashboard as string_report


class ReceiptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = read()
        cls.report = dashboard()

    def test_existing_dashboard(self):
        self.assertEqual(
            self.report, json.loads(DASHBOARD.read_bytes())["analytics"]["study"]
        )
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
        self.assertEqual(
            report, json.loads(DASHBOARD.read_bytes())["analytics"]["lineitem"]
        )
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

    def test_local_joins(self):
        local = local_report()
        self.assertEqual(
            local, json.loads(DASHBOARD.read_bytes())["analytics"]["local"]
        )
        self.assertEqual(local["metrics"]["timed"], 50)
        self.assertEqual(local["cases"]["q12"]["result"], 2)
        self.assertEqual(local["cases"]["q12"]["groups"], 120)
        self.assertEqual(local["cases"]["q12"]["build"], 6552396)
        self.assertEqual(local["cases"]["q12"]["data"], 48168472)
        self.assertEqual(local["cases"]["local_q1"]["build"], 0)
        for case in local["cases"].values():
            self.assertEqual(
                case["zero_wins"],
                sum(
                    z < d
                    for z, d in zip(
                        case["zero"]["times"], case["duckdb"]["times"], strict=True
                    )
                ),
            )

    def test_strings(self):
        report = string_report()
        self.assertEqual(
            report, json.loads(DASHBOARD.read_bytes())["analytics"]["strings"]
        )
        self.assertEqual(report["timed"], 3588)
        self.assertEqual(report["warmups"], 432)
        self.assertEqual(report["host"]["starts"], 658)
        self.assertEqual(report["positions"], [1.764, 1.077, 1.012])
        self.assertEqual(len(report["cases"]), 56)
        for run in ("membership-first", "membership"):
            for key in ("q12", "alternate", "all"):
                item = report["cases"][run + "-" + key]
                self.assertEqual(item["rounds"], 8)
                self.assertEqual((len(item["ms"]), len(item["cpu"])), (4, 4))
                self.assertNotIn("next", item)
        self.assertEqual(report["cases"]["zstd-q21"]["rounds"], 12)
        self.assertNotIn("next", report["cases"]["snappy-q21"])
        self.assertIn("next", report["cases"]["original-q37"])
        self.assertIn("mirror", report["cases"]["original-q6"])
        self.assertEqual(report["cases"]["original-q38"]["mirror_slower"], 6)
        group = report["cases"]["keys-repeated"]
        self.assertIn("First-pass worker time went from 59.4 to 40.5 ms", group["note"])
        self.assertIn(
            "Second-pass worker time went from 59.1 to 40.1 ms", group["next_note"]
        )
        self.assertEqual(
            {k for k, c in report["cases"].items() if "followup" in c},
            {"original-q38", "original-q37", "original-q6", "original-q15"},
        )
        # Keep all human-readable elapsed-time rows in sync. Check the
        # tables as multisets, including the controls that moved backwards.
        rows = []
        for line in (RESULTS / "strings.md").read_text().splitlines():
            cells = [n.strip().replace(",", "") for n in line.split("|")[2:-1]]
            if (
                line.startswith("| ")
                and len(cells) in (3, 4, 6)
                and cells[0][:1].isdigit()
            ):
                rows.append(cells)
        expected = []
        for name, case in report["cases"].items():
            panel = case["panel"]
            if panel in ("snappy", "repeat-snappy"):
                continue
            if panel in ("membership-first", "membership"):
                expected.append(case["ms"])
            elif panel in ("zstd", "repeat-zstd"):
                metric = "ms" if panel == "zstd" else "next"
                companion = report["cases"][name.replace("zstd", "snappy")]
                expected.append(companion[metric] + case[metric])
            else:
                expected.append(case["ms"] + case["next"])
                if panel == "original":
                    expected.append(case["mirror"])
                    if "followup" in case:
                        expected.append(case["followup"])
        self.assertCountEqual(rows, [[f"{v:.1f}" for v in row] for row in expected])

    def test_reject_string_changes(self):
        for panel, changes in {
            "membership": {
                "different host check": lambda d, s, r: s["host"].update(
                    disk_gib=s["host"]["disk_gib"] + 1
                ),
                "wrong sequence": lambda d, s, r: s["trials"].reverse(),
                "missing reference": lambda d, s, r: s["trials"].pop(),
                "reused trial": lambda d, s, r: d["setup"].update(seed=345296),
                "unverified image": lambda d, s, r: r["stats"].update(image="f" * 64),
            },
            "followup": {
                "short follow-up": lambda d, s, r: d["setup"].update(reps=6),
            },
            "mirror": {
                "same order twice": lambda d, s, r: s["trials"].reverse(),
            },
            "direct": {
                "excess swap": lambda d, s, r: s["host"].update(swap_bytes=33 << 20),
                "missing round": lambda d, s, r: d["samples"].pop(),
                "extra CPU": lambda d, s, r: d["setup"]["limits"].update(
                    affinity=[0, 1]
                ),
                "changed binary": lambda d, s, r: d["setup"]["readers"].update(
                    text="a" * 64
                ),
                "different SQL": lambda d, s, r: d["setup"]["answers"]["q13"].update(
                    sql=""
                ),
                "different page": lambda d, s, r: d["setup"]["files"][
                    "snappy-19.parquet"
                ].update(pages=""),
                "wrong key": lambda d, s, r: r["answer"][0].__setitem__(1, "a" * 64),
                "wrong rank": lambda d, s, r: r["answer"][0].__setitem__(0, -1),
                "changed order": lambda d, s, r: s["trials"].reverse(),
            },
            "keys": {
                "wrong merge": lambda d, s, r: r["answer"].update(exact="0" * 64),
                "over cap": lambda d, s, r: r.update(peak_so_far=513 << 20),
                "shorter scan": lambda d, s, r: r["stats"].update(groups=15),
                "smaller output": lambda d, s, r: r["stats"].update(partial_bytes=1),
                "changed worker": lambda d, s, r: r["stats"].update(assignment="other"),
                "host pressure": lambda d, s, r: s["host"].update(swap_bytes=1 << 30),
                "first pass twice": lambda d, s, r: s.update(run=0),
            },
        }.items():
            receipt = read(RESULTS / f"strings-{panel}.json.gz")
            for label, change in changes.items():
                with self.subTest(panel=panel, label=label):
                    d = deepcopy(receipt)
                    s = next(
                        s
                        for s in d["samples"]
                        if s["round"]
                        and (
                            s.get("run") == 2
                            if panel in ("mirror", "followup")
                            else s.get("run") == 1
                            if panel in ("keys", "membership")
                            else s["key"] == "q13"
                        )
                    )
                    engines = ("equal",) if panel == "membership" else ("keys", "text")
                    r = next(r for r in s["trials"] if r["engine"] in engines)
                    change(d, s, r)
                    with self.assertRaises(ValueError):
                        audit_strings(panel, d)

    def test_reject_local_changes(self):
        evidence = read(RESULTS / "local.json.gz")
        for label, change in {
            "changed priority count": lambda d, z: z["answer"][0].__setitem__(1, 6203),
            "wrong lookup side": lambda d, z: z["stats"]["build"].update(rows=6001215),
            "different input size": lambda d, z: z["stats"]["probe"].update(
                source_bytes=1
            ),
            "build outside clock": lambda d, z: z["stats"]["build"].update(
                feed_ns=z["wall_ns"]
            ),
            "over cap": lambda d, z: z.update(peak_so_far=513 << 20),
            "boundary bypass": lambda d, z: d["boundary"][1]["stats"]["build"].update(
                rows=0
            ),
            "incomplete read budget": lambda d, z: z["stats"].update(
                data_bytes=41616076
            ),
            "corrupt SQL": lambda d, z: z.update(statement="0" * 64),
            "wrong index": lambda d, z: z["stats"]["probe"].update(index_gets=4),
            "different statement": lambda d, z: d["fixture"]["oracle"]["q12"].update(
                sql="x"
            ),
            "missing pair": lambda d, z: d["rows"].pop(),
            "different affinity": lambda d, z: d["rows"][1]["limits"].update(
                affinity=[0, 1]
            ),
            "more RAM": lambda d, z: z["limits"].update({"memory.max": "max"}),
            "bad preflight": lambda d, z: z["host"].update(pressure=3),
            "spill": lambda d, z: z["stats"].update(worker_spill=1),
            "unexpected network": lambda d, z: z["limits"].update(
                network=["lo", "eth0"]
            ),
            "small lookup returned data": lambda d, z: d["control"].update(output=12),
            "wrong memory step": lambda d, z: d["boundary"][0].update(limit=35),
        }.items():
            with self.subTest(label):
                d = deepcopy(evidence)
                z = next(
                    r for r in d["rows"] if r["engine"] == "zero" and r["case"] == "q12"
                )
                change(d, z)
                with self.assertRaises(ValueError):
                    local_report(d)

    def test_order_work(self):
        counts = audit_work()
        self.assertEqual(
            counts, json.loads(DASHBOARD.read_bytes())["analytics"]["work"]
        )
        self.assertEqual(counts["filtered_probes"]["q12"], 30_988)
        self.assertLess(counts["filtered_comparisons"]["q12"], counts["comparisons"])
        source = json.loads((RESULTS / "join-work.json").read_bytes())
        for label, change in {
            "omitted bucket": lambda r: r["histogram"][0].__setitem__(1, 1),
            "unfiltered visits": lambda r: r["work"].update(comparisons=1),
            "changed filter": lambda r: r["histogram"][-1].__setitem__(3, 1),
        }.items():
            with self.subTest(label):
                record = deepcopy(source)
                change(record)
                with self.assertRaises(ValueError):
                    audit_work(record)

    def test_capacity_wait(self):
        pace = Mock()
        pace.wait.side_effect = [ValueError(STOP), None]
        await_capacity(pace)
        self.assertEqual(pace.wait.call_count, 2)
        for reason, calls in [
            (STOP, 6),
            ("critical or unknown Mac memory pressure", 1),
            ("Mac free space reserve", 1),
        ]:
            with self.subTest(reason):
                pace.wait.reset_mock()
                pace.wait.side_effect = ValueError(reason)
                with self.assertRaises(ValueError):
                    await_capacity(pace)
                self.assertEqual(pace.wait.call_count, calls)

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
            "uncounted bytes": lambda d: d["rows"][0]["storage"]["totals"][
                "data"
            ].update(size=1),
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
            "wrong aggregate": lambda d: d["rows"][0]["averages"].__setitem__(
                0, -123456.7
            ),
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
