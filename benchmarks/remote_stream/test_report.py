"""Offline negative controls for the saved R2 measurements and dashboard."""

import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO

import report


class RecordedTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = report.read(report.ARCHIVE / "measurements.json")

    def test_current_dashboard(self):
        with redirect_stdout(StringIO()):
            expected = report.verify(self.data)
        state = report.read(report.DASHBOARD)
        self.assertTrue(state["done"])
        self.assertEqual(state["remoteStream"]["n"], 5)
        for slot, summary in expected.items():
            with self.subTest(series=slot):
                self.assertEqual(state["remoteStream"][slot], summary)

    def test_reject_hidden_fields(self):
        for name, value in [
            ("preview", "R2"),
            ("path", 1),
            ("key", "private-object"),
            ("ns", float("nan")),
        ]:
            with self.subTest(field=name), self.assertRaises(ValueError):
                report.public_values({"subreport": [{name: value}]})

    def test_dense_truncation_and_queue_caps(self):
        model = self.data["model"]
        bad = [
            ("files", report.PB - 1),
            ("plan_sha", "0" * 64),
            ("groups", 4 * report.PB - 1),
            ("peak_pending", 17),
            ("peak_slots", 3),
            ("decoded_cache", 33 << 18),
            ("index_bytes", 257 << 20),
            ("planned_gets", 1 << 60),
        ]
        for name, value in bad:
            rows = deepcopy(model["dense"])
            rows[1][name] = value
            if name == "peak_slots":
                rows[0][name] = value
            with self.subTest(field=name), self.assertRaises(ValueError):
                report.check_runs(rows, model["ref"], "R2")

    def test_distinct_output_integrity(self):
        pack = self.data["unique"]
        for name, change in [
            ("spool", lambda r: r.update(spool_verified=False)),
            ("digest", lambda r: r["answer"].update(sha="0" * 64)),
            ("counts", lambda r: r["stats"].update(groups=128)),
            ("spill", lambda r: r["stats"].update(peak_scratch=257 << 20)),
            ("range queue", lambda r: r.update(peak_range_bytes=49 << 20)),
            ("cache", lambda r: r.update(cache_hits=1)),
            ("missing peak", lambda r: r.update(host_kib=1)),
        ]:
            rows = deepcopy(pack["trials"])
            change(next(r for r in rows if r["tag"] == "zi" and r["options"].get("prefetch_files")))
            with self.subTest(field=name), self.assertRaises(ValueError):
                report.verify_unique(dict(pack, trials=rows), "R2")

    def test_petabyte_scale_and_no_data_guard(self):
        pack = self.data["capacity"]
        changes = {
            "fake logical bytes": lambda p: p["source"].update(logical_bytes=10**15),
            "too large": lambda p: p["source"]["sizes"].__setitem__(0, 512_000_000),
            "missing groups": lambda p: p["planner"].update(groups=1),
            "wrong total": lambda p: p["planner"].update(planned_bytes=0),
            "wrong plan": lambda p: p["planner"].update(plan_sha="0" * 64),
            "preview leakage": lambda p: p["cost_plan"].update(fetched_data_gets=1),
            "preview size": lambda p: p["cost_plan"].update(planned_data_bytes=1),
            "extra cost fields": lambda p: p["cost_plan"].update(answer=42),
            "Parquet GET": lambda p: p["planner"]["http"].update(data_gets=1),
            "Parquet bytes": lambda p: p["planner"]["samples"][-1].update(data_bytes=1),
            "extra SQL": lambda p: p["planner"].update(answer={}),
            "missing trial": lambda p: p["trials"].pop(),
            "reuse": lambda p: p["trials"][0].update(cache_hits=1),
        }
        for name, change in changes.items():
            bad = deepcopy(pack)
            change(bad)
            with self.subTest(field=name), self.assertRaises(ValueError):
                report.verify_capacity(bad, "R2")


if __name__ == "__main__":
    unittest.main()
