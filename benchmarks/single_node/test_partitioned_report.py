"""Recheck preserved trials and reject broken output, coverage, policy or timing."""
import json
import unittest

import partitioned_report as report


class Partitioned(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs = report.reference()

    def test_recompute(self):
        results = report.report()
        self.assertEqual(json.loads((report.DIR / "summary.json").read_bytes()), results)
        plan = json.loads((report.ROOT / "ROADMAP.json").read_bytes())
        self.assertEqual(plan["partitionCheck"], report.dashboard(results))
        self.assertEqual(len(results["archive"]), 36)
        self.assertEqual(list(results["recheck"]), report.selected(results["archive"]))
        self.assertEqual(len(results["recheck"]), 6)
        self.assertEqual(results["controls"]["plans"]["end"], 77)
        self.assertEqual(results["controls"]["indexed"]["end"], 57)
        self.assertEqual(results["controls"]["check"]["total"], 140)

    def test_incomplete_or_invalid_measurement(self):
        for lane, mutate in (
            ("archive", lambda r: r.pop(-2)),
            ("archive", lambda r: r[1].update(cpus=8)),
            ("archive", lambda r: r[0]["environment"].update(memory=1 << 30)),
            ("archive", lambda r: r[1].update(sql="unknown")),
            ("stress", lambda r: r[1]["files"][0].update(rows=1)),
            ("stress", lambda r: r[2]["values"]["before"].update(ns=0)),
            ("recheck", lambda r: r[2]["values"].pop("duck")),
            ("startup", lambda r: r[2]["values"]["zero"].update(open=0)),
            ("startup", lambda r: r[2]["values"]["duck"]["pages"][0].__setitem__(1, 1)),
            ("startup", lambda r: r[2]["values"]["ice"].update(sha="not equal")),
        ):
            rows = report.load(lane)
            mutate(rows)
            with self.subTest(lane=lane), self.assertRaises(ValueError):
                report.verify(lane, rows, self.refs)

    def test_boundaries(self):
        for lane, key, mutate in (
            ("check", "first", lambda r: r["output_bytes"].update({"0": 1 << 20})),
            ("check", "mixed-g", lambda r: r["output_bytes"].update({"32": 0})),
            ("check", "skew", lambda r: r["metrics"].update(local_bytes=20 << 20)),
            ("plans", "in-17", lambda r: r["results"].pop("ice")),
            ("indexed", "spill-many", lambda r: r["metrics"].update(peak_inflight=1)),
            ("indexed", "text-1030", lambda r: r["metrics"].update(partial_bytes=68095360)),
            ("indexed", "in-32720", lambda r: r["metrics"].update(pruned=True)),
        ):
            rows = report.load(lane)
            mutate(next(r for r in rows if r.get("key") == key))
            with self.subTest(lane=lane, key=key), self.assertRaises(ValueError):
                report.verify_sql(lane, rows)


if __name__ == "__main__":
    unittest.main()
