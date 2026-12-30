"""Negative controls for the saved private-R2 campaign and mobile report."""

import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO

import audit


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit.read(audit.OUT / "measurements.json")

    def check_change(self, mutate, pattern):
        d = deepcopy(self.data)
        mutate(d)
        with self.assertRaisesRegex(ValueError, pattern):
            audit.check(d)

    def test_exact_schedule(self):
        self.check_change(lambda x: x["trials"].pop(), "missing")
        self.check_change(lambda x: x["encoding"].append(x["encoding"][0]), "missing")
        self.check_change(lambda x: x["serial"][0].update(rep=5), "missing")

    def test_reference_and_plan(self):
        self.check_change(lambda x: x["trials"][0]["answer"].update(rows=99), "wrong complete answer")
        self.check_change(
            lambda x: x["ref"]["cases"]["distinct"]["answer"].update(bytes=1), "independent scan"
        )
        self.check_change(lambda x: x["serial"][0].update(plan_sha="a" * 64), "mask")
        self.check_change(lambda x: x["encoding"][0].update(inventory=42), "mask")

    def test_spurious_speedup(self):
        self.check_change(lambda x: x["trials"][0].update(ns=0), "planner")
        self.check_change(lambda x: x["encoding"][0].update(worker="a" * 64), "worker")
        self.check_change(lambda x: x["encoding"][0].update(disk_gib=[5, 6]), "headroom")
        self.check_change(lambda x: x["serial"][0]["options"].update(data_cache_mib=32), "profile")

    def test_cannot_drop_a_trip_or_change_codec(self):
        self.check_change(lambda x: x["encoding"][0]["traffic"]["part"].update(rx=17), "partial trip")
        self.check_change(lambda x: x["encoding"][0]["traffic"]["task"].update(tx=42), "assignment")
        self.check_change(lambda x: x["encoding"][0]["traffic"]["page"].update(put=0), "requests")
        self.check_change(lambda x: x["encoding"][0].update(partial_sha="1" * 64), "decoded partials")
        self.check_change(lambda x: x["trials"][0].update(codec="zlib1"), "mixed")

    def test_missing_failure_evidence(self):
        self.check_change(lambda x: x["race"].update(winners=2), "race")
        self.check_change(lambda x: x["recovery"]["late"].update(stale_output=1), "late owner")
        self.check_change(lambda x: x["recovery"]["recovered"].update(restored=3), "lost checkpoint")
        self.check_change(lambda x: x["recovery"]["retry"].update(retries=2), "missed fault")
        self.check_change(
            lambda x: x["recovery"]["latest"].update(answer=audit.single(b"42,48\n")), "snapshot"
        )
        self.check_change(lambda x: x["recovery"]["replay"].update(launched=1), "sealed replay")
        self.check_change(lambda x: x["cli"]["again"].update(boot_ns=[1]), "CLI execution")

    def test_page_control(self):
        self.check_change(lambda x: x["pages"].pop(), "missing")
        self.check_change(lambda x: x["pages"][0].update(index_peak=7), "page bound")
        self.check_change(lambda x: x["pages"][0].update(selection_ns=0), "page bound")
        self.check_change(lambda x: x["pages"][0].update(partial_sha="1" * 64), "coverage")

    def test_actual_dashboard(self):
        report = audit.read(audit.DASHBOARD)["exchange"]
        with redirect_stdout(StringIO()):
            audit.check(self.data, report)
        report["trials"][0]["traffic"]["total"] += 1
        with self.assertRaisesRegex(ValueError, "dashboard drift"):
            audit.check(self.data, report)


class ReadOnlyEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit.read(audit.OUT / "reads.json")
        cls.previous = audit.read(audit.OUT / "measurements.json")

    def change(self, path, field, value, error):
        x = deepcopy(self.data)
        row = x
        for key in path:
            row = row[key]
        row[field] = value
        with self.assertRaisesRegex(ValueError, error):
            audit.check_reads(x, self.previous)

    def test_read_only_boundary(self):
        self.change(["trials", 0, "traffic", "index"], "put", 1, "unexpected requests")
        self.change(["trials", 0, "traffic", "index"], "tx", 5, "payload")
        self.change(["trials", 0, "traffic"], "part", {}, "extra traffic")
        self.change(["recovery", "crash", "traffic", "index"], "put", 1, "unexpected R2")
        self.change(["cli", "again", "traffic"], "head", {}, "unexpected R2")

    def test_indexed_replays_never_schedule_scans(self):
        rows = self.data["trials"]
        for block in audit.READ_BLOCKS:
            expected = set(audit.read_grid(block))
            self.assertTrue(expected and all(x[2] in ("zi", "di") for x in expected))
            sample = [
                r
                for r in rows
                if (r["case"], r["readers"], r["tag"], r["rep"], r["handoff"], r["codec"]) in expected
            ]
            audit.audit_read_rows(sample, self.previous, block=block)
            if block == "quick":
                self.assertEqual(len(sample), 6)
                self.assertEqual(sum(audit.traffic(r)["total"] for r in sample), 207757026)
            with self.assertRaisesRegex(ValueError, "unexpected full scan"):
                audit.audit_read_rows(
                    [*sample, next(r for r in rows if r["scan"])], self.previous, block=block
                )
        with self.assertRaises(ValueError):
            list(audit.read_grid("scan"))

    def test_must_count_traffic_outside_r2(self):
        rows = self.data["trials"]
        d = next(i for i, r in enumerate(rows) if r["handoff"] == "direct" and r["tasks"])
        l = next(i for i, r in enumerate(rows) if r["handoff"] == "disk" and r["tasks"])
        self.change(["trials", d], "pipe_body_bytes", 0, "result transport")
        self.change(["trials", d], "local_io", {"part": {"write": 1}}, "unexpected checkpoint")
        self.change(["trials", l, "local_io", "part"], "write", 1, "local part size")
        self.change(["trials", l], "partial_sha", "0" * 64, "worker output")

    def test_disk_failure_evidence(self):
        self.change(["recovery", "crash"], "lock_contended", False, "crash or second owner")
        self.change(["recovery", "damaged", "part"], "csv_bytes", 1, "corrupt checkpoint")
        self.change(["recovery", "recovered"], "restored", 6, "recovery work")
        self.change(["recovery", "retry"], "retries", 0, "not retried")
        self.change(["recovery", "replay"], "launched", 1, "sealed replay")
        self.change(["cli", "direct", "answer"], "rows", 2, "wrong local replay")

    def test_live_measurements_are_complete(self):
        self.change(["trials", 0], "rep", 99, "missing")
        self.change(["trials", 0], "index_window", 7, "selection profile")
        self.change(["trials", 0], "plan_sha", "a" * 64, "mask")
        dash = audit.read(audit.DASHBOARD)["exchange"]
        with redirect_stdout(StringIO()):
            audit.check_reads(self.data, self.previous, dash)
        dash["reads"][0]["traffic"]["gets"] += 1
        with self.assertRaisesRegex(ValueError, "dashboard drift"):
            audit.check_reads(self.data, self.previous, dash)


if __name__ == "__main__":
    unittest.main()
