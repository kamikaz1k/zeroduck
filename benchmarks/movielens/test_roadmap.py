"""Offline checks for the roadmap, the numbers it quotes and both export modes."""

import json
import re
import runpy
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import live
import roadmap

ROOT = roadmap.ROOT
RESULTS = ROOT / "benchmarks/results"


def read_data(page):
    match = re.search(r'<script type="application/json" id="data">(.*?)</script>', page)
    return json.loads(match.group(1))


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(roadmap.SOURCE.read_text())
        self.items = roadmap.validate(self.plan)

    def test_anchors_and_sources(self):
        report = (roadmap.BASE / "index.html").read_text()
        for path, anchor, _ in self.plan["sources"].values():
            self.assertTrue((ROOT / path).is_file(), path)
            if anchor:
                self.assertIn(f'id="{anchor}"', report)
        self.assertIn('href="/movielens/plan"', report)
        self.assertTrue(any(self.plan["focus"] in change["items"] for change in self.plan["changes"]))

    def test_duplicate_task(self):
        self.items["S01"]["id"] = "S02"
        with self.assertRaisesRegex(ValueError, "duplicate"):
            roadmap.validate(self.plan)

    def test_cycle(self):
        self.items["S01"]["needs"] = ["S02"]
        self.items["S02"]["needs"] = ["S01"]
        with self.assertRaisesRegex(ValueError, "cyclic"):
            roadmap.validate(self.plan)

    def test_unknown_dependency(self):
        self.items["S02"]["needs"] = ["unknown"]
        with self.assertRaisesRegex(ValueError, "unknown"):
            roadmap.validate(self.plan)

    def test_incomplete_evidence(self):
        self.items["A12"]["needs"] = []
        self.items["A12"]["state"] = "verified"
        self.plan["tpch"]["verified"] = list(range(1, 22))
        with self.assertRaisesRegex(ValueError, "incomplete TPC-H"):
            roadmap.validate(self.plan)

    def test_unverified_prerequisite(self):
        self.items["S01"]["state"] = "partial"
        self.items["S02"].update(state="verified", needs=["S01"])
        with self.assertRaisesRegex(ValueError, "unverified dependency"):
            roadmap.validate(self.plan)

    def test_tpc_h_reference_is_separate(self):
        data = json.loads((RESULTS / "tpch/sf1-reference.json").read_text())
        self.assertEqual({r["query"] for r in data["queries"]}, set(range(1, 23)))
        self.assertEqual(data["scale_factor"], 1)
        self.plan["tpch"]["batches"][0][1].append(6)
        with self.assertRaisesRegex(ValueError, "every TPC-H query"):
            roadmap.validate(self.plan)

    def test_local_sql_scope(self):
        cases = (ROOT / "benchmarks/sql/cases.tsv").read_text().splitlines()
        expected = Counter(row.split("\t")[1] for row in cases)
        cli = (RESULTS / "sql-compact/checks/shared-cli.log").read_text().splitlines()
        self.assertEqual(len(expected), 18)
        self.assertEqual(Counter(row.split()[2] for row in cli[1:-1]), expected + expected)
        self.assertEqual(cli[-1], "verified 36 one-shot queries and 36 REPL queries")

    def test_distributed_work_is_open(self):
        self.assertEqual(self.items["S13"]["state"], "verified")
        data = json.loads((RESULTS / "scatter/measurements.json").read_text())
        count = sum(len(row["trials"]) for row in data.values())
        self.assertIn(f"{count} timed cases", self.items["S13"]["pass"])
        self.assertEqual(self.items["S14"]["state"], "partial")
        self.assertTrue({"S13", "S14"} <= set(self.items["S12"]["needs"]))
        self.assertEqual(self.items["S12"]["state"], "partial")
        self.assertIn("V01", self.items["S12"]["needs"])
        self.assertIn("S10", self.items["S12"]["needs"])
        self.assertIn("DuckDB", self.items["S12"]["pass"])

    def test_worker_plan_uses_current_read_path(self):
        report = json.loads((RESULTS / "movielens/status.json").read_bytes())
        self.assertEqual(self.plan["headline"], report["goal"])
        data = report["exchange"]
        self.assertIn(f"{data['indexed']['count']} indexed", self.items["S14"]["today"])
        single, = (r for r in data["serial"] if r["tag"] == "zi" and r["case"] == "selective")
        workers, = (
            r for r in data["reads"] if r["tag"] == "zi" and r["case"] == "selective"
            and r["handoff"] == "direct" and r["codec"] == "raw" and r["readers"] == 4
        )
        note = self.items["S17"]["today"]
        for row in (single, workers):
            self.assertIn(f"{row['ms'] / 1000:.2f} s", note)
        self.assertEqual(single["gets"], workers["traffic"]["gets"])
        self.assertEqual(workers["traffic"]["puts"], 0)
        self.assertIn(f"{single['gets']} GETs and zero PUTs", note)

    def test_pool_restarts(self):
        state=json.loads((RESULTS/"movielens/status.json").read_bytes())
        table=state["ledger"]
        self.assertEqual(set(table),{r+"-"+e for r in ("lambda","pod") for e in ("zero","duckdb")})
        for row in table.values():
            self.assertEqual(row["first"]["held_bytes"],75744)
            self.assertEqual((row["planned"]["calls"],row["stopped"]["calls"]),(13,13))
            self.assertEqual(row["reps"],20)
        self.assertTrue(any("896" in c["title"] for c in self.plan["changes"]))
        html=(roadmap.BASE/"index.html").read_text()
        for name in ("ledgerLink","poolLedger","ledgerEngine","ledgerRuntime","ledgerStep","ledgerStats","ledgerTimes"):
            self.assertIn(f'id="{name}"',html)

    def test_local_platform_evidence(self):
        data=json.loads((RESULTS/"platforms/summary.json").read_bytes())
        report=json.loads((RESULTS/"movielens/status.json").read_bytes())
        self.assertEqual(data,report["platforms"])
        self.assertTrue(all(self.items[k]["state"]=="partial" for k in ("S12","S14","S15","S16","S17")))
        note=self.items["S17"]["today"]
        rows=data["shared"]["lambda-zero-light"]
        for key in ("one-query","round-robin"):
            self.assertIn(f'{round(rows[key]["short"]["p95"])}',note)
        self.assertTrue(any(f'{data["overlap"]:,} overlapping' in c["title"] for c in self.plan["changes"]))
        html=(roadmap.BASE/"index.html").read_text()
        for key in ("platforms","queueLink","sharedQueue","sharedMode","poolDirectory","sharedLink","poolFailure","poolRuntime"):
            self.assertEqual(html.count(f'id="{key}"'),1,key)
        self.assertIn("#platforms details",html)

    def test_isolated_evidence_and_links(self):
        saved = json.loads((RESULTS / "elastic/measurements.json").read_bytes())
        count = sum(len(saved[k]) for k in ("serial", "trials", "encoding", "pages"))
        self.assertTrue(any(f"{count} R2 timings" in c["title"] for c in self.plan["changes"]))
        self.assertEqual(self.plan["sources"][self.items["S12"]["source"]][1], "exRecovery")
        self.assertEqual(self.plan["sources"][self.items["S14"]["source"]][1], "exchange")
        static = (roadmap.BASE / "index.html").read_text().split("</main>")[0]
        ids = re.findall(r' id="([^"]+)"', static)
        self.assertEqual(len(ids), len(set(ids)))
        for name in ("exchange", "exReads", "exRoute", "exReadRows", "exIllustration", "exWindows", "exRecovery", "exSerial", "exPacking"):
            self.assertIn(name, ids)
        self.assertIn("zero writes", self.items["S14"]["today"])
        self.assertIn('id="exRoute"><option value="direct"',static)
        self.assertIn("R2", self.items["S14"]["today"])
        replay = saved["recovery"]["recovered"]["traffic"]["data"]["rx"]
        self.assertIn(f"{replay:,}", self.items["S12"]["today"])

    def test_incomplete_run_cannot_be_displayed_as_verified(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(roadmap, "RECORD", Path(tmp) / "record.json"):
            for value in (
                None,
                "{",
                json.dumps({"profile": "full", "complete": False, "log": "private-log"}),
            ):
                if value is not None:
                    roadmap.RECORD.write_text(value)
                page, _ = roadmap.render()
                self.assertIsNone(read_data(page.decode())["evidence"])
                self.assertNotIn(b"private-log", page)
                self.assertIn(b'id="nav-checks"', page)

    def test_writer_and_layout_limits(self):
        # These two limits are easy to confuse. The tighter fetch budget wins
        # during inventory capture. A 64-bit per-file mask is a separate limit.
        budget = runpy.run_path(str(ROOT / "benchmarks/census/ice_limits.py"))["DEFAULT"]
        limit = min(budget.files, budget.fetch_files)
        pages = runpy.run_path(str(ROOT / "benchmarks/remote_stream/r2_pages.py"))
        self.assertEqual(limit, 4096, "refresh the S01 example and snapshot-size selector")
        self.assertIn(f"{limit:,}", self.items["S01"]["today"])
        self.assertIn(f"{pages['DATA_CAP'] // 1_000_000} MB", self.items["S06"]["today"])
        self.assertIn(f"{pages['GROUP_CAP'] >> 20} MiB", self.items["S06"]["today"])
        self.assertIn("64 row groups", self.items["S06"]["today"])

    def test_evidence(self):
        data = json.loads((RESULTS / "remote_stream/measurements.json").read_text())
        c, m = data["census"], data["model"]
        count = sum(
            map(
                len,
                (
                    c["trials"],
                    c["defaults"],
                    c["ranged"],
                    m["trials"],
                    m["dense"],
                    data["unique"]["trials"],
                    data["capacity"]["trials"],
                ),
            )
        )
        self.assertIn(f"{count} R2 comparisons", self.items["V05"]["pass"])
        plan = data["capacity"]["planner"]
        self.assertEqual(plan["engine"], "plan")
        self.assertNotIn("answer", plan)
        self.assertIn(f"{plan['files'] / 1e6:g} million", self.items["S09"]["today"])
        self.assertIn(f"{plan['groups'] / 1e6:g} million", self.items["S09"]["today"])
        self.assertIn(f"{plan['host_kib'] / 1024:.1f} MiB", self.items["S09"]["pass"])
        rows = data["unique"]["ref"]["cases"]["distinct"]["answer"]["rows"]
        self.assertIn(f"{rows:,}", self.items["S10"]["pass"])

    def test_plan_revision_and_safe_embedding(self):
        page, rev = roadmap.render()
        self.assertEqual(roadmap.render(), (page, rev))
        self.assertIn(rev, page.decode())
        self.assertTrue(read_data(page.decode())["live"])
        self.assertNotIn("__ROADMAP_", page.decode())
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "edited.json"
            title = 'An ordinary comparison </script> with "quotes" & <br>'
            self.plan["headline"] = title
            source.write_text(json.dumps(self.plan))
            with patch.object(roadmap, "SOURCE", source):
                edited, changed = roadmap.render()
            self.assertNotEqual(rev, changed)
            self.assertNotIn(title, edited.decode())
            self.assertEqual(read_data(edited.decode())["headline"], title)

    def test_disk_reading_is_live_only(self):
        with patch.object(live.os,"statvfs") as space:
            space.return_value.f_bavail = 46 * 1024 * 256
            space.return_value.f_frsize = 4096
            first = json.loads(live.report_payload(""))
            self.assertEqual(first["progress"]["freeGiB"], 46)
            space.return_value.f_bavail = 7 * 1024 * 256
            refreshed = json.loads(live.report_payload("since=" + first["token"]))
            self.assertTrue(refreshed["unchanged"])
            self.assertEqual(refreshed["progress"]["freeGiB"], 7)
            space.side_effect = OSError("no disk sample")
            fallback = json.loads(live.report_payload("since=" + first["token"]))
            self.assertNotIn("freeGiB", fallback["progress"])
        self.assertNotIn("freeGiB", live.snapshot()["progress"])

    def test_both_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "review page.html"
            report = Path(tmp) / "review page-benchmarks.html"
            live.export_plan(target)
            data = read_data(target.read_text())
            self.assertFalse(data["live"])
            self.assertEqual(data["report"], "review%20page-benchmarks.html")
            self.assertIn('href="review%20page.html"', report.read_text())
            self.assertIn('id="frozen"', report.read_text())
            live.export(report)
            self.assertNotIn('href="/movielens/plan"', report.read_text())


if __name__ == "__main__":
    unittest.main()
