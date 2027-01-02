"""Offline acceptance tests. Invalid or incomplete measurements never score."""
from collections import Counter
from copy import deepcopy
import gzip
import json
import subprocess
import sys
import unittest

import cloud
import controls
import pages
from audit import EN, HOSTED, check_host, check_inventory, check_lane, expected
from cases import BASE, answer, digest, validate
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
        self.assertEqual(last["checked"], 72*2*4 + (12+6)*3*36 + 6*3*37 + 8*4*36 + 6*3*14)
        for lane,profile in last["lanes"].items():
            for case in profile["queries"].values():
                self.assertTrue(set(EN).issubset(case["wall"]))
                self.assertEqual("cpu" in case, lane!="open8")
        self.assertEqual(len(history),len({r["id"] for r in history}))

    def test_reference_data_and_images_are_required(self):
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
        for mode,engine,key in (("cold","duck","code"),("fresh","ice","data"),
                                ("cold","launcher","table"),("cold","zero","data")):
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
        self.assertEqual(runs[-1]["checked"], 4590 + 3*37*6*3)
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


class Controls(unittest.TestCase):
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
