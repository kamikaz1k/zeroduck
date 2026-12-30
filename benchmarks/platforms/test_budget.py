"""Local checks for a single owner, interrupted writes and retained capacity."""

import json
import os
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / s) for s in ("elastic", "scatter", "remote_stream", "movielens")]
from endpoints import PoolClient
from pool_budget import DISK_LIMIT
from r2_pages import digest, encode
from shared import SharedPool
from test_pool import CFG, ENDPOINT, assignment, fake, response


def pool(path, resume=False, cfg=CFG, **limits):
    return SharedPool.retained(cfg, path, resume=resume, client=Mock(), **limits)


def acquire(job, size=7):
    return job.acquire(size, 2, time.monotonic() + 5)


def interrupted(path, after, operation):
    """A separate owner exits at the atomic commit boundary."""
    with pool(path, True) as p, p.admit() as job:
        if operation == "release":
            slot = acquire(job)
        replace = os.replace

        def quit_now(*args):
            if after:
                replace(*args)
            os.kill(os.getpid(), signal.SIGKILL)

        with patch("attached.os.replace", quit_now):
            if operation == "release":
                job.release(slot)
            elif operation == "read":
                job.index(11)
            else:
                acquire(job)
    raise AssertionError("missed fault")


class Budget(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.db = self.base / "retained"

    def test_exclusive_open_and_refuse_empty_resume(self):
        with self.assertRaises(FileNotFoundError), pool(self.db, True):
            pass
        with pool(self.db) as old:
            with self.assertRaises(FileExistsError), pool(self.db):
                pass
            with self.assertRaises(BlockingIOError), pool(self.db, True):
                pass
        with self.assertRaisesRegex(ValueError, "closed"), old.admit():
            pass
        with pool(self.db, True) as p:
            self.assertFalse(p.summary()["calls"])
        (self.db / "head").unlink()
        with self.assertRaises(FileNotFoundError), pool(self.db, True):
            pass

    def test_no_policy_or_endpoint_change(self):
        with pool(self.db):
            pass
        for change in [
            {"max_calls": 1},
            {"max_bytes": 2},
            {"max_gets": 3},
            {"data_bytes_s": 4},
            {"max_inflight_bytes": 16},
            {"hold_uncertain": False},
            {"cfg": dict(CFG, workers=[ENDPOINT])},
            {
                "cfg": dict(
                    CFG, workers=[ENDPOINT, {"url": ENDPOINT["url"].replace("9911", "9912")}]
                )
            },
            {"cfg": dict(CFG, origin={"mode": "emulator", "bucket": "other"})},
        ]:
            with (
                self.subTest(change=change),
                self.assertRaises(ValueError),
                pool(self.db, True, **change),
            ):
                pass

    def test_counters_survive_lost_and_successful_attempts(self):
        for i, limit in enumerate(({"max_gets": 5}, {"max_calls": 2}, {"max_bytes": 26})):
            key = self.base / str(i)
            with pool(key, **limit) as first, first.admit() as a:
                a.index(11)
                a.release(acquire(a), lost=True)
            with pool(key, True, **limit) as p, p.admit() as b:
                ep = acquire(b, 8)
                self.assertIs(ep, p.channels[1])
                b.release(ep)
            with pool(key, True, **limit) as p, p.admit() as c:
                self.assertEqual((p.calls, p.bytes, p.gets, p.live), (2, 26, 5, 7))
                with self.assertRaisesRegex(ValueError, "read budget"):
                    acquire(c)
                self.assertEqual((p.calls, p.bytes, p.gets, p.live), (2, 26, 5, 7))

    def test_inflight_headroom_and_hold_every_slot(self):
        with pool(self.db, max_inflight_bytes=11) as p, p.admit() as a:
            a.release(acquire(a), lost=True)
        with pool(self.db, True, max_inflight_bytes=11) as p, p.admit() as b:
            with self.assertRaisesRegex(ValueError, "capacity held"):
                acquire(b, 5)
            b.release(acquire(b, 4), lost=True)
        with pool(self.db, True, max_inflight_bytes=11) as p, p.admit() as c:
            with self.assertRaisesRegex(ValueError, "capacity held"):
                acquire(c, 2)
            c.index(1)  # No dispatch is needed for an index miss.
            self.assertEqual((len(p.held), p.live, p.calls, p.bytes), (2, 11, 2, 12))

    def test_no_extra_rate_burst(self):
        opts = {"max_inflight_bytes": 50, "data_bytes_s": 25}
        with patch("shared.monotonic_ns", return_value=0):
            with pool(self.db, **opts) as p:
                self.assertEqual(p.refill(50), 0)
            with pool(self.db, True, **opts) as p:
                self.assertEqual(p.refill(50), 2)

    def test_persist_before_issuing_any_grant(self):
        t = assignment()
        store = fake()
        with pool(self.db) as p, p.admit() as a:

            def confirm(*args):
                meta = json.loads((self.db / "head").read_bytes()[32:])
                self.assertEqual(meta["slots"], [t.size, 0])
                self.assertEqual(meta["bytes"], t.size)
                return encode(response(t))

            p.channels[0].send = confirm
            reply = Mock()
            client = PoolClient(CFG, allocation=a)
            client.call(store, None, t, 1, None, timeout=4, fault=None, codec="raw", reply=reply)
            reply.assert_called_once()
        with pool(self.db, True) as p:
            self.assertEqual((p.calls, p.live, p.bytes), (1, 0, t.size))
        for path in self.db.iterdir():
            for forbidden in [
                b"X-Amz",
                b"127.0.0.1",
                t.key.encode(),
                b"feature_id",
                b"worker-token",
            ]:
                self.assertNotIn(forbidden, path.read_bytes())

    def test_uncertain_sync_freezes_until_reopened(self):
        for after in (False, True):
            key = self.base / str(after)
            with pool(key) as p, p.admit() as a:
                store = fake()
                client = PoolClient(CFG, allocation=a)
                p.channels[0].send = Mock()
                # fsync of the temporary file, then fsync of the directory.
                fail = [None, OSError("sync")] if after else [OSError("sync")]
                with patch("attached.os.fsync", side_effect=fail), self.assertRaises(OSError):
                    client.call(
                        store,
                        None,
                        assignment(),
                        1,
                        None,
                        timeout=3,
                        fault=None,
                        codec="raw",
                        reply=Mock(),
                    )
                store.sign.assert_not_called()
                p.channels[0].send.assert_not_called()
                with self.assertRaisesRegex(ValueError, "uncertain"):
                    a.index(1)
            with pool(key, True) as p:
                self.assertEqual((p.calls, len(p.held)), (int(after), int(after)))

    def test_release_failure_quarantines(self):
        with pool(self.db) as p, p.admit() as a:
            ep = acquire(a)
            with (
                patch("attached.os.replace", side_effect=OSError("failed")),
                self.assertRaises(OSError),
            ):
                a.release(ep)
            self.assertEqual(len(p.held), 1)
            with self.assertRaises(ValueError):
                acquire(a)
        with pool(self.db, True) as p:
            self.assertEqual((p.calls, p.live), (1, 7))

    def test_termination_before_and_after_replacement(self):
        for op in ("reserve", "release", "read"):
            for after in (False, True):
                key = self.base / (op + str(after))
                with pool(key):
                    pass
                proc = subprocess.run(
                    [
                        sys.executable,
                        "-B",
                        "-S",
                        __file__,
                        "--interrupt",
                        str(key),
                        str(int(after)),
                        op,
                    ],
                    check=False,
                    timeout=10,
                )
                self.assertEqual(proc.returncode, -signal.SIGKILL)
                with pool(key, True) as p:
                    n = int(op == "release" or (op == "reserve" and after))
                    hold = int((op == "release" and not after) or (op == "reserve" and after))
                    reads = int(op == "read" and after)
                    self.assertEqual(
                        (p.calls, p.bytes, p.live, p.gets),
                        (n, 7 * n + 11 * reads, 7 * hold, 2 * n + reads),
                    )

    def test_group_sync_blocks_all_readers_until_committed(self):
        with pool(self.db) as p, p.admit() as a, ThreadPoolExecutor(4) as threads:
            first, second = Event(), Event()
            paused, batched = Event(), Event()
            put = p.ledger.disk.put
            frames = []

            def slow(*args, **kwargs):
                frames.append(json.loads(args[2])["bytes"])
                (first if len(frames) == 1 else second).set()
                self.assertTrue((paused if len(frames) == 1 else batched).wait(5))
                return put(*args, **kwargs)

            with patch.object(p.ledger.disk, "put", side_effect=slow):
                one = threads.submit(a.index, 11)
                self.assertTrue(first.wait(3))
                others = [threads.submit(a.index, x) for x in (1, 2, 3)]
                stop = time.monotonic() + 3
                while p.summary()["gets"] < 4 and time.monotonic() < stop:
                    time.sleep(0.001)
                self.assertEqual(p.summary()["gets"], 4)
                self.assertFalse(one.done() or any(f.done() for f in others))
                paused.set()
                self.assertTrue(second.wait(3))
                one.result(3)
                self.assertFalse(any(f.done() for f in others))
                batched.set()
                for f in others:
                    f.result(3)
                self.assertEqual(frames, [11, 17])
        with pool(self.db, True) as p:
            self.assertEqual((p.bytes, p.gets, p.calls), (17, 4, 0))

    def test_mixed_callers_and_exact_quota(self):
        with pool(self.db, active=4, max_calls=24) as p:

            def unit(i):
                with p.admit() as a:
                    a.index(4)
                    a.release(acquire(a, i + 2))

            with ThreadPoolExecutor(6) as group:
                list(group.map(unit, range(24)))
        self.assertEqual(len(list(self.db.iterdir())), 3)
        with pool(self.db, True, max_calls=24) as p:
            self.assertEqual(
                (p.calls, p.bytes, p.gets, p.live), (24, sum(range(2, 26)) + 24 * 4, 72, 0)
            )
            self.assertLess(p.ledger.disk.used, 1024)

    def test_corrupt_or_impossible_state_refused(self):
        with pool(self.db):
            pass
        path = self.db / "head"
        raw = path.read_bytes()
        path.write_bytes(raw[:-1] + b"?")
        with self.assertRaisesRegex(ValueError, "corrupt"), pool(self.db, True):
            pass
        for change in (
            {"calls": True},
            {"bytes": 0, "gets": 1},
            {"slots": [2, 0]},
            {"slots": [0]},
            {"extra": 1},
        ):
            bad = encode(dict(json.loads(raw[32:]), **change))
            path.write_bytes(bytes.fromhex(digest(bad)) + bad)
            with self.assertRaises(ValueError), pool(self.db, True):
                pass

    def test_quota_includes_orphan_files(self):
        with pool(self.db):
            pass
        with (self.db / ".pending-extra").open("wb") as f:
            f.truncate(DISK_LIMIT)
        with self.assertRaisesRegex(ValueError, "disk quota"), pool(self.db, True):
            pass


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--interrupt":
        interrupted(Path(sys.argv[2]), bool(int(sys.argv[3])), sys.argv[4])
    else:
        unittest.main()
