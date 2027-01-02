"""Independent, offline checks for reviewed capacity claims and negative controls."""

import json
import unittest
from collections import Counter
from copy import deepcopy

import qa_capacity_report as report


class CapacityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before, cls.current = (
            json.loads((report.RESULTS / (name + ".json")).read_bytes()) for name in ("before", "current")
        )

    def test_offline_receipts(self):
        result = report.evidence()
        self.assertEqual(result, json.loads(report.PLAN.read_bytes())["boundaries"])
        self.assertEqual([result[k] for k in ("prior", "repeat", "base")], [36, 58, 58])
        self.assertEqual([result[k] for k in ("total", "zero", "duck", "ice", "ordered")],
                         [624, 613, 608, 579, 118])
        self.assertEqual((result["capacity"], result["feature"]), (6, 5))
        self.assertEqual([(r["n"], r["cli"]) for r in result["files"]],
                         [(65534, True), (65535, True), (65536, False)])
        self.assertTrue(all(r[k] for r in result["files"] for k in ("zero", "duck", "ice", "file_list")))
        self.assertEqual([(r["linux"], r["mac"]) for r in result["paths"]],
                         [(True, True)] + [(True, False)] * 4 + [(False, False)])
        self.assertEqual([x["need"] - (73 << 20) for x in result["frames"][1:]], [-14, 2])
        self.assertEqual([x["reads"] for x in result["frames"]], [5, 10, None])
        self.assertEqual(result["feature"] + result["capacity"], result["total"] - result["zero"])
        self.assertEqual(len(result["groups"]), 53)
        self.assertEqual([sum(x[k] for x in result["readers"])
                          for k in ("total", "cli", "file_list", "zero", "duck", "ice")],
                         [42, 39, 26, 42, 42, 42])
        self.assertEqual({x["key"] for x in result["readers"] if x["unsupported"]},
                         {"bytekey", "dimension", "pair"})
        shared = [x for x in result["readers"] if not x["unsupported"]]
        self.assertEqual([sum(x[k] for x in shared)
                          for k in ("total", "cli", "file_list", "zero", "duck", "ice")],
                         [27, 26, 26, 27, 27, 27])
        for row in result["groups"]:
            if row["key"] != "depth":
                self.assertEqual((row["duck"], row["ice"]), (row["total"],) * 2)
        self.assertEqual(sum("oracle" in r for r in self.current["cases"]), result["reruns"])

    def test_input_and_reader_pins(self):
        for field in ("image", "source", "iceblood_sha"):
            with self.subTest(field), self.assertRaises(ValueError):
                report.summary(self.before, dict(self.current, **{field: "0" * 64}))
        with self.assertRaisesRegex(ValueError, "resource policy"):
            report.summary(self.before, dict(self.current, policy=dict(self.current["policy"], workers=3)))
        with self.assertRaisesRegex(ValueError, "capacity tests"):
            report.summary(self.before, dict(self.current, cases=self.current["cases"][:-1]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            report.summary(self.before, dict(self.current, cases=self.current["cases"] * 2))

    def test_reject_changes(self):
        # One mutation per run, including a case that would still have the right
        # answer if we only compared unordered sets or one engine's status.
        for name, target, overrides, expected in [
            ("rank-43691-1", "zeroduck", {"order_sha": "0" * 64}, "answer mismatch"),
            ("rank-43691-1", "iceblood", {"rows": 3}, "answer mismatch"),
            ("rank-43691-1", "zeroduck", {"peak_frame": 65537}, "partial byte"),
            ("rank-43691-1", "zeroduck", {"partial_frames": 66}, "A06 crossing"),
            ("passes-ordered-256", "zeroduck", {"worker_spill": 1}, "run evidence"),
            ("csv-8388609", "zeroduck", {"output_spill": 0}, "staged output"),
            ("lookup-67108865", "zeroduck", {"lookup_passes": 1}, "lookup replay"),
            ("scratch-postings", "zeroduck", {"forced_groups": 0}, "uncovered"),
            ("grants-1025", "zeroduck", {"data_gets": 1024}, "range count"),
            ("postings-wide-12582913", "zeroduck", {"data_gets": 1}, "lost pruning"),
            ("writer-checked", "zeroduck", {"read_layout": {}}, "checksum rewrite"),
            ("active-bool", "zeroduck", {"rows": 1}, "error with an answer"),
            ("depth-boolean-1025", "duckdb", {"error": "unrelated error"}, "unidentified"),
            ("winners-131073", "file_list", {"error": "unexpected timeout"}, "refusals"),
        ]:
            with self.subTest(name, target=target, mutation=overrides):
                copy = deepcopy(self.current)
                next(x for x in copy["cases"] if x["name"] == name)[target].update(overrides)
                with self.assertRaisesRegex(ValueError, expected):
                    report.summary(self.before, copy)

    def test_guard_register(self):
        entries = report.inventory()
        self.assertEqual(len(entries), 75)
        self.assertEqual(set(r["action"] for r in entries), {
            "Stop", "Feature", "Scan", "Stream", "Budget", "Spill", "Replay", "Rewrite"})
        count = Counter(r["coverage"] for r in entries)
        self.assertGreater(count["Review"], 0)
        self.assertGreater(count["Guard"], 0)


if __name__ == "__main__":
    unittest.main()
