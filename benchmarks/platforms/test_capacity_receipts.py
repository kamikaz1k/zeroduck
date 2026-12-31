"""Regression and tamper checks for the bounded membership study."""

import json
from copy import deepcopy
from unittest import TestCase, main

from capacity_evidence import DASHBOARD, SCHEDULE, audit, read, summaries


class CapacityEvidence(TestCase):
    def test_complete_report(self):
        data = summaries()
        report = json.loads(DASHBOARD.read_text())["capacity"]["studies"]
        self.assertEqual(set(report), set(SCHEDULE))
        self.assertEqual(sum(s["correct"] for s in data.values()), 634)
        for suite, expected in data.items():
            with self.subTest(suite=suite):
                actual = report[suite]
                self.assertEqual({k: actual[k] for k in expected}, expected)
                for name in ("label", "finding", "note"):
                    self.assertTrue(actual[name].strip())

    def test_missing_reader_or_changed_order(self):
        saved = read("cold")
        for action in ("omit", "twice", "reorder", "still_running", "merged_early", "wrong_image"):
            a = deepcopy(saved)
            r = a["rows"][0]
            if action == "omit":
                del a["rows"][-1]
            if action == "twice":
                a["rows"].append(r)
            if action == "reorder":
                a["rows"].reverse()
            if action == "still_running":
                r["observed"]["transitions"][-1]["inflight"] = [1]
            if action == "merged_early":
                r["exchange"]["held_on_withdrawal"] = 0
            if action == "wrong_image":
                r["images"][0] = "f" * 16
            with self.subTest(action=action), self.assertRaises(ValueError):
                audit("cold", a)

    def test_unfair_comparison_or_underreported_requests(self):
        saved = read("cold")
        for key in (
            "cpu",
            "memory",
            "rate",
            "storage",
            "interface",
            "pin",
            "upload",
            "partial",
            "answer",
            "clock",
        ):
            a = deepcopy(saved)
            r = a["rows"][1]
            if key == "cpu":
                a["nodes"]["cap"]["cpu"] = 2
            if key == "memory":
                r["meters"][0]["peak_kib"] = 256 * 1024 + 1
            if key == "rate":
                a["nodes"]["mib_s"] = 128
            if key == "storage":
                r["storage"]["totals"]["data"]["gets"] -= 1
            if key == "interface":
                r["meters"][-1]["tx"] = 0
            if key == "pin":
                r["input_pins"][0] = "0" * 64
            if key == "upload":
                r["traffic"]["index"]["put"] = 1
            if key == "partial":
                r["stats"]["consumed"] -= 1
            if key == "answer":
                r["answer"]["sha"] = "0" * 64
            if key == "clock":
                r["deployment"]["worker_ns"] = 0
            with self.subTest(key=key), self.assertRaises(ValueError):
                audit("cold", a)

    def test_three_tasks_in_a_four_worker_pool(self):
        a = read("cells")
        r = next(t for t in a["rows"] if t["name"] == "files-8")
        self.assertEqual(
            (r["tasks"], r["rpc"]["instances"], r["exchange"]["peak_readers"]), (3, 3, 4)
        )
        self.assertEqual(r["deployment"]["worker_ns"], 4 * r["deployment"]["query_ns"])
        for n in (2, 4):
            r["rpc"]["instances"] = n
            with self.assertRaisesRegex(ValueError, "active readers"):
                audit("cells", a)

    def test_do_not_charge_boot_wait_as_admitted(self):
        original = read("cold")
        for change in ("joined_early", "counted_starting", "unreported_wait"):
            a = deepcopy(original)
            r = a["rows"][0]
            if change == "joined_early":
                r["deployment"]["join_at"] = 0
            if change == "counted_starting":
                r["exchange"]["slot_ns"] = 4 * r["ns"]
            if change == "unreported_wait":
                r["deployment"]["barrier_ns"] = r["exchange"]["max_wait_ns"] + 1
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "startup"):
                audit("cold", a)

    def test_no_replay_subsidy(self):
        original = read("retry")
        for key in ("charged_gets", "charged_bytes", "retries", "index_gets"):
            a = deepcopy(original)
            r = next(t for t in a["rows"] if t["name"] == "loss")
            r[key] -= 1
            r["inputs"][0][key] -= 1
            with self.subTest(key=key), self.assertRaises(ValueError):
                audit("retry", a)

    def test_detect_unmatched_or_unsafe_host_preflight(self):
        saved = read("cold")
        for field, bad in (
            ("pressure", 4),
            ("free_pct", 7),
            ("load_pct", 90),
            ("span_s", 45),
            ("swap_bytes", 64 * 1024**2),
            ("disk_gib", 45),
            ("throttled", 2),
        ):
            a = deepcopy(saved)
            a["rows"][0]["host"]["mac"][field] = bad
            with self.subTest(field=field), self.assertRaises(ValueError):
                audit("cold", a)
        del saved["rows"][1]["host"]["mac"]
        with self.assertRaisesRegex(ValueError, "preflight rules"):
            audit("cold", saved)


if __name__ == "__main__":
    main()
