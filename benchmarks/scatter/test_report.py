"""Audit the S13 evidence and reject altered trial counts, comparisons and DOM IDs."""

import re
import unittest
from copy import deepcopy
from html.parser import HTMLParser
from types import SimpleNamespace
from unittest.mock import patch

from report import HERE, INITIAL, RAW, ROOT, STOP, audit, read, validate_isolation
from space import GIB, require_space


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = read(RAW)

    def test_expected_campaign(self):
        summary = audit(self.evidence)
        self.assertEqual(summary["count"], 86)
        self.assertEqual(summary["stopped_at"], list(STOP))
        self.assertEqual(audit(read(INITIAL), initial=True)["count"], 87)
        direct = summary["cases"]["selective"]["methods"]["direct"]["trials"]
        self.assertEqual([len(direct[str(n)]["ms"]) for n in (1, 2, 4)], [2, 3, 3])
        self.assertEqual(summary["cases"]["distinct"]["rows"], 1048833)
        self.assertEqual(len(summary["cases"]["selective"]["methods"]), 5)
        self.assertEqual(summary["isolated"], {"tasks": 13, "invocations": 26, "guest_kib": 884088})

    def test_interrupted_control_is_explicit(self):
        data = deepcopy(self.evidence)
        data["census"].pop("stopped_at")
        with self.assertRaisesRegex(ValueError, "trial"):
            audit(data)
        data["census"]["stopped_at"] = ["selective", 2, 1, "zi"]
        with self.assertRaisesRegex(ValueError, "trial"):
            audit(data)
        with self.assertRaisesRegex(ValueError, "unverified images"):
            audit(read(INITIAL))

    def test_vm_free_space_does_not_hide_a_full_host(self):
        def usage(free):
            return SimpleNamespace(free=free * GIB)

        with (
            patch("space.Path.is_mount", return_value=True),
            patch.dict("os.environ", ZD_SCATTER_RESERVE_GIB="24"),
            patch("space.shutil.disk_usage") as probe,
        ):
            probe.side_effect = [usage(7), usage(500)]
            with self.assertRaisesRegex(ValueError, "host"):
                require_space("local", "/tmp", GIB)
            self.assertEqual(str(probe.call_args.args[0]), "/inputs")
            probe.side_effect = [usage(28), usage(2)]
            with self.assertRaisesRegex(ValueError, "scratch"):
                require_space("local", "/tmp", 3 * GIB)
            probe.side_effect = [usage(27), usage(4)]
            require_space("local", "/tmp", 3 * GIB)
            probe.side_effect = [usage(26)]
            with self.assertRaisesRegex(ValueError, "host"):
                require_space("local", "/tmp", 3 * GIB)

    def test_isolation_mutations(self):
        original = read(HERE / "isolation.json")
        for key in ("manifest_sha", "image", "mode", "hash", "missing", "guest_kib"):
            receipt = deepcopy(original)
            if key == "mode":
                receipt["checks"][1][2] = receipt["checks"][0][2]
            elif key == "hash":
                receipt["checks"][1][4] = "0" * 64
            elif key == "missing":
                receipt["checks"].pop()
            elif key == "guest_kib":
                receipt["guest_kib"] = 2048 * 1024
            else:
                receipt[key] = "0" * 64
            with self.subTest(change=key), self.assertRaises(ValueError):
                validate_isolation(receipt, original["image"])

    def test_mutated_measurements(self):
        for key, value in [
            ("plan_sha", "0" * 64),
            ("engine", "other"),
            ("image", "0" * 64),
            ("peak_tasks", 100),
            ("index_bytes", 42),
            ("groups", 0),
            ("charged_gets", 2),
            ("worker_stage", 1 << 35),
            ("ns", -3),
            ("retries", 42),
            ("answer", {}),
            ("tasks", 123),
            ("key_budget", 10),
            ("partial_bytes", 1),
            ("worker_scratch", 1 << 34),
        ]:
            data = deepcopy(self.evidence)
            row = next(r for r in data["census"]["trials"] if r["method"] == "zi")
            row[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                audit(data)

    def test_trial_completeness_and_scale(self):
        for study in self.evidence:
            for duplicate in (False, True):
                data = deepcopy(self.evidence)
                trials = data[study]["trials"]
                last = trials.pop()
                if duplicate:
                    trials.extend([last, last])
                with self.assertRaisesRegex(ValueError, "trial"):
                    audit(data)
        data = deepcopy(self.evidence)
        data["capacity"]["setup"]["source"]["physical_files"] = 12500000
        with self.assertRaisesRegex(ValueError, "fixture"):
            audit(data)
        data = deepcopy(self.evidence)
        next(r for r in data["census"]["trials"] if r["method"] == "direct")["threads"] = 16
        with self.assertRaisesRegex(ValueError, "control"):
            audit(data)
        data = deepcopy(self.evidence)
        next(r for r in data["unique_local"]["trials"] if r["method"] == "zi")["worker_runs"] = 0
        with self.assertRaisesRegex(ValueError, "spill"):
            audit(data)

    def test_chart_targets(self):
        ids = []
        cases = []

        class Chart(HTMLParser):
            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if "id" in values:
                    ids.append(values["id"])
                if "data-case" in values and tag == "button":
                    cases.append(values["data-case"])

        page = (ROOT / "benchmarks/movielens/index.html").read_text()
        Chart().feed(page)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(
            {"scatter", "sgStep", "sgBars", "mlScatter", "remote-stream", "sgTable"} <= set(ids)
        )
        self.assertEqual(set(cases), {"selective", "near64", "far64", "distinct"})
        missing = set(re.findall(r"\$\('(sg\w+)'\)", page)) - set(ids)
        self.assertFalse(missing)


if __name__ == "__main__":
    unittest.main()
