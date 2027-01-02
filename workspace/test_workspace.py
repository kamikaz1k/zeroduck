"""Local controls for the check runner. Never edit a saved reference here."""

import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import BytesIO, StringIO
from pathlib import Path
from unittest.mock import patch

import check
import facts
from suites import CHANNEL_TESTS, CHECKS, STD, Check

sys.path.append(str(facts.ROOT / "benchmarks/census"))
import guest_channels as apple


class OfflineChannels(unittest.TestCase):
    def setUp(self):
        # Same protocol as the offline guest. Omit Linux CPU affinity on the host.
        script = (
            "import sys; sys.path.insert(0,sys.argv[1]); import guest_channels as a;"
            "a.relay(lambda args: a.command(args)[3:])"
        )
        self.pool = apple.Pool([sys.executable, "-IBSu", "-c", script, str(Path(apple.__file__).parent)])
        self.addCleanup(self.pool.close)

    def job(self, code, **kw):
        argv = apple.PREFIX + ["taskset", "-c", "0", sys.executable, "-IBSu", "-c", code]
        return self.pool.open(argv, **kw)

    def test_status_and_eof_stay_with_the_right_command(self):
        raw = bytes(range(256)) * 2049
        for code in (0, 3, 0):
            errors = BytesIO()
            with self.job(
                "import sys; data=sys.stdin.buffer.read(); sys.stderr.buffer.write(data[-7:]);"
                "sys.stdout.buffer.write(data[::-1]); sys.exit(" + str(code) + ")",
                stderr=errors,
            ) as p:
                self.assertEqual(p.stdin.write(raw), len(raw))
                p.stdin.close()
                self.assertEqual(p.stdout.read(), raw[::-1])
                self.assertEqual(p.wait(10), code)
                self.assertEqual(p.poll(), code)
                self.assertEqual(errors.getvalue(), raw[-7:])
        self.assertEqual((self.pool.started, self.pool.calls), (1, 3))

    def test_concurrent_and_early_exit(self):
        code = "import sys; print(sys.stdin.readline().strip(),flush=True)"
        with self.job(code) as a, self.job(code) as b:
            a.stdin.write(b"one\n")
            b.stdin.write(b"two\n")
            a.stdin.flush()
            b.stdin.flush()
            self.assertEqual(b.stdout.readline(), b"two\n")
            self.assertEqual(a.stdout.readline(), b"one\n")
            self.assertEqual(b.wait(10), 0)
            self.assertEqual(a.wait(10), 0)
        with self.job("import sys; sys.exit(2)") as p:
            p.stdin.write(b"ignored" * 10000)
            self.assertEqual(p.wait(10), 2)
        with self.job("import sys; print(len(sys.stdin.buffer.read()))") as p:
            p.stdin.close()
            self.assertEqual(p.stdout.read(), b"0\n")
        self.assertEqual((self.pool.started, self.pool.calls), (2, 4))

    def test_connection_limit_preserves_existing_sessions(self):
        with patch.object(apple, "LIMIT", 1):
            with self.job("import sys; print(len(sys.stdin.buffer.read()))") as first:
                with self.assertRaisesRegex(RuntimeError, "guest limit"):
                    self.job("print(42)")
                first.stdin.close()
                self.assertEqual(first.stdout.read(), b"0\n")
            with self.job("print(42)") as second:
                self.assertEqual(second.stdout.read(), b"42\n")
            self.assertEqual((self.pool.started, self.pool.calls), (1, 2))

    def test_reject_bad_frame_and_broken_link(self):
        with self.assertRaises(ValueError):
            apple.receive(BytesIO(apple.HEADER.pack(b"I", apple.CHUNK + 1)))
        with self.assertRaises(EOFError):
            apple.receive(BytesIO(apple.HEADER.pack(b"O", 10) + b"abc"))
        with self.assertRaises(ValueError):
            self.pool.open(["other"])
        p = self.job("import sys; sys.stdin.read()")
        with self.assertRaises(subprocess.TimeoutExpired):
            p.wait(0)
        p.terminate()
        self.assertNotEqual(p.wait(1), 0)
        self.assertEqual(self.pool.idle, [])
        with self.job("print('fresh')", bufsize=0) as p:
            self.assertEqual(os.read(p.stdout.fileno(), 128), b"fresh\n")
        self.assertEqual(self.pool.started, 2)

    def test_enabled_only_for_offline_guest_suites(self):
        with patch.dict(os.environ, {"ZD_TEST_CHANNELS": "1"}):
            for item in CHECKS:
                self.assertEqual(
                    check.env_for(item).get("ZD_TEST_CHANNELS") == "1",
                    item.key
                    in ("remote-protocol", "remote-physical", "ice-publication", "replay", "index-tests"),
                )


class Claims(unittest.TestCase):
    def test_cli_archive_stages_the_public_reader(self):
        # The archive guest receives just one prepacked ELF and has no packer.
        table = (facts.ROOT / "table").read_text()
        cli = (facts.ROOT / "benchmarks/sql/check_cli.sh").read_text()
        guest = (facts.ROOT / "benchmarks/sql/cli_guest.sh").read_text()
        public = dict(re.findall(r'([a-z|]+)\) bin="\$root/\.build/([\w-]+)"; sql_build=', table))
        staged = dict(re.findall(r'([a-z|]+)\) image=([\w-]+) ;;', cli))
        self.assertEqual(public, staged)
        default = facts.IMAGES[facts.configuration()["default"]]
        self.assertEqual([v for k,v in public.items() if "default" in k.split("|")], [default])
        self.assertIn("${4:-" + default + "}", guest)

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
                    **({"apple_channels": 1, "apple_invocations": 2} if s.key in CHANNEL_TESTS else {}),
                }
                for s in CHECKS
            ],
            "tools": dict.fromkeys(
                ("python", "packer", "prover", "z3", "bitwuzla", "unicorn", "duckdb"), "2.0.1"
            ),
            "guest": {"duckdb": "v2.0.1 test", "path": "private-machine"},
        }
        summary = facts.public_summary(report)
        self.assertEqual(summary["defaultReader"], claims["limits"]["default"])
        visible = json.dumps(summary)
        self.assertEqual(json.loads(visible)["peer"], {
            "counterexample": 9, "witness": 1, "distinct": 10576
        })
        self.assertEqual(json.loads(visible)["rounds"], {
            "counterexample": 9, "witness": 1, "distinct": 732
        })
        self.assertNotIn("private-", visible)
        self.assertNotIn("command", visible)
        guest = next(row for row in report["checks"] if row["key"] in CHANNEL_TESTS)
        with patch.dict(guest, apple_invocations=0), self.assertRaisesRegex(ValueError, "Apple session"):
            facts.public_summary(report)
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
        self.assertEqual((c["peer_window"], c["peer_window_cap"], c["peer_owner_mib"], c["peer_tx_mib"]), (256, 1024, 24, 512))
        self.assertEqual((c["writer_parents"], c["writer_block_mib"], c["writer_disk_mib"]), (4096, 16, 8192))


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
        self.assertEqual([s.key for s in check.select("join-transforms")], ["layout", "vm", "join-transforms"])
        self.assertTrue(all(s.group == "audit" and ".venv" not in s.command for s in check.select("audit")))
        self.assertTrue(all("--r2" not in s.command and "--write" not in s.command for s in CHECKS))

    def test_combined_checks_run_shared_dependencies_once(self):
        jobs = check.select("scatter-guest", "remote-protocol", "scatter-guest", "layout")
        self.assertEqual([s.key for s in jobs], ["layout", "vm", "remote-protocol", "scatter-guest"])
        self.assertEqual(check.select("pool-sharing", "audit"), check.select("audit"))
        self.assertEqual(check.select("guest", "proofs", "audit", "build"), CHECKS)

    def test_focused_run_records_scope_but_keeps_portable_record(self):
        check.save(self.record, {"previous": True})
        with (
            patch("sys.argv", ["check.py", "pool-sharing", "pool-protocol", "pool-sharing"]),
            patch.object(check, "run_check", side_effect=lambda task, *_: {
                "key": task.key, "state": "pass", "seconds": 0.01,
            }),
            redirect_stdout(StringIO()),
        ):
            self.assertEqual(check.main(), 0)
        result = facts.read(self.runs / "latest.json")
        self.assertEqual(result["profile"], "pool-sharing+pool-protocol")
        self.assertEqual([r["key"] for r in result["checks"]], ["pool-protocol", "pool-sharing"])
        self.assertEqual(facts.read(self.record), {"previous": True})

    def test_invalid_scope_is_rejected_before_running(self):
        for args in [
            ["pool-sharing", "typo"], ["audit", "history"], ["list", "build"],
            ["full", "pool-protocol"], ["pool-sharing", "full", "--record"],
            ["audit", "build", "proofs", "guest", "--record"], ["status", "--fail-fast"],
        ]:
            with self.subTest(args=args), patch.object(check, "execute") as execute:
                with (
                    patch("sys.argv", ["check.py", *args]),
                    redirect_stderr(StringIO()),
                    self.assertRaises(SystemExit) as stopped,
                ):
                    check.main()
                self.assertEqual(stopped.exception.code, 2)
                execute.assert_not_called()
        self.assertFalse((self.runs / "latest.json").exists())

    def test_env(self):
        with patch.dict(
            os.environ,
            PYTHONOPTIMIZE="1",
            ZERODUCK_R2_BUCKET="unused",
            CENSUS_RESULTS="other",
            ZD_TEST_CHANNEL_LOG="other",
            ZERODUCK_SQL_READER="baseline",
        ):
            env = check.env_for(check.select("index-tests")[-1])
        for key in ("PYTHONOPTIMIZE", "ZERODUCK_R2_BUCKET", "CENSUS_RESULTS", "ZERODUCK_SQL_READER"):
            self.assertNotIn(key, env)
        self.assertEqual(env["ML_TEST_LOCAL_BINDING"], "1")
        self.assertNotIn("ZD_TEST_CHANNEL_LOG", env)

    def test_inconclusive_proof_preserves_solver_detail_without_passing(self):
        receipt = {
            "schema": "zerolang-proof-receipt-v2",
            "ok": False,
            "verdict": "UNKNOWN",
            "padding": "x" * 450,
            "solved_queries": [{"solver": "bitwuzla", "ms": 60000, "status": "unknown"}],
        }
        script = (
            f"import sys; sys.path.insert(0, {str(facts.ROOT / 'verification')!r})\n"
            "from pathlib import Path\n"
            "from fragment_log import log_failed_receipt\n"
            "path = Path('receipt.json')\n"
            "with log_failed_receipt(path):\n"
            f"    path.write_text({json.dumps(receipt)!r})\n"
            "    raise ValueError('inconclusive proof')"
        )
        item = Check("unresolved", "proofs", "", STD + " -c " + shlex.quote(script))
        result = check.run_check(item, self.out, {})
        self.assertEqual(result["state"], "failed")
        lines = (self.out / "unresolved.log").read_text().splitlines()
        self.assertEqual(json.loads(lines[0]), receipt)

    def test_guest_counts_are_separate_from_cli_output(self):
        for i, data in enumerate(("2 8\n1 1\n", "", "1 0\n", "17 40\n", "1 2 3\n")):
            out = self.out / f"counts-{i}"
            out.mkdir()
            script = (
                'import os; print("Ran 3 tests in 0.1s"); '
                'open(os.environ["ZD_TEST_CHANNEL_LOG"], "a").write(' + repr(data) + ')'
            )
            item = Check("remote-protocol", "guest", "", STD + " -c " + shlex.quote(script))
            result = check.run_check(item, out, {})
            self.assertEqual((out / "remote-protocol.log").read_bytes(), b"Ran 3 tests in 0.1s\n")
            if i == 0:
                self.assertEqual(result["state"], "pass")
                self.assertEqual((result["apple_channels"], result["apple_invocations"]), (3, 9))
            else:
                self.assertEqual(result["state"], "failed")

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

    def test_fail_fast_stops_on_failure_or_block_but_never_records_a_subset(self):
        check.save(self.record, {"previous": True})
        check.save(self.runs / "latest.json", {"previous": True})
        for state in ("failed", "blocked"):
            before = set(self.runs.glob("*/run.json"))
            with (
                self.subTest(state=state),
                patch("sys.argv", ["check.py", "full", "--record", "--fail-fast"]),
                patch.object(facts, "fingerprints", return_value={}),
                patch.object(check, "run_check", side_effect=[
                    {"key": CHECKS[0].key, "state": "pass", "seconds": 0.01},
                    {"key": CHECKS[1].key, "state": state, "reason": "fixture"},
                ]) as run,
                redirect_stdout(StringIO()) as stdout,
                redirect_stderr(StringIO()),
            ):
                self.assertEqual(check.main(), 1)
                self.assertEqual(run.call_count, 2)
                new_run, = set(self.runs.glob("*/run.json")) - before
                latest = facts.read(new_run)
                self.assertEqual(facts.read(self.runs / "latest.json"), {"previous": True})
                self.assertEqual(latest["total"], len(CHECKS))
                self.assertEqual(latest["stopped_after"], CHECKS[1].key)
                self.assertFalse(latest["complete"])
                self.assertEqual(latest["checks"][-1]["state"], state)
                self.assertNotIn("active", latest)
                self.assertEqual(facts.read(self.record), {"previous": True})
                self.assertEqual(facts.history(self.runs), 0)
                self.assertIn("stopped after " + CHECKS[1].key, stdout.getvalue())

    def test_normal_failure_collects_remaining_checks(self):
        jobs = [Check(name, "audit", "", STD + " -c " + shlex.quote(code)) for name, code in (
            ("first", "raise SystemExit(1)"), ("last", "pass"),
        )]
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(check.execute(jobs, "audit", False), 1)
        report = facts.read(self.runs / "latest.json")
        self.assertTrue(report["complete"])
        self.assertEqual([row["state"] for row in report["checks"]], ["failed", "pass"])
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(check.execute(jobs[::-1], "audit", False, fail_fast=True), 1)
        report = facts.read(self.runs / "latest.json")
        self.assertTrue(report["complete"])
        self.assertNotIn("stopped_after", report)
        self.assertEqual([row["state"] for row in report["checks"]], ["pass", "failed"])
        with redirect_stdout(StringIO()):
            self.assertEqual(check.execute(jobs[1:], "audit", False, fail_fast=True), 0)
        self.assertTrue(facts.read(self.runs / "latest.json")["complete"])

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

        # The temporary proof directory is gone. Its private log keeps both
        # the full receipt and a 400-byte excerpt in the exception.
        raw = json.dumps(
            dict(
                schema="zerolang-proof-receipt-v2",
                verdict="UNKNOWN",
                ok=False,
                padding="x" * 450,
                solved_queries=facts.read(detail / "receipt.json")["solved_queries"],
            ),
            separators=(",", ":"),
        )
        error = f"exited 1 in /tmp/gone/left-child  {raw[:400].encode()!r}"
        log.write_text(raw + "\n" + error)
        self.assertEqual(facts.diagnosis(failed, self.out), "bitwuzla timeout at left-child (60264 ms)")
        for incomplete in (
            "",
            raw[:415],
            raw + "\n" + raw,
            raw.replace("padding", "different"),
            raw.replace('"timeout"', '"unknown"'),
        ):
            log.write_text(incomplete + "\n" + error)
            self.assertEqual(facts.diagnosis(failed, self.out), "prover returned UNKNOWN")
        self.assertEqual(failed["state"], "failed")

    def test_malformed_history(self):
        (self.out / "run.json").write_text("{")
        with redirect_stdout(StringIO()) as stdout:
            self.assertEqual(facts.history(self.runs), 1)
        self.assertIn("unreadable run", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()
