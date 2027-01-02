"""Offline acceptance tests. Invalid or incomplete measurements never score."""
from collections import Counter
from copy import deepcopy
import gzip
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import adaptive_report
import cloud
import controls
import pages
import sparse_report
from audit import EN, EXTERNAL, HOSTED, NATIVE, check_host, check_inventory, check_lane, expected, stems
from cases import BASE, answer, command, digest, file_hash, reader, validate
from report import RAW, outputs, replay


class Recording(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(gzip.decompress(sorted(RAW.glob("*.json.gz"))[-1].read_bytes()))
        cls.inv = cls.record["inventory"]

    def lane(self,name):
        return deepcopy(self.record["trials"][name])

    def test_reproduce_report_and_history(self):
        history = replay()
        for p,body in outputs(history).items():
            self.assertEqual(p.read_text(), body, p.name)
        last = history[-1]
        self.assertEqual(Counter(v[0] for v in expected().values()),
                         dict(single=18,join=18,extra=14,probe=1))
        legacy = "entry8" in last["lanes"]
        self.assertEqual(last["checked"], 4590 if legacy else 3294)
        for lane,profile in last["lanes"].items():
            for case in profile["queries"].values():
                self.assertTrue(set(EN).issubset(case["wall"]))
                self.assertEqual("cpu" in case, lane!="open8")
        self.assertEqual(len(history),len({r["id"] for r in history}))

    def test_reference_data_and_images_are_required(self):
        inv = deepcopy(self.inv)
        inv["support"]["engine/repl.sh"]["sha"] = "0"*64
        with self.assertRaisesRegex(ValueError,"launcher drift"):
            check_inventory(inv,True)
        inv = deepcopy(self.inv)
        inv["files"]["hits/0.parquet"]["sha"] = "0"*64
        with self.assertRaisesRegex(ValueError,"input mismatch"):
            check_inventory(inv,True)
        inv = deepcopy(self.inv)
        inv["images"]["ice"]["sha"] = inv["policy"]["stamp"]["ice"] = "0"*64
        with self.assertRaisesRegex(ValueError,"release pin"):
            check_inventory(inv,True)

    def test_sql_and_ordered_inputs_match_original_bindings(self):
        for name in ("startup","join-clickbench","check-os","taxi"):
            inv = deepcopy(self.inv)
            inv["cases"][name]["sql"] = "0"*64
            with self.assertRaisesRegex(ValueError,"changed SQL "+name):
                check_inventory(inv,True)
        for name in ("check-os","join-taxi-multi","taxi"):
            inv = deepcopy(self.inv)
            case = inv["cases"][name]
            if name == "join-taxi-multi":
                case["inputs"][-1] = "fixtures/joins/zones.parquet"
                case["bytes"] = sum(inv["files"][p]["bytes"] for p in case["inputs"])
            else:
                case["inputs"].reverse()
            with self.assertRaisesRegex(ValueError,"changed ordered inputs "+name):
                check_inventory(inv,True)

    def test_each_input_and_launch_page_cold_or_resident(self):
        probes = [("cold","duck","code"),("fresh","ice","data"),("cold","zero","data")]
        if "entry8" in self.record["trials"]:
            probes.append(("cold","launcher","table"))
        for mode,engine,key in probes:
            rows = self.lane("start72")
            row = next(r for r in rows if r.get("engine")==engine and r["mode"]==mode)
            row["resident"][key][1] += 1
            with self.assertRaisesRegex(ValueError,"cache state"):
                check_lane("start72",rows,self.inv)
        rows = self.lane("start72")
        rows[2]["open_ns"] = rows[2]["wall_ns"]+1
        with self.assertRaisesRegex(ValueError,"startup time"):
            check_lane("start72",rows,self.inv)

    def test_reject_wrong_answers_or_incomplete_schedules(self):
        for name in ("all8","all1","entry8","extra8"):
            if name not in self.record["trials"]:
                self.assertEqual(name, "entry8")
                continue
            rows = self.lane(name)
            rows[2]["sha"] = "0"*64
            with self.assertRaisesRegex(ValueError,"wrong result"):
                check_lane(name,rows,self.inv)
            rows = self.lane(name)
            del rows[-2]
            with self.assertRaisesRegex(ValueError,"incomplete"):
                check_lane(name,rows,self.inv)
        rows = self.lane("all8")
        rows[2]["engine"] = rows[3]["engine"]
        with self.assertRaisesRegex(ValueError,"duplicate engine"):
            check_lane("all8",rows,self.inv)
        rows = self.lane("all1")
        rows[0]["cpus"] = 8
        with self.assertRaisesRegex(ValueError,"run policy"):
            check_lane("all1",rows,self.inv)

    def test_arrow_preflight_and_payload(self):
        original = self.lane("open8")
        check_lane("open8",original,self.inv)
        self.assertEqual(original, self.record["trials"]["open8"])
        rows = self.lane("open8")
        next(r for r in rows if r["event"]=="ipc")["body"] = "YQ=="
        with self.assertRaisesRegex(ValueError,"IPC digest"):
            check_lane("open8",rows,self.inv)
        rows = self.lane("open8")
        rows.remove(next(r for r in rows if r["event"]=="arrow" and r["warmup"]))
        with self.assertRaisesRegex(ValueError,"missing warmup"):
            check_lane("open8",rows,self.inv)

    def test_ranking_is_ordered_and_tie_membership_preserved(self):
        case = dict(key="check-os",sha=digest(b"1,2\n2,3\n3,3\n"))
        self.assertEqual(validate(case,b"os,n\n3,3\n2,3\n1,2\n","ice"), (case["sha"],3))
        with self.assertRaisesRegex(ValueError,"invalid ranking"):
            answer(case,b"1,2\n2,3\n3,3\n","zero")
        with self.assertRaisesRegex(ValueError,"result mismatch"):
            validate(case,b"4,3\n2,3\n1,2\n","duck")
        with self.assertRaisesRegex(ValueError,"invalid ranking"):
            answer(dict(key="report-Q9-100"),b"1,5\n","zero")

    def test_no_path_leak_in_portable_record(self):
        data = json.dumps(self.record)
        for s in ("/Users/","/tmp/zd-node-", ".ts.net", "https://"):
            self.assertEqual(data.find(s), -1, f"private identifier {s}")

    def test_iceblood_requires_raw_ipc(self):
        rows=self.lane("open8")
        trial=next(r for r in rows if r["event"]=="arrow" and not r["warmup"])
        trial.update(event="sample")
        with self.assertRaisesRegex(ValueError,"raw Arrow"):
            check_lane("open8",rows,self.inv)


class Hosted(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = sorted(cloud.RAW.glob("*.json.gz"))[-1]
        cls.raw = json.loads(gzip.decompress(path.read_bytes()))

    def test_replay_complete_cloud_report(self):
        runs = cloud.replay()
        for path, body in cloud.outputs(runs).items():
            self.assertEqual(path.read_text(), body, path.name)
        legacy = "entry4" in runs[-1]["lanes"]
        self.assertEqual(runs[-1]["checked"], 6588 if legacy else 5292)
        for name in ("request1","open4","request3","request4"):
            lane = runs[-1]["lanes"][name]
            self.assertEqual((lane["rounds"],lane["cpus"],len(lane["queries"])),(6,4,37))

    def test_budget_and_session_integrity(self):
        for mutation in (dict(swap=1),dict(allowed=[0,1]),dict(runner="self-hosted")):
            with self.assertRaisesRegex(ValueError,"runner"):
                check_host(dict(self.raw["host"],**mutation))
        for event, request, mutation, reason in (
                ("arrow",1,dict(warmup=False),"wrong IPC request"),
                ("sample",2,dict(sha="0"*64),"wrong result"),
                ("arrow",3,dict(request=2),"broken request sequence"),
                ("sample",4,dict(wall_ns=0),"invalid time")):
            with self.subTest(event=event,request=request):
                lane = deepcopy(self.raw["trials"]["open4"])
                next(r for r in lane if r["event"]==event and r["request"]==request).update(mutation)
                with self.assertRaisesRegex(ValueError,reason):
                    check_lane("open4",lane,self.raw["inventory"],HOSTED)


class NativeCLIOnly(unittest.TestCase):
    def test_current_schedules(self):
        for schema, n in ((1, 8), (2, 4)):
            for image in (EXTERNAL, NATIVE):
                self.assertEqual(set(stems(schema, image)),
                                 {"start72", f"all{n}", "all1", f"open{n}", f"extra{n}"})
        for script in ("single_node/guest.sh", "hosted/measure.sh"):
            self.assertNotIn("entrypoint.py", (BASE / script).read_text())

    def test_standalone_command_and_pinned_controls(self):
        with TemporaryDirectory() as directory:
            work = Path(directory)
            case = dict(sql="SELECT count(*) FROM t", suite="single", paths=["-file", "b"])
            (work / "zeroduck").touch()
            with self.assertRaisesRegex(ValueError, "missing staged"):
                reader(work)
            (work / ".build").mkdir()
            control = work / ".build/zeroduck-text"
            control.touch()
            self.assertEqual(command(work, case, "zero", 1),
                             [str(control), "--sql", case["sql"], "", "", "-file", "b"])
            (work / "bin").mkdir()
            cli = work / "bin/zeroduck"
            cli.touch()
            self.assertEqual(command(work, case, "zero", 1),
                             [str(cli), "-q", case["sql"], "--", "-file", "b"])
            case.update(suite="join", template="SELECT count(*) FROM t JOIN d USING(id)", dimension="dim")
            self.assertEqual(command(work, case, "zero", 1),
                             [str(cli), "-q", case["template"], "--dimension", "dim", "--", "-file", "b"])
            with self.assertRaises(ValueError):
                command(work, case, "launcher", 1)

    def test_native_inventory_only_needs_prompt_for_sessions(self):
        inv = json.loads(gzip.decompress(sorted(RAW.glob("*.json.gz"))[-1].read_bytes()))["inventory"]
        inv["policy"]["stamp"]["zero"] = inv["images"]["zero"]["sha"] = NATIVE
        prompt = BASE.parent / "engine/repl.sh"
        inv["support"] = {"engine/repl.sh": dict(bytes=prompt.stat().st_size, sha=file_hash(prompt))}
        check_inventory(inv, True)
        inv["support"]["table"] = inv["support"]["engine/repl.sh"]
        with self.assertRaisesRegex(ValueError, "support files"):
            check_inventory(inv, True)

    def test_display_without_historical_shell_series(self):
        # Exercise both renderers with the optional historical series removed.
        for history, render, lane in ((replay(), outputs, "entry8"),
                                      (cloud.replay(), cloud.outputs, "entry4")):
            row = deepcopy(history[-1])
            row["lanes"].pop(lane, None)
            for group in row["startup"].values():
                group.pop("launcher", None)
            pages = render([row])
            for path, body in pages.items():
                if path.suffix == ".md":
                    self.assertNotIn("./zeroduck", body)
                    self.assertIn("Iceblood", body)


class Controls(unittest.TestCase):
    def test_adaptive_recordings(self):
        for path, body in adaptive_report.outputs().items():
            self.assertEqual(path.read_text(), body, path.name)
        data = json.loads((adaptive_report.DIR/"summary.json").read_bytes())
        self.assertEqual([g["queries"] for g in data["totals"].values()], [18, 18, 36])
        # This checks the saved, balanced runs. A new reproducible
        # slowdown warrants review even if a faster query hides it in the sum.
        self.assertEqual({k:v for k,v in data["review"].items() if v},
                         {"archive":["join-miss-groups"]}, "Review slowdowns in timings.md")
        for name in data["review"]["archive"]:
            follow = data["confirmation"][name]
            self.assertEqual(follow["rounds"], 96)
            for clock in ("wall","cpu"):
                self.assertLessEqual(follow[clock]["paired_pct"], 4.0, (name,clock))
        plan = json.loads((BASE.parent/"ROADMAP.json").read_bytes())
        self.assertEqual(plan["strategyCheck"], adaptive_report.dashboard(data))
        # Never leave a prototype total or a stale comparison in the
        # headline table after replacing the recorded build.
        readme = (BASE.parent/"README.md").read_text()
        for label,key in (("18 single-table queries", "single"), ("18 aggregate joins", "join"),
                          ("Group 4,096 IDs spaced by 2³²", "stride-4294967296/10"),
                          ("Join 131,073 distinct build keys", "build-next/groups"),
                          ("Join 131,073 distinct output labels plus NULL, LIMIT 3", "output-next/groups-3")):
            row = plan["strategyCheck"][key]
            times = [f"{row[e]:,.2f}" if e in row else "Refused"
                     for e in ("baseline","adaptive","duck","ice")]
            self.assertIn("| " + " | ".join([label,*times]) + " |", readme)
        for lane in ("groups", "joins", "spacing"):
            for key, row in data["lanes"][lane].items():
                self.assertTrue({"adaptive", "general", "duck", "ice"}.issubset(row["ms"]))
                self.assertEqual("baseline" in row["ms"], key not in adaptive_report.REFUSED)
                self.assertEqual("shared" in row["ms"], lane != "groups")

    def test_adaptive_incomplete_or_reordered(self):
        ref = adaptive_report.reference()
        original = adaptive_report.read("joins")
        n = 1 + original[-1]["end"]
        for fault in ("budget", "reader", "order", "refused", "answer", "sql", "rows",
                      "time", "reference", "missing", "extra", "tail"):
            with self.subTest(fault=fault):
                raw = deepcopy(original)
                if fault == "budget": raw[0]["start"]["cpus"] = 8
                if fault == "reader": raw[0]["engines"]["general"] = raw[0]["engines"]["adaptive"]
                if fault == "order": raw[n]["values"] = dict(reversed(list(raw[n]["values"].items())))
                if fault == "refused": raw[2]["engines"]["baseline"] = "match"
                if fault == "answer": raw[1]["sha"] = "f"*64
                if fault == "sql": raw[2]["sql"] = raw[1]["sql"]
                if fault == "rows": raw[n]["values"]["shared"]["rows"] += 1
                if fault == "time": raw[n]["values"]["adaptive"]["ns"] = 0
                if fault == "reference": del raw[n]["values"]["ice"]
                if fault == "missing": raw.pop(-2)
                if fault == "extra": raw.insert(-1,raw[-2])
                if fault == "tail": raw.pop()
                with self.assertRaises(ValueError):
                    adaptive_report.verify("joins",raw,ref)
        launch = adaptive_report.read("startup")
        next(r for r in launch if r.get("mode") == "cold")["resident"]["code"][1] = 1
        with self.assertRaisesRegex(ValueError, "cache state"):
            adaptive_report.startup(launch)
        copy = adaptive_report.read("twins")
        copy[0]["engines"]["adaptive2"] = copy[0]["engines"]["baseline2"]
        with self.assertRaisesRegex(ValueError, "executable"):
            adaptive_report.verify("twins",copy,ref)
        copy = adaptive_report.read("twins")
        copy[-2]["values"]["adaptive2"]["sha"] = "0"*64
        with self.assertRaisesRegex(ValueError, "answer drift"):
            adaptive_report.verify("twins",copy,ref)
        copy = adaptive_report.read("confirm")
        copy[0]["engines"]["adaptive2"] = adaptive_report.PROTOTYPE
        with self.assertRaisesRegex(ValueError, "executable"):
            adaptive_report.verify("confirm",copy,ref)
        cases = adaptive_report.read("role")
        cases[1]["trials"][-1]["candidate"]["rows"] += 1
        with self.assertRaisesRegex(ValueError, "invalid measurement"):
            adaptive_report.role_experiment(cases)
        cases = adaptive_report.read("spacing")
        cases[-2]["values"]["general"]["sha"] = "f"*64
        with self.assertRaisesRegex(ValueError, "answer drift"):
            adaptive_report.verify("spacing", cases, ref)

    def test_adaptive_regression_review(self):
        def trial(ns,us):
            return {"baseline":dict(ns=1000000,us=1000),"adaptive":dict(ns=ns,us=us)}
        slower = [trial(1100000,1100)] * 8
        same = [trial(1000000,1000)] * 8
        cases = {"both":slower*2, "wall_only":[trial(1500000,1000)] * 16,
                 "one_cycle":slower+same, "refused":[{"adaptive":dict(ns=1,us=1)}] * 16}
        self.assertEqual(adaptive_report.compare_cycles(cases), ["both"])

    def test_sparse_reports_and_dashboard(self):
        for path, body in sparse_report.outputs().items():
            self.assertEqual(path.read_text(), body, path.name)
        studies = json.loads((sparse_report.DIR/"summary.json").read_bytes())
        self.assertEqual({k:len(v) for k,v in studies.items()},
                         dict(first=40, repeat=8, confirm=40, pooled=40))
        plan = json.loads((BASE.parent/"ROADMAP.json").read_bytes())
        sets = dict(wide=["wide"], fast=["bounded","translated"], archive=["archive"])
        for name, groups in sets.items():
            totals = sparse_report.totals(studies["pooled"], *groups)
            self.assertEqual(plan["joinCheck"][name], {k:round(v,2) for k,v in totals.items()})
        subprocess.run([sys.executable,"-B",str(BASE/"hosted/buckets.py"),"--sparse"],check=True)

    def test_sparse_comparison_refuses_drift(self):
        body = gzip.decompress((sparse_report.DIR/"first.jsonl.gz").read_bytes())
        original = list(map(json.loads, body.splitlines()))
        for fault in ("cpus", "binary", "check", "answer", "rows", "rounds", "order", "incomplete"):
            with self.subTest(fault=fault):
                raw = deepcopy(original)
                trials = raw[1]["trials"]
                if fault == "cpus": raw[0]["cpus"] += 1
                if fault == "binary": raw[0]["engines"]["new"] = raw[0]["engines"]["zero"]
                if fault == "check": raw[1]["checks"]["duck"] = "bad preflight"
                if fault == "answer": trials[0]["ice"]["sha"] = "bad result"
                if fault == "rows": trials[0]["new"]["rows"] += 1
                if fault == "rounds": trials.pop()
                if fault == "order": trials[0] = dict(reversed(list(trials[0].items())))
                if fault == "incomplete": raw.pop(1)
                with self.assertRaises(ValueError):
                    sparse_report.verify(raw, False)

    def test_holdout_and_spacing(self):
        for folder,lock,n in (("",controls.LOCK,30),("spacing",controls.SPACING,18)):
            with self.subTest(folder=folder):
                base=controls.TARGET/folder
                published=json.loads((base/"history.json").read_bytes())
                self.assertEqual(controls.replay(lock),published)
                self.assertEqual(published[0]["timings"],n*12*3)
                self.assertEqual(len(published[0]["cases"]),n)
                original=json.loads(gzip.decompress(sorted((base/"recordings").glob("*.gz"))[0].read_bytes()))
                for failure in ("changed","wrong","partial","budget","metadata"):
                    mutated=deepcopy(original)
                    case=mutated["cases"][0]
                    if failure=="changed": case["sql"]="0"*64
                    if failure=="wrong": case["trials"][0]["ice"]["sha"]="0"*64
                    if failure=="partial": case["trials"].pop()
                    if failure=="budget": mutated["policy"]["cpu_max"]=["800000","100000"]
                    if failure=="metadata": mutated["host"]["allowed"]=[0]
                    with self.assertRaises(ValueError):
                        controls.verify(mutated,lock)

    def test_keep_unmatched_cases_out_of_timing(self):
        path=sorted((controls.TARGET/"recordings").glob("*.gz"))[0]
        raw=json.loads(gzip.decompress(path.read_bytes()))
        case=raw["cases"][0]
        case["preflight"]["zero"]=dict(state="unsupported",reason="unsupported query")
        with self.assertRaisesRegex(ValueError,"invalid timing"):
            controls.verify(raw)
        case["trials"]=[]
        result=controls.verify(raw)
        self.assertEqual(result["timings"],29*3*12)
        self.assertNotIn("wall",result["cases"][0])
        self.assertEqual(result["cases"][0]["failures"]["zero"]["state"],"unsupported")

    def test_pages_and_bucket_model(self):
        subprocess.run([sys.executable,"-B",str(BASE/"hosted/buckets.py")],check=True)
        self.assertEqual(len(pages.query_details()),50)
        export=pages.export()
        self.assertIn("window.ZeroBench = ",export)
        self.assertNotIn("</script",export.lower())
        self.assertNotIn("http://",export)
        self.assertIn("sparse-16/scalar",export)
        self.assertIn("random-16/group",export)
        for label in ('"/Users/',".ts.net","/tmp/zd-node-"):
            self.assertNotIn(label,export)


if __name__ == "__main__":
    unittest.main()
