"""Offline acceptance tests. Invalid or incomplete measurements never score."""
from collections import Counter
from copy import deepcopy
import gzip
import json
import unittest

from audit import EN, check_inventory, check_lane, expected
from cases import answer, digest, validate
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


if __name__ == "__main__":
    unittest.main()
