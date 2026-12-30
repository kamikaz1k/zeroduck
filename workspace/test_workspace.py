"""Local controls for the check runner. Never edit a saved reference here."""

import json
import os
import re
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import check
import facts
from suites import CHECKS, STD, Check


class Claims(unittest.TestCase):
    def test_handbook_links(self):
        folder = facts.ROOT / "workspace"
        targets = re.findall(r"\]\(([^)]+)\)", (folder / "README.md").read_text())
        self.assertIn("record.json", targets)
        for target in targets:
            if target != "record.json" and "://" not in target:
                self.assertTrue((folder / target.split("#")[0]).exists(), target)

    def test_dashboard_excludes_logs_and_rejects_partial_runs(self):
        # Exercise the projection without depending on a previous run or a VM.
        claims = facts.audit()
        claims["binaries"] = {name: {"bytes": 1, "sha256": "0" * 64} for name in facts.IMAGES}
        report = {
            "complete": True,
            "profile": "full",
            "base": "0" * 40,
            "dirty": True,
            "finished": "2026-01-01T12:00:00+00:00",
            "facts": claims,
            "checks": [
                {
                    "key": s.key,
                    "group": s.group,
                    "command": s.command,
                    "state": "pass",
                    "code": 0,
                    "reference": s.receipt,
                    "log": "private-log",
                }
                for s in CHECKS
            ],
            "tools": dict.fromkeys(
                ("python", "packer", "prover", "z3", "bitwuzla", "unicorn", "duckdb"), "2.0.1"
            ),
            "guest": {"duckdb": "v2.0.1 test", "path": "private-machine"},
        }
        visible = json.dumps(facts.public_summary(report))
        self.assertNotIn("private-", visible)
        self.assertNotIn("command", visible)
        report["checks"][-1]["state"] = "failed"
        with self.assertRaisesRegex(ValueError, "did not pass"):
            facts.public_summary(report)
        report["checks"].pop()
        with self.assertRaisesRegex(ValueError, "check list changed"):
            facts.public_summary(report)

    def test_writer_exceptions_are_exact(self):
        writer = facts.read(facts.RESULTS / "census/index_creation.json")
        self.assertEqual(facts.proof_set("writer", writer, {}, (13, 1))["ineligible"], 2)
        for field, value in (
            ("second_solver_agreed", 0),
            ("second_solver_ineligible", 1),
            ("verdict", "UNKNOWN"),
        ):
            edited = deepcopy(writer)
            edited["local"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                facts.proof_set("writer", edited, {}, (13, 1))

    def test_elf_refusal_and_negative_controls_must_survive(self):
        ref = facts.read(facts.RESULTS / "sql/release-proofs.json")
        for location in ("elf", "negative"):
            edited = deepcopy(ref)
            if location == "elf":
                edited["elf"]["ok"] = True
            else:
                edited["missing_all_defined_premise"][0]["verdict"] = "PROVED"
            with self.subTest(location=location), self.assertRaises(ValueError):
                facts.proof_set("frontend", edited, {}, (7, 2))

    def test_changed_reader(self):
        ref = facts.read(facts.RESULTS / "stream/proofs.json")
        with self.assertRaisesRegex(ValueError, "wrong executable"):
            facts.proof_set("stream", ref, {"stream": b"other"}, (12, 1))

    def test_limits_separate_reader_and_publisher(self):
        c = facts.configuration()
        self.assertEqual(
            (c["inventory_files"], c["directory_files"], c["frame_files"], c["frame_max"]),
            (4096, 65536, 8, 64),
        )
        self.assertEqual((c["local_keys"], c["remote_keys"]), (131072, 8192))
        self.assertEqual((c["scatter_readers"], c["batch_files"], c["partial_mib"], c["exchange_mib"]),
                         (2, 4, 32, 512))
        self.assertEqual((c["r2_workers"], c["r2_batch_files"], c["r2_attempts"], c["r2_partial_mib"],
                          c["r2_scratch_mib"], c["r2_log_mib"], c["r2_result_mib"]), (2, 2, 3, 8, 48, 32, 64))
        self.assertEqual((c["checkpoint_mib"], c["checkpoint_reserve_mib"]), (1024, 1024))
        self.assertEqual(c["pool_ledger_mib"], 1)


class Runner(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.runs = self.root / "runs"
        self.out = self.runs / "attempt"
        self.out.mkdir(parents=True)
        self.record = self.root / "record.json"
        settings = patch.multiple(check, ROOT=self.root, RUNS=self.runs, RECORD=self.record)
        settings.start()
        self.addCleanup(settings.stop)

    def test_recipes(self):
        self.assertEqual(check.select("full"), CHECKS)
        self.assertEqual([s.key for s in check.select("joins")], ["tools", "layout", "joins"])
        self.assertTrue(all(s.group == "audit" and ".venv" not in s.command for s in check.select("audit")))
        self.assertTrue(all("--r2" not in s.command and "--write" not in s.command for s in CHECKS))

    def test_env(self):
        with patch.dict(
            os.environ,
            PYTHONOPTIMIZE="1",
            ZERODUCK_R2_BUCKET="unused",
            CENSUS_RESULTS="other",
            ZERODUCK_SQL_READER="baseline",
        ):
            env = check.env_for(check.select("index-tests")[-1])
        for key in ("PYTHONOPTIMIZE", "ZERODUCK_R2_BUCKET", "CENSUS_RESULTS", "ZERODUCK_SQL_READER"):
            self.assertNotIn(key, env)
        self.assertEqual(env["ML_TEST_LOCAL_BINDING"], "1")

    def test_dependency(self):
        command = Check("child", "guest", "never invoked", "no_such_program", ("vm",))
        result = check.run_check(command, self.out, {"vm": {"state": "failed"}})
        self.assertEqual(result["state"], "blocked")
        self.assertFalse((self.out / "child.log").exists())

    def test_missing_rejected_and_skipped(self):
        for key, cmd, want in [
            ("missing", "./unknown-command", "blocked"),
            ("bad", STD + " -c 'raise SystemExit(7)'", "failed"),
            ("roadmap", STD + """ -c 'print("Ran 1 test in 0.1s OK (skipped=1)")'""", "failed"),
            ("ok", STD + " -c 'import sys;print(42,file=sys.stderr)'", "pass"),
        ]:
            with self.subTest(key=key):
                result = check.run_check(Check(key, "audit", "", cmd), self.out, {})
                self.assertEqual(result["state"], want)

    def test_different_and_absent_receipt(self):
        base = self.root / "benchmarks/results"
        base.mkdir(parents=True)
        check.save(base / "test.json", {"count": 7})
        item = Check("probe", "audit", "", STD + " -c 'pass'", receipt="test.json")
        for value, want in [(None, "failed"), (8, "failed"), (7, "pass")]:
            if value is not None:
                check.save(self.out / "probe.json", {"count": value})
            self.assertEqual(check.run_check(item, self.out, {})["state"], want)
        self.assertEqual(facts.read(base / "test.json"), {"count": 7})

    def test_failed_run_preserves_record(self):
        check.save(self.record, {"previous": True})
        with (
            patch.object(facts, "fingerprints", return_value={}),
            redirect_stdout(StringIO()),
            redirect_stderr(StringIO()),
        ):
            failed = Check("broken", "audit", "", STD + " -c 'raise SystemExit(1)'")
            self.assertEqual(check.execute([failed], "full", True), 1)
            self.assertEqual(facts.read(self.record), {"previous": True})
        with self.assertRaises(ValueError):
            check.run("audit", True)

    def test_change_during_run_does_not_replace_record(self):
        check.save(self.record, {"previous": True})

        def passed(item, out, results):
            check.save(out / (item.key + ".log"), {})
            return {"key": item.key, "state": "pass", "seconds": 0}

        with (
            patch.object(facts, "fingerprints", side_effect=[{"hash": "before"}, {"hash": "after"}]),
            patch.object(facts, "audit", return_value={}),
            patch.object(check, "run_check", side_effect=passed),
            redirect_stderr(StringIO()),
            redirect_stdout(StringIO()),
        ):
            self.assertEqual(check.execute([x for x in CHECKS if x.key in ("tools", "vm")], "full", True), 1)
        self.assertIn("inputs changed", facts.read(self.runs / "latest.json")["record_error"])
        self.assertEqual(facts.read(self.record), {"previous": True})

    def test_unrelated_pass_does_not_hide_failure(self):
        for n, key, state in [(1, "probe", "failed"), (2, "unrelated", "pass")]:
            sub = self.runs / str(n)
            sub.mkdir()
            check.save(
                sub / "run.json",
                {
                    "started": str(n),
                    "run": str(n),
                    "complete": True,
                    "profile": key,
                    "checks": [{"key": key, "state": state}],
                },
            )
        buf = StringIO()
        with redirect_stdout(buf):
            self.assertEqual(facts.status(self.record, self.runs), 1)
        self.assertIn("probe failed", buf.getvalue())

    def test_timeout_is_visible_and_never_counts_as_a_pass(self):
        detail = self.root / "proof-job-42" / "example"
        detail.mkdir(parents=True)
        check.save(
            detail / "receipt.json",
            {
                "solved_queries": [
                    {"solver": "z3", "status": "sat", "ms": 9},
                    {"solver": "bitwuzla", "status": "timeout", "ms": 60264},
                ]
            },
        )
        log = self.out / "example.log"
        log.write_text('exited 1 in /test/.build/proof-job-42/example  {"verdict":"UNKNOWN"}')
        failed = {"key": "example", "state": "failed", "code": 1, "reason": "exit 1"}
        check.save(
            self.out / "run.json",
            {"started": "1", "run": "attempt", "complete": True, "profile": "full", "checks": [failed]},
        )
        buf = StringIO()
        with redirect_stdout(buf):
            self.assertEqual(facts.history(self.runs), 0)
        self.assertIn("0/1 passed", buf.getvalue())
        self.assertIn("bitwuzla timeout at example", buf.getvalue())
        self.assertEqual(failed["state"], "failed")

    def test_malformed_history(self):
        (self.out / "run.json").write_text("{")
        with redirect_stdout(StringIO()) as stdout:
            self.assertEqual(facts.history(self.runs), 1)
        self.assertIn("unreadable run", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
