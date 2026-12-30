"""Offline controls for the checkpoint protocol. No bucket or container commands."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("scatter", "remote_stream", "movielens")]
import os
import random
import socket
import tempfile
import unittest
import zlib
from types import SimpleNamespace
from unittest.mock import Mock, patch

from attached import RESERVE, Attached
from command import parameters, parser
from envelope import pack, unpack
from exchange_wire import Link
from fleet import Fleet, Guest
from journal import Journal, document
from objects import Conflict, Store, deadline_at, time_left
from query import Options
from r2_pages import MIB, Blob, digest, encode
from scatter_limits import Pool
from worker import Task


class Memory:
    """Small linearizable object store. No list, delete or multi-key transactions."""

    def __init__(self):
        self.objects = {}
        self.puts = 0

    def put(self, job, kind, body, *, match=None):
        key = (job, kind, None if kind in ("job", "head") else digest(body))
        old, raw = self.objects.get(key, (None, None))
        if old != match:
            if raw == body:
                return old
            raise Conflict("changed owner")
        self.puts += 1
        self.objects[key] = (str(self.puts), body)
        return str(self.puts)

    def get(self, job, kind, key=None):
        return self.objects[job, kind, key]


SPEC = {"test": "initial"}
JOB = digest(encode(SPEC))


def batch(start, n=2):
    tasks = []
    for i in range(start, start + n):
        raw = encode({"i": i})
        tasks.append(Task(i, digest(raw), raw, 1, 2, 10))
    return tasks


def replies(log):
    return [
        {"key": task, "attempt": a, "number": i + 1 + log.head["accepted"], "size": 3}
        for i, (task, a) in enumerate(log.head["active"])
    ]


def proof(n):
    return {"tasks": n, "partial_bytes": n * 3, "answer": digest(b"ok")}


class Handover(unittest.TestCase):
    def setUp(self):
        self.store = Memory()
        self.opts = Options()
        self.pool = Pool(readers=1, attempts=3)
        self.j = self.new()
        self.j.start(SPEC)

    def new(self):
        return Journal(self.store, JOB, self.opts, self.pool)

    def takeover(self):
        j = self.new()
        j.take()
        return j

    def commit(self, j, start):
        j.reserve(batch(start))
        ack = replies(j)
        j.checkpoint(ack)
        return ack

    def test_fresh_replay_is_frozen_before_first_next(self):
        fresh = self.j.replay()
        self.commit(self.j, 1)
        self.assertEqual(list(fresh), [])

    def test_replay_uses_its_original_tip(self):
        first = self.commit(self.j, 1)
        second = self.commit(self.j, 3)
        j = self.takeover()
        it = j.replay()
        self.assertEqual(next(it), first)
        self.assertEqual(next(it), second)
        self.commit(j, 5)
        self.assertIsNone(next(it, None))
        j.finish(proof(6))

    def test_stale_cannot_commit_or_publish(self):
        self.j.reserve(batch(1))
        after = self.takeover()
        with self.assertRaises(Conflict):
            self.j.checkpoint(replies(self.j))
        self.assertEqual(after.reserve(batch(1)), [2, 2])
        after.checkpoint(replies(after))
        newer = self.takeover()
        with self.assertRaises(Conflict):
            after.finish(proof(2))
        newer.finish(proof(2))

    def test_late_reply_after_retry(self):
        self.j.reserve(batch(1))
        old = replies(self.j)
        self.assertEqual(self.j.reserve(batch(1), retry={1}), [2, 1])
        with self.assertRaises(ValueError):
            self.j.checkpoint(old)
        with self.assertRaises(ValueError):
            self.j.checkpoint(replies(self.j)[::-1])
        with self.assertRaises(ValueError):
            self.j.checkpoint(replies(self.j)[:1])
        self.j.checkpoint(replies(self.j))
        self.assertEqual(self.j.head["reads"], 6)

    def test_active_must_match_and_seal_must_cover_every_task(self):
        self.j.reserve(batch(1))
        j = self.takeover()
        with self.assertRaises(ValueError):
            j.reserve(batch(1, 1))
        with self.assertRaises(ValueError):
            j.reserve(batch(2))
        with self.assertRaises(ValueError):
            j.finish(proof(0))
        self.commit(j, 1)
        with self.assertRaises(ValueError):
            j.finish(proof(1))

    def test_recovery_cannot_reset_read_limit(self):
        self.opts = Options(reads=7)
        self.j.reserve(batch(1))
        j = self.takeover()
        with self.assertRaises(ValueError):
            j.reserve(batch(1))
        self.assertEqual(j.head["reads"], 4)

    def test_no_attempts_left_after_crash(self):
        self.j.reserve(batch(1))
        self.j.reserve(batch(1), retry={2})
        self.takeover().reserve(batch(1))
        j = self.takeover()
        with self.assertRaises(ValueError):
            j.reserve(batch(1))
        self.assertEqual(j.head["active"][1][1], 3)

    def test_closed_replay_read_only(self):
        self.commit(self.j, 1)
        self.j.finish(proof(2))
        count = self.store.puts
        j = self.takeover()
        j.finish(proof(2))
        self.assertEqual(self.store.puts, count)
        with self.assertRaises(ValueError):
            j.finish(dict(proof(2), answer=digest(b"wrong")))
        with self.assertRaises(ValueError):
            j.reserve(batch(3))

    def test_empty_has_durable_close(self):
        self.j.finish(proof(0))
        j = self.takeover()
        self.assertEqual(list(j.replay()), [])
        j.finish(proof(0))
        self.assertEqual(j.head["epoch"], 1)

    def test_damaged_and_missing_pages(self):
        self.commit(self.j, 1)
        key = (JOB, "page", self.j.head["tip"])
        tag, raw = self.store.objects[key]
        self.store.objects[key] = (tag, raw[:-1])
        with self.assertRaisesRegex(ValueError, "checkpoint digest"):
            list(self.takeover().replay())
        del self.store.objects[key]
        with self.assertRaises(KeyError):
            list(self.takeover().replay())

    def test_cross_job_or_oversized_head(self):
        rec = self.j.head
        for k, v in [
            ("job", digest(b"foreign")),
            ("active", [[JOB, 1]] * 3),
            ("epoch", False),
            ("parts", 1 << 40),
            ("log", 1 << 45),
            ("reads", -1),
            ("tip", JOB),
        ]:
            with self.subTest(field=k), self.assertRaises(ValueError):
                self.j.validate(dict(rec, **{k: v}))

    def test_head_charges_survive_handover(self):
        self.j.reserve(batch(1))
        self.j.reserve(batch(1), retry={1})
        h = self.j.head
        for update in (
            {"descriptors": 1},
            {"reads": 2},
            {"retries": 0},
            {"active": [h["active"][0]] * 2},
            {"parts": 1},
            {"log": 100},
        ):
            with self.subTest(update=update), self.assertRaises(ValueError):
                self.j.validate(dict(h, **update))

    def test_same_count_wrong_checkpoint_sequence(self):
        self.commit(self.j, 1)
        self.commit(self.j, 3)
        h = self.j.head
        raw = self.store.get(JOB, "page", h["tip"])[1]
        for change in ({"prev": None}, {"start": 1}, {"job": digest(b"elsewhere")}):
            damaged = encode(dict(document(raw), **change))
            self.store.put(JOB, "page", damaged)
            modified = dict(h, tip=digest(damaged), log=h["log"] + len(damaged) - len(raw))
            with self.subTest(change=change), self.assertRaises((KeyError, ValueError)):
                list(self.j._walk(modified))

    def test_random_crashes_including_partial_final_waves(self):
        for seed in range(100):
            rng = random.Random(seed)
            self.store = Memory()
            self.pool = Pool(readers=rng.choice([1, 2, 3, 4]), attempts=4)
            n = rng.randrange(1, 42)
            j = self.new()
            j.start(SPEC)
            accepted = []
            for start in range(1, n + 1, j.width):
                tasks = batch(start, min(j.width, n - start + 1))
                j.reserve(tasks)
                if rng.random() < 0.6:
                    j.reserve(tasks, retry={rng.choice(tasks).number})
                if rng.random() < 0.5:
                    stale = j
                    j = self.takeover()
                    self.assertEqual(list(j.replay()), accepted)
                    j.reserve(tasks)
                    with self.assertRaises(Conflict):
                        stale.checkpoint(replies(stale))
                accepted.append(replies(j))
                j.checkpoint(accepted[-1])
                if rng.random() < 0.5:
                    j = self.takeover()
                    self.assertEqual(list(j.replay()), accepted)
            j.finish(proof(n))
            got = [r["number"] for wave in self.takeover().replay() for r in wave]
            self.assertEqual(got, list(range(1, n + 1)))


class Envelope(unittest.TestCase):
    def record(self, raw):
        return {"key": JOB, "attempt": 2, "size": len(raw), "sha": digest(raw)}

    def test_random_round_trips(self):
        rng = random.Random(5911)
        for n in [0, 1, 8, 32, 37, 1024, 65536, 8 * MIB]:
            for raw in [rng.randbytes(n), bytes(n)]:
                r = self.record(raw)
                for mode in ("raw", "zlib1"):
                    body = pack(raw, r, mode)
                    self.assertLessEqual(len(body), len(raw) + 37)
                    self.assertEqual(unpack(body, r, mode), raw)

    def test_wrong_key_attempt_or_encoding(self):
        raw = b"x" * 8192
        r = self.record(raw)
        body = pack(raw, r, "zlib1")
        for change in [{"key": digest(b"z")}, {"attempt": 1}, {"sha": JOB}, {"size": 8191}]:
            with self.assertRaises(ValueError):
                unpack(body, dict(r, **change), "zlib1")
        with self.assertRaises(ValueError):
            unpack(body, r, "raw")

    def test_overlong_truncated_trailing_payload(self):
        raw = bytes(2048)
        r = self.record(raw)
        body = pack(raw, r, "zlib1")
        for broken in (
            body[:-1],
            body + b"!",
            body[:37] + zlib.compress(bytes(100000)),
            b"ZDD1" + body[4:],
            body[:37] + zlib.compress(bytes(2000)),
        ):
            with self.assertRaises(ValueError):
                unpack(broken, r, "zlib1")

    def test_silent_transport(self):
        import time

        left, right = socket.socketpair()
        with left, right:
            pipe = Link(left.fileno(), left.fileno())
            with self.assertRaises(TimeoutError):
                pipe.receive(time.monotonic() + 0.02)
            right.sendall(bytes([255]) * 8)
            with self.assertRaises(ValueError):
                pipe.receive(time.monotonic() + 0.02)


class LocalCheckpoints(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "job"

    def create(self, disk):
        j = Journal(disk, JOB, Options(), Pool(readers=1, attempts=3))
        j.start(SPEC)
        return j

    def reopen(self, disk):
        j = Journal(disk, JOB, Options(), Pool(readers=1, attempts=3))
        j.take()
        return j

    def test_missing_busy_and_insecure_directory(self):
        with self.assertRaises(FileNotFoundError), Attached(self.path, resume=True):
            pass
        with Attached(self.path) as d:
            self.create(d)
            with self.assertRaises(BlockingIOError), Attached(self.path, resume=True):
                pass
            with self.assertRaises(FileExistsError), Attached(self.path):
                pass
        with self.assertRaises(ValueError):
            d.get(JOB, "head")
        alias = self.path.parent / "alias"
        alias.symlink_to(self.path)
        with self.assertRaises(ValueError), Attached(alias, resume=True):
            pass
        self.path.chmod(0o755)
        with self.assertRaises(ValueError), Attached(self.path, resume=True):
            pass

    def test_abandoned_head_does_not_commit_a_page(self):
        with Attached(self.path) as d:
            j = self.create(d)
            j.reserve(batch(1))
            original = os.replace

            def interrupt(a, b):
                if b.name == "head":
                    raise OSError("power interrupted before rename")
                original(a, b)

            with patch("attached.os.replace", side_effect=interrupt), self.assertRaises(OSError):
                j.checkpoint(replies(j))
        self.assertTrue(any(self.path.glob(".pending-*")))
        with Attached(self.path, resume=True) as d:
            self.assertEqual(d.used, sum(i.stat().st_size for i in self.path.iterdir()))
            second = self.reopen(d)
            self.assertEqual(list(second.replay()), [])
            self.assertEqual(second.reserve(batch(1)), [2, 2])
            ack = replies(second)
            second.checkpoint(ack)
            second.finish(proof(2))
        with Attached(self.path, resume=True) as d:
            last = self.reopen(d)
            self.assertEqual(last.head["epoch"], 2)
            self.assertEqual(list(last.replay()), [ack])
            last.finish(proof(2))
            self.assertFalse(any(v.get("puts") for v in d.stats().values()))

    def test_renamed_head_survives_lost_acknowledgement(self):
        with Attached(self.path) as d:
            j = self.create(d)
            j.reserve(batch(1))
            ack = replies(j)
            original = os.replace

            def interrupt(a, b):
                original(a, b)
                if b.name == "head":
                    raise OSError("acknowledgement lost after rename")

            with patch("attached.os.replace", side_effect=interrupt), self.assertRaises(OSError):
                j.checkpoint(ack)
        with Attached(self.path, resume=True) as d:
            j = self.reopen(d)
            self.assertEqual(list(j.replay()), [ack])
            self.assertEqual(j.head["accepted"], 2)
            self.assertEqual(j.head["active"], [])

    def test_content_bound_job_immutable_parts_and_stale_head(self):
        with Attached(self.path) as d:
            j = self.create(d)
            tag = d.put(JOB, "part", b"hello")
            self.assertEqual(d.put(JOB, "part", b"hello"), tag)
            self.assertEqual(d.stats()["part"]["puts"], 1)
            self.assertEqual(d.get(JOB, "part", tag), (tag, b"hello"))
            for kind, key in [("task", tag), ("page", ".."), ("head", tag)]:
                with self.assertRaises(ValueError):
                    d.get(JOB, kind, key)
            with self.assertRaises(ValueError):
                d.get(digest(b"other"), "head")
            with self.assertRaises(Conflict):
                d.put(JOB, "head", b"new", match=tag)
            self.assertEqual(d.get(JOB, "head")[0], j.tag)
        p = self.path / "job"
        p.write_bytes(p.read_bytes()[:-1])
        with self.assertRaisesRegex(ValueError, "corrupt"), Attached(self.path, resume=True):
            pass

    def test_disk_limits_and_low_space_do_not_advance(self):
        with Attached(self.path) as d:
            j = self.create(d)
            tag = j.tag
            with (
                patch("attached.shutil.disk_usage", return_value=SimpleNamespace(free=RESERVE)),
                self.assertRaisesRegex(ValueError, "low on space"),
            ):
                j.reserve(batch(1))
            self.assertEqual(d.get(JOB, "head")[0], tag)
            d.limit = d.used + 1
            with self.assertRaisesRegex(ValueError, "quota"):
                j.reserve(batch(1))
            self.assertEqual(d.get(JOB, "head")[0], tag)
        with self.assertRaisesRegex(ValueError, "quota"), Attached(self.path, resume=True, limit=1):
            pass

    def test_direct_default_cannot_touch_a_job_or_write(self):
        store = Store(SimpleNamespace(mode="R2", headers={}, port=1), "a" * 16)
        with patch("objects.HTTPConnection") as conn:
            for operation in [
                lambda: store.put(JOB, "head", b"a"),
                lambda: store.get(JOB, "part", JOB),
                lambda: store.get(JOB, "job"),
                lambda: store.put(JOB, "task", b"b"),
            ]:
                with self.assertRaisesRegex(ValueError, "read-only"):
                    operation()
            conn.assert_not_called()
            self.assertEqual(store.stats(), {})
        base = ["--pin", "pin", "--sql", "SELECT count(*) FROM t"]
        with patch("command.read_ticket", return_value={"format": "ZDR1", "mode": "R2", "run": "a" * 16}):
            args = parser().parse_args(base + ["--direct"])
            self.assertFalse(args.r2_checkpoints)
            self.assertIsNone(parameters(args)[1])
            for extra in (
                ["--job", "job"],
                ["--direct", "--r2-checkpoints"],
                ["--checkpoint-dir", "x", "--r2-checkpoints"],
            ):
                with self.assertRaises(ValueError):
                    parameters(parser().parse_args(base + extra))
        with self.assertRaises(ValueError):
            parameters(parser().parse_args(["--resume", "job"]))


class Controls(unittest.TestCase):
    def test_lazy_pool_starts_only_on_assignment_and_reuses(self):
        with tempfile.TemporaryDirectory() as tmp, patch("fleet.Guest") as guest:
            with Fleet(Path(tmp), 4, lazy=True) as f:
                guest.assert_not_called()
                for _ in range(6):
                    f.call()
                self.assertEqual(guest.call_count, 1)
            guest.return_value.close.assert_called_once()
            guest.reset_mock()
            with Fleet(Path(tmp), 4, lazy=True):
                pass
            guest.assert_not_called()

    def test_relay_never_fetches_a_different_range_or_uploads_early(self):
        guest = Guest.__new__(Guest)
        task = batch(1, 1)[0]
        obj = Blob(JOB, 12, '"' + ("a" * 32) + '"')
        spec = {"scratch": 1, "partial_limit": MIB}
        wanted = [(obj, None, None, None, [(1, 4, None)])]
        fetched = ({"op": "fetch", "key": task.key}, b"")
        for msg in (
            {"op": "read", "obj": obj.ref(), "lo": 1, "hi": 5},
            {"op": "result"},
            {"op": "fetch", "key": task.key},
        ):
            store = Mock()
            store.get.return_value = ("tag", task.payload)
            guest.link = Mock()
            guest.link.receive.side_effect = [fetched, (msg, b"")]
            with patch("fleet.decode", return_value=(spec, wanted, None)), self.assertRaises(ValueError):
                guest.serve(store, JOB, task, 1, None, None, None, "raw")
            store.span.assert_not_called()
            store.put.assert_not_called()

    def test_pinned_range_transport(self):
        obj = Blob(digest(b"0123456789"), 10, '"' + ("b" * 32) + '"')
        base = {
            "X-Source": obj.sha,
            "X-Size": "10",
            "ETag": obj.tag,
            "X-Storage": "R2",
            "Content-Range": "bytes 3-5/10",
            "Content-Length": "3",
        }
        for change, payload in (
            ({}, b"345"),
            ({"X-Storage": "local"}, b"345"),
            ({"ETag": '"' + ("c" * 32) + '"'}, b"345"),
            ({"Content-Range": "bytes 4-6/10"}, b"456"),
            ({"Content-Length": "99"}, b"345"),
            ({}, b"34"),
            ({}, b"3456"),
        ):
            store = Store(SimpleNamespace(mode="R2", port=1, headers={}), "a" * 16, max_calls=1)
            with patch("objects.HTTPConnection") as client:
                conn = client.return_value
                r = conn.getresponse.return_value
                r.status = 206
                r.getheader.side_effect = {**base, **change}.get
                r.isclosed.return_value = False
                r.will_close = False
                r.read1.side_effect = [payload, b""]
                if not change and payload == b"345":
                    self.assertEqual(store.span(obj, 3, 6, "data"), payload)
                    headers = conn.request.call_args.kwargs["headers"]
                    self.assertEqual((headers["If-Match"], headers["Range"]), (obj.tag, "bytes=3-5"))
                    self.assertEqual(store.stats()["data"]["rx"], 3)
                    with self.assertRaises(ValueError):
                        store.span(obj, 3, 6, "data")
                else:
                    with self.assertRaises(ValueError):
                        store.span(obj, 3, 6, "data")
                    self.assertEqual(store.stats()["data"]["failed"], 1)
                conn.close.assert_called_once()

    def test_deadline_even_if_last_chunk_eventually_arrives(self):
        store = Store(SimpleNamespace(mode="R2", port=1, headers={}), "a" * 16)
        now = [0]

        def late(n):
            now[0] = 100
            return b"abc"

        obj = Blob(digest(b"abc"), 3, '"' + ("c" * 32) + '"')
        with (
            patch("objects.HTTPConnection") as client,
            patch("objects.time.monotonic", side_effect=lambda: now[0]),
        ):
            r = client.return_value.getresponse.return_value
            r.getheader.side_effect = {
                "X-Source": obj.sha,
                "X-Size": "3",
                "ETag": obj.tag,
                "X-Storage": "R2",
                "Content-Range": "bytes 0-2/3",
                "Content-Length": "3",
            }.get
            r.status = 206
            r.isclosed.side_effect = [False, True]
            r.read1.side_effect = late
            with deadline_at(5), self.assertRaises(TimeoutError):
                store.span(obj, 0, 3, "data")
            self.assertEqual(store.stats()["data"]["rx"], 3)
            self.assertEqual(store.stats()["data"]["failed"], 1)

    def test_deadline_before_attempt_and_during_backoff(self):
        store = Store(SimpleNamespace(mode="R2", port=1, headers={}), "a" * 16, ranges_only=False)
        with deadline_at(1), self.assertRaises(TimeoutError):
            store.get(JOB, "head")
        self.assertFalse(store.stats())
        self.assertEqual(time_left(18), 18)
        with patch("objects.time.monotonic", return_value=17), deadline_at(17.05):
            self.assertAlmostEqual(time_left(0.25), 0.05)

    def test_replayed_put_needs_identical_bytes(self):
        store = Store(SimpleNamespace(mode="R2"), "a" * 16, ranges_only=False)
        with patch.object(store, "_call", side_effect=[Conflict(), ("etag", b"same")]):
            self.assertEqual(store.put(JOB, "head", b"same", match="old"), "etag")
        for reply, failure in ((("etag", b"different"), Conflict), (FileNotFoundError(), FileNotFoundError)):
            with patch.object(store, "_call", side_effect=[Conflict(), reply]), self.assertRaises(failure):
                store.put(JOB, "head", b"same", match="old")

    def test_request_limits_and_immutable_paths(self):
        store = Store(SimpleNamespace(mode="R2", headers={}), "a" * 16, max_mib=1)
        obj = Blob(JOB, 2 * MIB, '"' + ("a" * 32) + '"')
        with self.assertRaises(ValueError):
            store.span(obj, 0, obj.size, "data")
        with self.assertRaises(ValueError):
            store.path(JOB, "task", "..")
        with self.assertRaises(ValueError):
            store.put(JOB, "page", b"test", match="old")
        with self.assertRaises(ValueError):
            document(b'{"key":1,"key":2}')

    def test_command_refuses_changed_job(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "job"
            f.write_bytes(encode({"id": JOB, "run": "a" * 16, "format": "ZDE1"}))
            base = ["--resume", str(f), "--r2-checkpoints"]
            self.assertEqual(parameters(parser().parse_args(base))[1], JOB)
            for extra in [
                ["--scan"],
                ["--readers", "1"],
                ["--scratch-mib", "2"],
                ["--compress-partials"],
                ["--index-window", "2"],
                ["--sql", "other"],
            ]:
                with self.assertRaises(ValueError):
                    parameters(parser().parse_args(base + extra))


if __name__ == "__main__":
    unittest.main()
