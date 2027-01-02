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
        def unique(pairs):
            self.assertEqual(len(pairs), len(dict(pairs)), "duplicate key in ROADMAP.json")
            return dict(pairs)

        json.loads(roadmap.SOURCE.read_text(), object_pairs_hook=unique)
        source = self.plan["sources"][self.items["S18"]["source"]]
        self.assertEqual(source[1], "spillSQL")
        report = (roadmap.BASE / "index.html").read_text()
        for path, anchor, _ in self.plan["sources"].values():
            self.assertTrue((ROOT / path).is_file(), path)
            if anchor:
                self.assertIn(f'id="{anchor}"', report)
        self.assertIn('href="/movielens/plan"', report)
        self.assertTrue(any(self.plan["focus"] in change["items"] for change in self.plan["changes"]))

    def test_single_node_measurements(self):
        page = roadmap.render()[0].decode()
        runs = json.loads((RESULTS / "single_node/history.json").read_bytes())
        self.assertEqual(read_data(page)["singleNode"], runs)
        cloud = json.loads((RESULTS / "hosted/history.json").read_bytes())
        self.assertEqual(read_data(page)["cloudNode"], cloud)
        self.assertEqual(set(read_data(page)["joinCheck"]), {"wide", "fast", "archive"})
        self.assertIn('id="snJoins"', page)
        self.assertIn('id="snStrategies"', page)
        self.assertIn('id="snPartition"', page)
        self.assertIn('snPartitionCase', page)
        self.assertIn('snPartitionStat', page)
        partitioned = read_data(page)["partitionCheck"]
        latest = json.loads((RESULTS / "partitioned/summary.json").read_bytes())
        for k in ("stress", "startup", "sizes", "total"):
            self.assertEqual(partitioned[k], latest[k])
        self.assertEqual(set(partitioned["repeats"]), set(latest["recheck"]))
        for k, pair in partitioned["repeats"].items():
            for stage, label in (("first", "archive"), ("repeat", "recheck")):
                for m in ("ms", "cpuMs"):
                    self.assertEqual(pair[stage][m], latest[label][k][m])
        self.assertIn("snRetestCase", page)
        self.assertEqual(set(partitioned["stress"]), {"ordered", "permuted", "groups", "repeated", "larger"})
        self.assertIn('id="snSpill"', page)
        self.assertIn('snSpillCase', page)
        spill = read_data(page)["spillCheck"]
        summary = json.loads((RESULTS / "external/summary.json").read_bytes())
        self.assertEqual(spill["all"]["ms"], summary["aggregate"]["all"]["ms"])
        self.assertEqual(spill["all"]["count"], 36)
        self.assertEqual(spill["distinct-68m"]["rounds"], 1)
        self.assertNotIn("adaptive", spill["million"]["ms"])
        self.assertIn("adaptive", spill["million-scalar"]["ms"])
        self.assertEqual(set(spill["open"]["ms"]), {"external", "adaptive", "duck", "ice"})
        for key, row in spill.items():
            self.assertTrue({"external", "duck", "ice"} <= row["ms"].keys())
            if "localMiB" in row:
                self.assertEqual(set(row["ms"]), set(row["localMiB"]))
            self.assertIn(key + ":", page.replace('"', ''))
        self.assertIn('snStrategyCase', page)
        checks = read_data(page)["strategyCheck"]
        self.assertEqual(len(checks), 18)
        self.assertEqual(set(checks["join-nation10"]), set(checks["wide"]))
        self.assertEqual(set(checks["wide"]), {"baseline","adaptive","general","shared","duck","ice"})
        self.assertEqual(set(checks["adgroups"]), {"baseline","adaptive","general","duck","ice"})
        self.assertNotIn("baseline", checks["build-next/groups"])
        self.assertEqual(set(checks["open"]), {"zero","launcher","duck","ice"})
        self.assertIn('snJoinSuite', page)
        self.assertIn('href="#node"', page)
        self.assertIn('id="panel-node"', page)
        self.assertIn('Cold startup', page)
        self.assertIn('Existing session', page)
        self.assertIn('Show command times', page)
        self.assertNotIn('/* node.js */', page)
        self.assertNotIn('/* node.css */', page)

    def test_duplicate_task(self):
        self.items["S01"]["id"] = "S02"
        with self.assertRaisesRegex(ValueError, "duplicate"):
            roadmap.validate(self.plan)

    def test_boundaries(self):
        report = runpy.run_path(str(ROOT / "benchmarks/analytics/qa_capacity_report.py"))
        self.assertEqual(report["evidence"](), self.plan["boundaries"])
        for group in self.plan["boundaries"]["groups"]:
            self.assertIn(group["id"], self.items)
        page = roadmap.render()[0].decode()
        self.assertIn('href="#limits"', page)
        self.assertIn('id="guardQuery"', page)
        self.assertIn('id="limitSlice"', page)
        self.assertIn('id="entryPoints"', page)
        self.assertIn("b.register", page)
        self.plan["boundaries"]["register"][0]["coverage"] = "missing"
        with self.assertRaisesRegex(ValueError, "invalid capacity register"):
            roadmap.validate(self.plan)
        self.assertIn('id="limitRows"', page)
        self.assertIn("Iceblood", page)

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

    def test_local_start_does_not_verify_a_partial_prerequisite(self):
        self.plan["focus"] = "S20"
        item = self.items["S20"]
        self.assertEqual(item["state"], "partial")
        self.assertEqual(self.items["S17"]["state"], "partial")
        self.assertIn("5,200", item["startWith"]["S17"])
        roadmap.validate(self.plan)
        item["state"] = "verified"
        with self.assertRaisesRegex(ValueError, "unverified dependency"):
            roadmap.validate(self.plan)
        item["state"] = "open"
        self.items["S17"]["state"] = "open"
        with self.assertRaisesRegex(ValueError, "next item blocked"):
            roadmap.validate(self.plan)

    def test_local_start_requires_specific_evidence(self):
        self.plan["focus"] = "S20"
        for start in ({}, {"S17": ""}, {"S01": "unrelated"}, ["S17"]):
            self.items["S20"]["startWith"] = start
            with self.subTest(start=start), self.assertRaises(ValueError):
                roadmap.validate(self.plan)

    def test_tpc_h_reference_is_separate(self):
        data = json.loads((RESULTS / "tpch/sf1-reference.json").read_text())
        self.assertEqual({r["query"] for r in data["queries"]}, set(range(1, 23)))
        self.assertEqual(data["scale_factor"], 1)
        results = json.loads((RESULTS / "movielens/status.json").read_bytes())
        pool = results["analytics"]["lineitem"]["cases"]
        local = results["analytics"]["local"]["cases"]
        self.assertEqual({k for k in pool if re.fullmatch(r"q[0-9]+", k)}, {"q1","q6"})
        cases = {k.removeprefix("local_"): c for k, c in local.items()}
        verified = sorted(int(k[1:]) for k in cases if re.fullmatch(r"q[0-9]+", k))
        self.assertEqual(self.plan["tpch"]["verified"], verified)
        for n in verified:
            self.assertEqual(cases[f"q{n}"]["result"], data["queries"][n - 1]["answer_rows"])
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

    def test_proposed_priorities(self):
        entries = self.plan["priorities"]
        self.assertEqual(entries[0]["id"], self.plan["focus"])
        report = json.loads((RESULTS / "movielens/status.json").read_bytes())
        for item in entries:
            if item.get("analytics"):
                analytics = report["analytics"]
                case = {**analytics["study"]["cases"], **analytics["lineitem"]["cases"],
                        **analytics["local"]["cases"]}[item["example"]]
                self.assertIn('value="'+item["metric"]+'"',
                              (roadmap.BASE / "index.html").read_text().split('id="qaMetric">')[1].split('</select>')[0])
            elif "capacity" in item:
                study = report["capacity"]["studies"][item["capacity"]]
                case, = (g for g in study["groups"] if g["name"] == item["example"])
            else:
                study = "spill" if item["metric"] == "written" else "rounds"
                case = report[study]["cases"][item["example"]]
            for engine in ("zero", "duckdb"):
                self.assertGreater(case[engine][item["metric"]], 0)
        entries[1] = entries[0]
        with self.assertRaisesRegex(ValueError, "invalid proposed priorities"):
            roadmap.validate(self.plan)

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

    def test_network_recovery_and_scheduling_claims(self):
        report = json.loads((RESULTS / "movielens/status.json").read_bytes())["compute"]
        sizes = {mode: trials["count"] for mode, trials in report["reads"].items()}
        self.assertEqual({k:sizes[k] for k in ("local", "delay", "shared")},
                         {"local":360, "delay":90, "shared":90})
        self.assertIn("540", self.items["S14"]["today"])
        self.assertEqual(report["links"]["count"], 40)
        self.assertTrue(report["links"]["candidate"])
        for engine in ("zero", "duckdb"):
            perf = report["links"]["engines"][engine]
            self.assertEqual(perf["wins"], 10)
            self.assertEqual(round(perf["saved_pct"]), 29)
            scenarios = perf["scenarios"]
            self.assertEqual([s["ms"] for s in scenarios], list(range(0,1501,50)))
            self.assertEqual(scenarios[0]["saved_pct"], perf["saved_pct"])
            self.assertTrue(scenarios[6]["passes"])
            self.assertFalse(scenarios[10]["passes"])
            self.assertEqual(scenarios[-1]["wins"],0)
            for path in ("single", "split"):
                self.assertEqual(perf[path]["gets"], 48)
                self.assertEqual(perf[path]["index"] + perf[path]["parquet"], 101272789)
        self.assertEqual(report["recovery"]["trials"], 12)
        self.assertEqual(report["boundaries"]["kills"], 34)
        self.assertEqual(report["boundaries"]["refused"], 6)
        self.assertEqual(report["boundaries"]["unsent"], {"bytes":76450, "gets":5})
        self.assertEqual(report["repeat"], {
            "trials": 12, "controls": 40, "kills": 34, "recovered": 20,
            "refused": 6, "confirmations": 2,
        })
        self.assertIn("12,011", self.items["S12"]["today"])
        self.assertEqual(set(report["scheduling"]), {"local","shared"})
        self.assertEqual(sum(r["count"] for r in report["scheduling"].values()),5200)
        self.assertEqual(set(report["admission"]), {"local","shared"})
        self.assertEqual(sum(r["count"] for r in report["admission"].values()),3136)
        self.assertEqual(report["timed"], 8916+sizes.get("r2",0))
        self.assertEqual(report["local"]["answers"],8916)
        self.assertEqual(report["local"]["gets"],125724)
        self.assertEqual(report["local"]["storage"],195738075060)
        for trial in report["admission"].values():
            self.assertEqual(len(trial["groups"]),16)
            for key,group in trial["groups"].items():
                self.assertLessEqual(group["maximum"],int(key[-1]))
                self.assertEqual(group["queries"],7*trial["reps"])
                if key.endswith("-2"):
                    trend = group["sensitivity"]
                    self.assertLessEqual(trend["min_pct"],trend["max_pct"])
                    self.assertLessEqual(trend["faster_max"],trial["reps"])
        report_html = (roadmap.BASE / "index.html").read_text()
        plan_html = roadmap.render()[0].decode()
        for section in ("computeReads","computeRecovery","cpMix","cpAdmission"):
            self.assertIn(f'id="{section}"',report_html)
            self.assertIn(f'href="#{section}"',report_html)
        self.assertIn('id="queuePolicy"',plan_html)
        for control in ("quietMinutes", "transitionMinutes", "capacityCost", "reducerCount", "reducerOutput"):
            self.assertEqual(plan_html.count(f'id="{control}"'), 1)
        self.assertIn('id="cpExtra"',report_html)
        self.assertIn("cpTopology",plan_html)
        self.assertIn("cpAdmission",plan_html)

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

    def test_worker_pool_coverage_and_reporting(self):
        status = json.loads((RESULTS / "movielens/status.json").read_bytes())
        operators = status["relations"]
        self.assertEqual((operators["timed"], operators["checks"]), (880, 128))
        link = operators["shared"]
        self.assertEqual((link["timed"], link["checks"], link["repeats"]), (100, 28, 5))
        self.assertEqual(set(link["cases"]), {"old", "new", "skew", "skew-list", "tables"})
        for name, group in link["cases"].items():
            for slot, timed in group.items():
                base = operators["cases"][name][slot]
                self.assertEqual((timed["storage"], timed["rows"]), (base["storage"], base["rows"]))
                self.assertIsNone(timed["p95"])
        self.assertEqual(set(operators["cases"]), set(operators["queries"]))
        self.assertEqual(set(operators["cases"]) - set(operators["first"]), {"tables", "dimension"})
        self.assertEqual(operators["cases"]["dimension"]["zero4"]["rows"], 13)
        self.assertEqual(operators["cases"]["unique"]["duckdb4"]["rows"], 1048577)
        html = (roadmap.BASE / "index.html").read_text()
        choices = html.split('id="opQuery">')[1].split("</select>")[0]
        self.assertCountEqual(re.findall(r'option value="([^"]+)"', choices), operators["queries"])
        for key in ("icePublisher", "peerMerge", "distributedSQL", "stagedSQL", "spillSQL"):
            self.assertEqual(html.count(f'id="{key}"'), 1)
            self.assertIn(f'href="#{key}"', html)
        pool = self.plan["poolCoverage"]
        self.assertEqual(pool["JOIN"], "Keys and counts")
        self.assertEqual(pool["COUNT(DISTINCT)"], "One integer")
        self.assertNotIn("Window functions", pool)
        pool["nonexistent"] = "Yes"
        with self.assertRaisesRegex(ValueError, "invalid worker coverage"):
            roadmap.validate(self.plan)

    def test_large_query_coverage_and_reporting(self):
        history = json.loads((RESULTS / "movielens/status.json").read_bytes())["rounds"]
        cases = history["cases"]
        self.assertEqual(history["independentlyRead"], 409700)
        self.assertEqual(history["total"], sum(2 * x["trials"] for x in cases.values()))
        self.assertEqual((len(cases), history["total"]), (92, 344))
        measured = cases["large-runs"]
        self.assertEqual(measured["count"], "409700")
        for e in ("zero", "duckdb"):
            row = measured[e]
            self.assertEqual((row["tasks"], row["peak"], row["folds"]), (102425, 256, 400))
            self.assertEqual((row["dataGets"], row["indexGets"]), (409700, 26223))
            self.assertEqual(row["opens"], row["tasks"])
            self.assertGreater(row["interfaceTx"], row["total"])
            self.assertLess(
                cases["network-packed"][e]["storageLink"],
                cases["network-fresh"][e]["storageLink"],
            )
            self.assertEqual(
                cases["network-resume"][e]["dataGets"],
                2 * cases["network-grouped"][e]["dataGets"],
            )
        html = (roadmap.BASE / "index.html").read_text()
        block = html.split("function showRounds(s){", 1)[1].split("const prior=pick.value",1)[0]
        names = re.findall(r"^  '([-a-z]+)':", block, re.M)
        self.assertCountEqual(names, cases.keys())
        self.assertEqual(self.items["S18"]["state"], "partial")
        self.assertIn("102,425", self.items["S18"]["today"])
        self.assertIn("Kubernetes", self.items["S20"]["today"])
        self.assertIn("24 MiB", (roadmap.TEMPLATE / "review.js").read_text())

    def test_capacity_section(self):
        source = self.plan["sources"][self.items["S20"]["source"]]
        self.assertEqual(source[1], "capacityBoard")
        html = (roadmap.BASE / "index.html").read_text()
        for control in ("capacityBoard", "cbStep", "cbBars", "cbStudy", "cbMeasure", "cbAudit"):
            self.assertEqual(html.count(f'id="{control}"'), 1)
        self.assertIn('href="#capacityBoard"', html)
        options = html.split('id="cbMeasure"', 1)[1].split('</select>', 1)[0]
        metrics = set(re.findall(r'<option value="([a-z0-9]+)">', options))
        self.assertTrue({"ms", "p95", "write", "retained", "tx", "gets", "storage"} <= metrics)
        for item in self.plan["priorities"]:
            if "capacity" in item:
                self.assertIn(item["metric"], metrics)
        plan = roadmap.render()[0].decode()
        self.assertIn("capacityMetric", plan)

    def test_temporary_disk_section(self):
        study = json.loads((RESULTS / "movielens/status.json").read_bytes())["spill"]
        cases = study["cases"]
        self.assertEqual(study["total"], sum(2 * c["reps"] for c in cases.values()))
        self.assertEqual((study["total"], len(cases)), (92, 16))
        html = (roadmap.BASE / "index.html").read_text()
        script = html.split("function showSpill(s){",1)[1].split("const initial=",1)[0]
        self.assertCountEqual(re.findall(r"^  '([-a-z]+)':",script,re.M),cases.keys())
        for engine in ("zero", "duckdb"):
            for c in cases.values():
                trial = c[engine]
                self.assertEqual((trial["objectPuts"],trial["objectWritten"]),(0,0))
                self.assertLessEqual(trial["largestBlock"],65536)
                self.assertEqual(trial["blocks"], (c["bytes"] + 65535) // 65536)
            a, b = cases["normal-ndv"][engine], cases["big-ndv"][engine]
            self.assertEqual(a["storage"], b["storage"])
            self.assertEqual((a["folds"], b["folds"]), (0,9))
            self.assertLess(a["written"], b["written"])
        self.assertEqual(cases["big-sort"]["rows"], study["keys"] + 1)
        self.assertIn("runStorage", (roadmap.TEMPLATE / "review.js").read_text())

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
            self.assertIn('href="review%20page.html#node"', report.read_text())
            self.assertIn('href="review%20page.html#limits"', report.read_text())
            self.assertIn('id="frozen"', report.read_text())
            live.export(report)
            self.assertNotIn('href="/movielens/plan"', report.read_text())
            self.assertNotIn('href="/movielens/plan#', report.read_text())


if __name__ == "__main__":
    unittest.main()
