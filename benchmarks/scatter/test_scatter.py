"""Linux ARM64 tests against independent DuckDB answers and adversarial deliveries."""

import io
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from coordinator import DEFAULT_OPTIONS, DEFAULT_POOL, Options, Pool, Window, run
from entry import Mounted, invoke
from native import LostWorker, Native, Partial, Zero, image_sha
from r2_pages import MIB, Local, digest, encode, hexword, read_ticket
from scatter_limits import MAX_FILES, MAX_READERS
from worker import MAX_BODY, VERSION, Task, decode, execute

ROOT = Path(os.environ["ZD_SCATTER_FIXTURES"])
BIN = Path(os.environ["ZD_SCATTER_BIN"])
ENGINE = Zero(BIN)
TOTALS = {"comparisons": 0, "overflow_runs": 0, "retries": 0}
FAIL = (BrokenPipeError, ValueError, OSError)


class Study:
    def __init__(self, folder):
        self.path = ROOT / folder
        self.store = Local(
            self.path / "objects", self.path / "data" if (self.path / "data").is_dir() else None
        )
        self.ticket = read_ticket(self.path / "pin")
        self.reference = json.loads((self.path / "reference.json").read_bytes())["cases"]

    def sql(self, name):
        return self.reference[name]["sql"]

    def query(self, name, pool=DEFAULT_POOL, opts=DEFAULT_OPTIONS, engine=ENGINE, **kw):
        return run(engine, self.store, self.ticket, self.sql(name), opts, pool, **kw)


FIRST, SECOND, MODEL = (Study(f) for f in ("first", "second", "model"))


class Correctness(unittest.TestCase):
    def compare(self, study, name, **kw):
        dest = io.BytesIO()
        row = study.query(name, output=dest, **kw)
        expected = study.reference[name]["answer"]
        self.assertEqual(row["answer"], expected)
        self.assertEqual(digest(dest.getvalue()), expected["sha"])
        self.assertEqual(row["tasks"], row["stats"]["consumed"])
        self.assertEqual(
            row["tasks"], (row["files"] + row["pool"]["batch_files"] - 1) // row["pool"]["batch_files"]
        )
        self.assertLessEqual(row["peak_tasks"], row["pool"]["readers"] * 2)
        self.assertLessEqual(
            row["worker_stage"] * row["pool"]["readers"], kw.get("opts", Options()).stage_mib * MIB
        )
        self.assertLessEqual(row["partial_bytes"], row["pool"]["exchange_mib"] * MIB)
        if not row["retries"]:
            self.assertEqual(row["charged_bytes"], row["data_bytes"])
            self.assertEqual(row["charged_gets"], row["data_gets"])
        TOTALS["comparisons"] += 1
        TOTALS["overflow_runs"] += (row["worker_runs"] or 0) + row["stats"]["runs"]
        TOTALS["retries"] += row["retries"]
        return row

    def test_two_pins_and_bag_semantics(self):
        for study in (FIRST, SECOND):
            for name in study.reference:
                for scan in (False, True):
                    baseline = None
                    for workers, batch in ((1, 8), (2, 3), (4, 1)):
                        with self.subTest(pin=study.path.name, case=name, scan=scan, readers=workers):
                            row = self.compare(
                                study,
                                name,
                                pool=Pool(workers, batch),
                                opts=Options(scan=scan, groups=127),
                            )
                            if name == "high":
                                self.assertGreater(row["worker_runs"], 0)
                                self.assertGreater(row["stats"]["runs"], 0)
                                self.assertGreater(row["partial_bytes"], 2 * 65536)
                            if baseline:
                                self.assertEqual(row["plan_sha"], baseline)
                            baseline = row["plan_sha"]
                            if scan:
                                self.assertEqual(row["files"], 12)

    def test_seeded_mixed_schedules(self):
        rng = random.Random(41971)
        for name in MODEL.reference:
            for scan in (False, True):
                with self.subTest(case=name, scan=scan):
                    row = self.compare(
                        MODEL,
                        name,
                        opts=Options(
                            scan=scan,
                            groups=2,
                            frame=rng.choice([1, 7, 8, 64]),
                            cache_pages=rng.choice([0, 2]),
                        ),
                        pool=Pool(rng.choice([1, 2, 4]), rng.choice([1, 3, 8])),
                    )
                    if scan:
                        self.assertEqual(row["files"], 128)
                    elif name == "missing":
                        self.assertEqual(row["tasks"], 0)
                    elif name == "dense-groups":
                        self.assertGreater(row["stats"]["runs"], 0)

    def test_every_pool_width_and_full_window(self):
        # Block the first wave until every slot has a worker. This covers
        # oversubscription and makes a silently serial executor fail the test.
        for readers in range(1, MAX_READERS + 1):
            batch = readers % MAX_FILES + 1
            gate = threading.Barrier(readers, timeout=15)

            def together(*args, gate=gate):
                if json.loads(args[2])["number"] <= gate.parties:
                    gate.wait()
                return execute(*args)

            with self.subTest(readers=readers, batch=batch):
                row = self.compare(
                    MODEL,
                    "dense-groups" if readers % 2 == 0 else "dense",
                    pool=Pool(readers, batch),
                    opts=Options(groups=2, frame=7),
                    worker=together,
                )
                self.assertEqual(row["files"], 128)
                self.assertEqual(row["peak_tasks"], min(2 * readers, row["tasks"]))
                if readers == MAX_READERS:
                    self.assertEqual(row["peak_tasks"], 2 * MAX_READERS)

    def test_real_child_termination_and_lost_ack(self):
        class CrashOnce(Zero):
            fail = True

            def partial(self, *args):
                proc, data = super().partial(*args)
                if self.fail:
                    self.fail = False
                    proc.p.kill()
                return proc, data

        def lose_ack(engine, store, payload, key, attempt, dest):
            reply = execute(engine, store, payload, key, attempt, dest)
            if attempt == 1 and json.loads(reply)["number"] == 3:
                raise LostWorker("lost reply after closing the partial")
            return reply

        for engine, worker in [(CrashOnce(BIN), execute), (ENGINE, lose_ack)]:
            row = self.compare(FIRST, "sum", pool=Pool(1, 2), engine=engine, worker=worker)
            self.assertEqual(row["retries"], 1)
            self.assertGreater(row["charged_gets"], row["data_gets"])
            self.assertGreater(row["charged_bytes"], row["data_bytes"])

    def test_delayed_first_task_and_publisher_switch(self):
        starts, order = [], []
        stop = threading.Event()
        latest = [FIRST]
        with tempfile.TemporaryDirectory() as directory:
            ptr = Path(directory) / "pin"
            shutil.copyfile(FIRST.path / "pin", ptr)
            pin = read_ticket(ptr)

            def delayed(engine, store, payload, key, attempt, dest):
                spec = json.loads(payload)
                n = spec["number"]
                self.assertEqual(spec["snapshot"], digest(encode(pin)))
                starts.append(n)
                if n == 1:
                    self.assertTrue(stop.wait(10), "other workers did not progress")
                    self.assertEqual(sorted(starts), [1, 2, 3, 4])
                receipt = execute(engine, store, payload, key, attempt, dest)
                order.append(n)
                if n == 4:
                    latest[0] = SECOND
                    shutil.copyfile(SECOND.path / "pin", ptr)
                    stop.set()
                return receipt

            row = self.compare(latest[0], "winner", pool=Pool(2, 1), worker=delayed)
            self.assertEqual(row["peak_tasks"], 4)
            self.assertLess(order.index(4), order.index(1))
            self.assertEqual(row["answer"]["preview"], "42,48\n")
            self.assertEqual(read_ticket(ptr), SECOND.ticket)
            self.assertEqual(self.compare(latest[0], "winner")["answer"]["preview"], "11,200\n")

    def test_failure_cannot_release_an_answer(self):
        def worker_failure(*args):
            raise LostWorker("transient")

        def bad_result(*args):
            receipt = execute(*args)
            if json.loads(receipt)["number"] == 5:
                dest = args[-1]
                raw = dest.read_bytes()
                dest.write_bytes(raw[:-1] + bytes([raw[-1] ^ 1]))
            return receipt

        def cross_job(*args):
            reply = json.loads(execute(*args))
            reply["key"] = "0" * 64
            return encode(reply)

        def truncated(*args):
            receipt = execute(*args)
            args[-1].write_bytes(b"bad")
            return receipt

        # With frame=1, several earlier tasks finish before the planner
        # discovers that it cannot admit the rest of the snapshot.
        for worker, label, opts, pool in [
            (worker_failure, "attempts exhausted", Options(), Pool(1, 1, 2)),
            # The first two tasks cost 2+1 ranges. Only the retry crosses 3.
            (worker_failure, "attempt transfer budget", Options(reads=3, frame=1), Pool(1, 1, 2)),
            (bad_result, "partial integrity", Options(), Pool(2, 1)),
            (cross_job, "mixed task", Options(), Pool(1, 1)),
            (truncated, "truncated partial", Options(), Pool(1, 1)),
            (execute, "Range planning stopped", Options(reads=8, frame=1), Pool(1, 1)),
            (execute, "spill", Options(groups=1, scratch_mib=0), Pool(1, 1)),
        ]:
            with self.subTest(error=label):
                dest = io.BytesIO()
                with self.assertRaisesRegex(ValueError, label):
                    FIRST.query("winner", worker=worker, opts=opts, pool=pool, output=dest)
                self.assertEqual(dest.getvalue(), b"")

    def test_source_and_last_seal(self):
        span = FIRST.store.span

        def damage(obj, start, stop, kind):
            raw = span(obj, start, stop, kind)
            return raw[:-1] + bytes([raw[-1] ^ 1]) if kind == "data" else raw

        for shunt in [
            patch.object(FIRST.store, "span", damage),
            patch("coordinator.LocalPlanner.finish", side_effect=ValueError("lost plan seal")),
            patch("coordinator.LocalPlanner.finish", return_value=None),
        ]:
            dest = io.BytesIO()
            with shunt, self.assertRaises(ValueError):
                FIRST.query("complete", output=dest)
            self.assertEqual(dest.getvalue(), b"")
        with self.assertRaisesRegex(ValueError, "unrelated pin"):
            run(
                ENGINE,
                FIRST.store,
                dict(FIRST.ticket, identity=SECOND.ticket["identity"]),
                FIRST.sql("sum"),
            )

    def test_no_publication_after_late_error(self):
        class BadStats(Zero):
            def stats(self, lines, files, groups, scratch):
                if files == 3:  # three gather frames, each worker consumes four files
                    raise ValueError("damaged completion after CSV")
                return super().stats(lines, files, groups, scratch)

        for ctx, problem, engine in [
            (
                patch(
                    "coordinator.file_digest",
                    return_value=unittest.mock.Mock(hexdigest=lambda: "0" * 64),
                ),
                "CSV integrity",
                ENGINE,
            ),
            (patch("coordinator.file_digest"), "damaged completion", BadStats(BIN)),
        ]:
            dest = io.BytesIO()
            with ctx, self.assertRaisesRegex(ValueError, problem):
                FIRST.query("winner", pool=Pool(2, 4), engine=engine, output=dest)
            self.assertEqual(dest.getvalue(), b"")

    def test_wrong_inputs_and_non_mergeable_sql(self):
        for sql in (
            "SELECT * FROM t",
            "SELECT COUNT(*) FROM t",
            "SELECT COUNT(*) FROM t WHERE feature_id>1",
            "SELECT SUM(value_count),MIN(value_count) FROM t WHERE feature_id=7",
            "SELECT MAX(value_count) FROM t WHERE feature_id=7",
            "SELECT cell_id,SUM(value_count) FROM t WHERE feature_id=7 GROUP BY 1",
            "SELECT COUNT(DISTINCT cell_id) FROM t WHERE feature_id=7",
        ):
            with self.subTest(sql=sql), self.assertRaises(FAIL):
                run(ENGINE, FIRST.store, FIRST.ticket, sql)
        with tempfile.TemporaryDirectory() as root:
            for name in [*Zero.coordinator_files, "partial"]:
                shutil.copyfile(BIN / name, Path(root) / name)
            for name in [*Zero.coordinator_files, "partial"]:
                dst = Path(root) / name
                dst.write_bytes(b"wrong")
                with self.assertRaisesRegex(ValueError, "wrong"):
                    Zero(root)
                shutil.copyfile(BIN / name, dst)


class StateMachine(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.state = Window(self.work, Options(), Pool(1, 1, 2, 1, 1))
        self.sink = io.BytesIO()
        self.sink.send = self.sink.write

    def issue(self, n):
        data = str(n).encode()
        self.state.issue(Task(n, digest(data), data, 1, 2, 64))
        _, key, attempt, path = self.state.lease(n)
        path.write_bytes(data)
        return {
            "key": key,
            "version": VERSION,
            "number": n,
            "attempt": attempt,
            "size": len(data),
            "sha": digest(data),
            "usage": {"rc": 0, "user_us": 1, "system_us": 2, "rss_kib": 3},
            "stage": 48,
            "stats": {"consumed": 1},
        }

    def test_reorder_duplicates_late_and_missing(self):
        a, b = self.issue(1), self.issue(2)
        with self.assertRaises(ValueError):
            self.issue(3)
        self.assertTrue(self.state.deliver(2, 1, encode(b)))
        self.assertFalse(self.state.deliver(2, 1, encode(b)))
        self.assertFalse(self.state.deliver(2, 1, encode(dict(b, usage=dict(b["usage"], rss_kib=5)))))
        with self.assertRaisesRegex(ValueError, "conflicting reply"):
            self.state.deliver(2, 1, encode(dict(b, sha=a["sha"])))
        self.state.flush(ENGINE, self.sink)
        self.assertEqual(self.sink.getvalue(), b"")
        with self.assertRaisesRegex(ValueError, "missing work"):
            self.state.close(2, 2, 4, 128)
        *_, path = self.state.lease(1)
        self.assertFalse(self.state.deliver(1, 1, encode(a)))
        path.write_bytes(b"1")
        self.assertTrue(self.state.deliver(1, 2, encode(dict(a, attempt=2))))
        self.state.flush(ENGINE, self.sink)
        self.assertFalse(self.state.deliver(1, 2, encode(dict(a, attempt=2))))
        self.assertEqual(self.sink.getvalue(), ENGINE.header(1, 1) + b"1" + ENGINE.header(2, 1) + b"2")
        self.assertEqual(self.state.close(2, 2, 4, 128)["partial_bytes"], 2)
        with self.assertRaisesRegex(ValueError, "plan coverage"):
            self.state.close(2, 1, 4, 128)

    def test_wrong_job_attempt_and_quota(self):
        a, b = self.issue(1), self.issue(2)
        for name, value in (
            ("version", "ZDS2"),
            ("number", 2),
            ("attempt", 2),
            ("key", b["key"]),
            ("usage", {"rc": 1}),
            ("stats", {"consumed": 0}),
            ("size", MIB + 1),
            ("stage", 0),
        ):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.state.deliver(1, 1, encode(dict(a, **{name: value})))
        for n, attempt in ((0, 1), (3, 1), (True, 1), (1, 0), (1, 2)):
            with self.assertRaises(ValueError):
                self.state.deliver(n, attempt, encode(a))
        self.assertTrue(self.state.deliver(2, 1, encode(dict(b, size=MIB))))
        with self.assertRaisesRegex(ValueError, "exchange budget"):
            self.state.deliver(1, 1, encode(a))

    def test_bounds(self):
        for kw in (
            {"readers": 0},
            {"readers": 17},
            {"batch_files": 9},
            {"attempts": 5},
            {"partial_mib": 0},
            {"exchange_mib": -1},
        ):
            with self.assertRaises(ValueError):
                Pool(**kw)
        with self.assertRaises(ValueError):
            self.issue(2)


class Portable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        first = []

        def capture(*args):
            if not first:
                first.append(args[2:4])
            return execute(*args)

        FIRST.query("winner", pool=Pool(1, 2), worker=capture)
        cls.payload, cls.key = first[0]

    def test_reject_modified_request(self):
        self.assertNotIn(b"/inputs", self.payload)
        self.assertNotIn(b"/tmp", self.payload)
        self.assertNotIn(b"credential", self.payload)
        for payload in [self.payload[:-1], b"\0" * (MAX_BODY + 1)]:
            with self.assertRaises(ValueError):
                decode(payload, self.key, ENGINE.image)
        for bad in (
            "version",
            "groups",
            "stage",
            "id",
            "ranges",
            "duplicate",
            "slot",
            "empty",
            "image",
            "extra",
        ):
            d = json.loads(self.payload)
            if bad == "version":
                d["version"] = "unknown"
            if bad == "groups":
                d["groups"] = True
            if bad == "stage":
                d["stage_limit"] = 1
            if bad == "id":
                d["inputs"][0][0] = -1
            if bad == "ranges":
                d["inputs"][0][3][0][0] += 1
            if bad == "duplicate":
                d["inputs"][1][0] = d["inputs"][0][0]
            if bad == "slot":
                d["inputs"][0][2] = [64]
            if bad == "empty":
                d["inputs"] = []
            if bad == "image":
                d["image"] = "0" * 64
            if bad == "extra":
                d["path"] = "/tmp"
            raw = encode(d)
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                decode(raw, digest(raw), ENGINE.image)

    def test_cancellation_between_ranges_during_native_work_and_before_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            tasks, scratch, out = [Path(tmp) / name for name in ("tasks", "scratch", "results")]
            for root in (tasks, scratch, out):
                root.mkdir()
            (tasks / self.key).write_bytes(self.payload)
            store = Mounted(tasks, FIRST.path / "data", out)
            event = {"version": VERSION, "key": self.key, "attempt": 1}
            stop = threading.Event()
            child = []
            span = store.span

            def expire_after_read(*args):
                data = span(*args)
                stop.set()
                return data

            def expire_while_silent(engine, *args):
                calls = 0

                def guard():
                    nonlocal calls
                    calls += 1
                    if calls == 2:
                        stop.set()
                    engine.guard()

                cmd = [sys.executable, "-B", "-S", "-c", "import time; time.sleep(3)"]
                child.append(Native(cmd, guard=guard))
                return child[-1], b""

            def expire_before_link(path):
                result = image_sha(path)
                stop.set()
                return result

            for test, change in [
                ("range", patch.object(store, "span", expire_after_read)),
                ("native", patch.object(Partial, "partial", expire_while_silent)),
                ("link", patch("entry.image_sha", expire_before_link)),
            ]:
                stop.clear()
                with self.subTest(phase=test), change, self.assertRaisesRegex(ValueError, "cancelled"):
                    invoke(event, store, BIN, scratch=scratch, cancelled=stop.is_set)
                self.assertEqual(list(out.iterdir()), [])
                self.assertEqual(list(scratch.iterdir()), [])
            self.assertEqual(len(child), 1)
            self.assertLess(child[0].p.returncode, 0)
            receipt = invoke(event, store, BIN, scratch=scratch)
            self.assertEqual(image_sha(out / receipt["sha"]), receipt["sha"])

    def test_isolated_process_and_importable_handler(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            # Copy only the deployment artifact. No checkout, planner, index,
            # snapshot receipt, credentials or coordinator in the import path.
            program = work / "app"
            with ZipFile(ROOT / "worker.zip") as bundle:
                names = bundle.namelist()
                self.assertEqual(names, sorted(p.name for p in (ROOT / "bundle").iterdir()))
                self.assertEqual(bundle.getinfo("partial").external_attr >> 16, 0o100755)
                for name in names:
                    self.assertEqual(bundle.read(name), (ROOT / "bundle" / name).read_bytes())
                bundle.extractall(program)
            # Python zipfile does not restore permissions. The entry must run from a read-only mount.
            (program / "partial").chmod(0o755)
            self.assertFalse((program / "plan").exists())
            self.assertFalse((program / "gather").exists())
            local, tasks, out, scratch = (work / f for f in ("local", "tasks", "results", "scratch"))
            for d in (local, tasks, out, scratch):
                d.mkdir()
            control = json.loads(execute(ENGINE, FIRST.store, self.payload, self.key, 1, local / "one"))
            (tasks / self.key).write_bytes(self.payload)
            env = {
                "ZD_TASKS": str(tasks),
                "ZD_RESULTS": str(out),
                "ZD_DATA": str(FIRST.path / "data"),
                "TMPDIR": str(scratch),
                "PATH": "/usr/bin:/bin",
            }
            event = {"version": VERSION, "key": self.key, "attempt": 1}
            handler = (
                "import entry,json,sys; from types import SimpleNamespace; "
                "c=SimpleNamespace(get_remaining_time_in_millis=lambda: 30000); "
                "print(json.dumps(entry.lambda_handler(json.load(sys.stdin),c)))"
            )
            for cmd in (["entry.py"], ["-c", handler]):
                proc = subprocess.run(
                    [sys.executable, "-B", "-S", *cmd],
                    input=encode(event),
                    cwd=program,
                    env=env,
                    capture_output=True,
                    check=False,
                    timeout=30,
                )
                self.assertEqual(proc.returncode, 0, proc.stderr)
                receipt = json.loads(proc.stdout)
                for field in ("key", "number", "attempt", "sha", "size", "stats", "stage", "version"):
                    self.assertEqual(receipt[field], control[field])
                self.assertEqual((out / receipt["sha"]).read_bytes(), (local / "one").read_bytes())
                self.assertEqual(list(scratch.iterdir()), [])
            self.assertEqual(len(list(out.iterdir())), 1)
            for cmd in (["-c", handler.replace("30000", "1")], ["entry.py"]):
                if cmd == ["entry.py"]:
                    (tasks / self.key).write_bytes(self.payload + b"!")  # wrong descriptor
                proc = subprocess.run(
                    [sys.executable, "-B", "-S", *cmd],
                    input=encode(event),
                    cwd=program,
                    env=env,
                    capture_output=True,
                    check=False,
                    timeout=30,
                )
                self.assertNotEqual(proc.returncode, 0)
                self.assertEqual(proc.stdout, b"")
                self.assertEqual(list(scratch.iterdir()), [])
                self.assertEqual(len(list(out.iterdir())), 1)

    def test_complete_query_via_packaged_processes(self):
        with tempfile.TemporaryDirectory() as name:
            work = Path(name)
            app = work / "app"
            shutil.copytree(ROOT / "bundle", app)
            tasks, results, scratch = (work / d for d in ("tasks", "results", "scratch"))
            for path in (tasks, results, scratch):
                path.mkdir()
            env = {
                "ZD_TASKS": str(tasks),
                "ZD_RESULTS": str(results),
                "ZD_DATA": str(FIRST.path / "data"),
                "TMPDIR": str(scratch),
                "PATH": "/usr/bin:/bin",
            }
            entry = (
                "import entry,json,sys; from types import SimpleNamespace; "
                "c=SimpleNamespace(get_remaining_time_in_millis=lambda: 30000); "
                "print(json.dumps(entry.lambda_handler(json.load(sys.stdin),c)))"
            )
            deliveries = []

            def ship(engine, store, payload, key, attempt, dest):
                n = json.loads(payload)["number"]
                task = tasks / key
                if attempt == 1:
                    task.write_bytes(payload)
                else:
                    self.assertEqual(task.read_bytes(), payload)
                mode = "handler" if (n + attempt) % 2 else "command"
                deliveries.append((n, attempt, mode))
                cmd = ["-c", entry] if mode == "handler" else ["entry.py"]
                event = encode({"version": VERSION, "key": key, "attempt": attempt})
                p = subprocess.run(
                    [sys.executable, "-B", "-S", *cmd],
                    input=event,
                    capture_output=True,
                    check=False,
                    cwd=app,
                    env=env,
                    timeout=30,
                )
                self.assertEqual(p.returncode, 0, p.stderr)
                receipt = json.loads(p.stdout)
                if n == 1 and attempt == 1:
                    raise LostWorker("reply lost after publishing to a separate store")
                shutil.copyfile(results / hexword(receipt["sha"]), dest)
                return encode(receipt)

            for query in ("winner", "nullable", "high"):
                deliveries.clear()
                row = FIRST.query(query, pool=Pool(2, 2), opts=Options(groups=127), worker=ship)
                self.assertEqual(row["answer"], FIRST.reference[query]["answer"])
                self.assertEqual(row["retries"], 1)
                self.assertEqual(row["tasks"] + 1, len(deliveries))
                self.assertIn((1, 1, "command"), deliveries)
                self.assertIn((1, 2, "handler"), deliveries)
                self.assertEqual(list(scratch.iterdir()), [])
                TOTALS["comparisons"] += 1
                TOTALS["retries"] += row["retries"]
                TOTALS["overflow_runs"] += (row["worker_runs"] or 0) + row["stats"]["runs"]


if __name__ == "__main__":
    result = unittest.main(verbosity=2, exit=False).result
    print(json.dumps(TOTALS), flush=True)
    sys.exit(int(not result.wasSuccessful()))
