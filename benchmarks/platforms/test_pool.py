"""Offline negative controls for the signed-range and concurrency boundaries."""

import base64
import io
import json
import os
import sys
import tempfile
import time
import unittest
from copy import deepcopy
from itertools import product
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("elastic", "scatter", "remote_stream", "movielens")]
from endpoints import INVOKE, Endpoint, Indexed, PoolClient, backoff, request, verify
from envelope import pack
from lambda_api import Invoke
from lambda_api import body as invoke_body
from native import LostWorker, Partial
from pool_cli import parser, prepare
from r2_pages import MIB, Blob, digest, encode
from ranged import Origin, TaskRanges, grant
from remote_worker import MAX_RESPONSE, RPC, Direct, handler, unpack_request
from scatter_limits import VERSION
from sizing import Profile, Sizer, choose, offers
from worker import Task, task

HASH = "7" * 64
IMAGE = Partial.binary_sha
TAG = '"' + "c" * 32 + '"'
OBJ = Blob(HASH, 32, TAG)
STUB = (
    "X-Amz-SignedHeaders=host%3Bif-match%3Brange&X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Signature=0"
)
ENDPOINT = {"url": "http://127.0.0.1:9911" + INVOKE}
CFG = {"origin": {"mode": "emulator"}, "workers": [ENDPOINT, ENDPOINT]}


def assignment():
    descriptor = {
        "snapshot": HASH,
        "query": HASH,
        "image": IMAGE,
        "sql": "select count(*) from t where feature_id=7",
        "groups": 100,
        "scratch": 48,
        "partial_limit": 8 * MIB,
        "stage_limit": 256 * MIB,
    }
    spans = [(4, 9, 1, bytes.fromhex(digest(b"range")))]
    return task(descriptor, 1, [(0, OBJ, b"a\1\0\0\0PAR1", spans, [0], [(4, 9)])])


def fake():
    return SimpleNamespace(run=HASH[:16], sign=Mock(return_value=STUB), account=Mock())


def event(t):
    return json.loads(request(fake(), t, 1, None, "raw", 1000)[0])


def response(t, data=b"body"):
    r = {
        "key": t.key,
        "attempt": 1,
        "number": t.number,
        "version": VERSION,
        "sha": digest(data),
        "size": len(data),
        "stats": {},
        "usage": {},
        "stage": 32,
    }
    return {
        "rpc": RPC,
        "receipt": r,
        "body": base64.b64encode(pack(data, r, "raw")).decode(),
        "image": IMAGE,
        "instance": "f" * 16,
        "gets": t.gets,
        "rx": t.size,
        "read_ns": 5,
        "worker_ns": 8,
    }


class Boundary(unittest.TestCase):
    def test_direct_r2_configuration_is_read_as_private_data(self):
        import direct_lab as lab

        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(lab, "SOURCE", Path(tmp)),
            patch.dict(os.environ, {}, clear=True),
            patch("direct_lab.subprocess.run") as external,
        ):
            settings = Path(tmp) / "direct.env"
            names = [*lab.KEYS, "ZERODUCK_R2_ACCOUNT_ID"]
            contents = "".join(f"{k}={'c' * 32}\n" for k in names)
            settings.write_text(contents)
            settings.chmod(0o600)
            bucket = Path(tmp) / "bucket"
            bucket.write_text("zeroduck-fixture")
            cfg = lab.r2_config()
            self.assertEqual(
                cfg["origin"],
                dict(
                    mode="R2",
                    authority="c" * 32 + ".r2.cloudflarestorage.com",
                    bucket="zeroduck-fixture",
                ),
            )
            bucket.write_text("some-other-bucket")
            with self.assertRaises(ValueError):
                lab.r2_config()
            external.assert_not_called()
            for extra in ("SHELL=anything", "export A=foo", names[0] + "=again", "x" * 4100):
                settings.write_text(contents + extra)
                with self.assertRaises(ValueError):
                    lab.read_config(settings)
            settings.write_text(contents)
            settings.chmod(0o644)
            with self.assertRaises(ValueError):
                lab.read_config(settings)
            settings.chmod(0o600)
            alias = Path(tmp) / "alias"
            alias.symlink_to(settings)
            with self.assertRaises(OSError):
                lab.read_config(alias)

    def test_r2_range_grant_binds_the_selected_object_and_headers(self):
        origin = Origin(
            dict(mode="R2", authority="a" * 32 + ".r2.cloudflarestorage.com", bucket="bucket")
        )
        client = Mock()
        for kind in ("index", "data"):
            target = origin.target(HASH[:16], kind, OBJ)
            expected = f"https://{origin.authority}{target}?{STUB}"
            client.generate_presigned_url.return_value = expected
            self.assertEqual(origin.sign(client, HASH[:16], kind, OBJ, 4, 9, 240), STUB)
            client.generate_presigned_url.assert_called_with(
                "get_object",
                Params=dict(
                    Bucket="bucket", Key=target.split("/", 2)[2], IfMatch=OBJ.tag, Range="bytes=4-8"
                ),
                ExpiresIn=240,
            )
            for wrong in (
                expected.replace("https:", "http:"),
                expected.replace(target, "/other"),
                expected.replace(origin.authority, "unknown.invalid"),
            ):
                client.generate_presigned_url.return_value = wrong
                with self.assertRaises(ValueError):
                    origin.sign(client, HASH[:16], kind, OBJ, 4, 9, 240)

    def test_sdk_origin_and_version(self):
        published = {"function_arn": "arn:aws:lambda:us-east-1:123456789012:function:reader:37"}
        self.assertEqual(Invoke(published, emulator=False).version, "37")
        for kind in ["$LATEST", "other", "0", ""]:
            with self.assertRaises(ValueError):
                Invoke({"function_arn": published["function_arn"][:-2] + kind}, emulator=False)
        local = dict(ENDPOINT, lambda_sdk=True)
        self.assertIsNone(Invoke(local, emulator=True).version)
        for spec, emulator in [
            (local, False),
            (published, True),
            (dict(published, **local), False),
            (dict(local, route=["10.0.0.1", 8080]), True),
            (dict(local, url="https://example.invalid" + INVOKE), True),
        ]:
            with self.assertRaises(ValueError):
                Invoke(spec, emulator=emulator)

    def test_invoke_success_status_can_hide_failure(self):
        sample = {"StatusCode": 200, "ExecutedVersion": "3"}
        for patch_, data in [
            ({"FunctionError": "handled"}, b"other"),
            ({"ExecutedVersion": "2"}, b"other"),
            ({"StatusCode": 202}, b"other"),
            ({}, b""),
            ({}, b"a" * (MAX_RESPONSE + 1)),
        ]:
            stream = io.BytesIO(data)
            with self.assertRaises(ValueError):
                invoke_body({**sample, **patch_, "Payload": stream}, "3")
            self.assertTrue(stream.closed)
        self.assertEqual(invoke_body(dict(sample, Payload=io.BytesIO(b"ok")), "3"), b"ok")

    def test_exact_range_and_order(self):
        t = assignment()
        dest = Mock()
        dest.fetch.return_value = b"range"
        channel = Direct(event(t), dest, 30, IMAGE)
        self.assertEqual(channel.fetch(t.key), t.payload)
        with self.assertRaises(ValueError):
            channel.span(OBJ, 3, 9, "data")
        self.assertEqual(channel.span(OBJ, 4, 9, "data"), b"range")
        with self.assertRaises(ValueError):
            channel.span(OBJ, 4, 9, "data")
        dest.fetch.assert_called_once_with(OBJ, 4, 9, HASH[:16], "data", STUB, 30)

    def test_range_reuse_stays_inside_one_task(self):
        origin = Origin.__new__(Origin)
        origin.bucket = "bucket"
        end = time.monotonic() + 30

        def read(session, n):
            return session.fetch(OBJ, n, n + 5, HASH[:16], "data", STUB, end)

        def response(n, closing=False):
            res = Mock(status=206, chunked=False, will_close=closing)
            res.getheader.side_effect = {
                "Content-Range": f"bytes {n}-{n + 4}/32",
                "Content-Length": "5",
                "ETag": TAG,
            }.get
            res.read.return_value = b"range"
            res.isclosed.return_value = True
            return res

        first, second = Mock(), Mock()
        first.getresponse.side_effect = [response(4), response(9, True)]
        second.getresponse.return_value = response(14)
        origin.connect = Mock(side_effect=[first, second])
        with TaskRanges(origin, True) as ctx:
            for n in (4, 9, 14):
                self.assertEqual(read(ctx, n), b"range")
            self.assertEqual(ctx.opens, 2)
            self.assertEqual(first.request.call_count, 2)
            for i, c in enumerate(first.request.call_args_list):
                self.assertEqual(
                    c.kwargs["headers"]["Range"], f"bytes={4 + 5 * i}-{8 + 5 * i}"
                )
                self.assertEqual(c.kwargs["headers"]["If-Match"], TAG)
            first.close.assert_called_once()
            second.close.assert_not_called()
        second.close.assert_called_once()
        with self.assertRaises(ValueError):
            read(ctx, 14)
        self.assertEqual(origin.connect.call_count, 2)
        for failure in ("old", "truncated", "lost"):
            conn = Mock()
            res = response(9)
            if failure == "old":
                res = response(4)
            elif failure == "truncated":
                res.read.return_value = b"bad"
            else:
                res = ConnectionResetError()
            conn.getresponse.side_effect = [response(4), res]
            origin.connect = Mock(return_value=conn)
            with TaskRanges(origin, True) as ctx:
                read(ctx, 4)
                with self.assertRaises((ValueError, ConnectionError)):
                    read(ctx, 9)
                self.assertIsNone(ctx.idle)
                self.assertEqual(conn.request.call_count, 2)
                self.assertEqual(ctx.opens, 1)
            conn.close.assert_called_once()

    def test_binding_and_budget(self):
        item = event(assignment())
        for key, val in [
            ("rpc", "other"),
            ("key", HASH),
            ("timeout_ms", 0),
            ("attempt", False),
            ("grants", []),
            ("grants", [STUB, STUB]),
            ("codec", "other"),
            ("run", "no"),
            ("bucket", "extra"),
        ]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                unpack_request(dict(item, **{key: val}), IMAGE)
        with (
            self.assertRaisesRegex(ValueError, "scratch budget"),
            patch("remote_worker.SCRATCH", 64 * MIB),
        ):
            unpack_request(item, IMAGE)
        with self.assertRaises(ValueError):
            unpack_request(item, HASH)
        with self.assertRaises(ValueError):
            request(fake(), assignment(), 1, [7, False, 0], "raw", 50)

    def test_properly_scoped_request_only(self):
        self.assertEqual(grant(STUB), STUB)
        for body in [
            STUB + "&" + STUB,
            STUB.replace("range", "other"),
            "a",
            "",
            STUB + "#",
            "a" * 2049,
        ]:
            with self.assertRaises(ValueError):
                grant(body)

    def test_private_transport(self):
        for cfg in [
            {"url": "http://worker.invalid/task"},
            {"url": "https://worker.invalid/else"},
            dict(ENDPOINT, route=["8.8.8.8", 8080]),
        ]:
            with self.assertRaises(ValueError):
                Endpoint(cfg, emulator=True)
        with self.assertRaises(ValueError):
            Endpoint(ENDPOINT, emulator=False)
        with self.assertRaises(ValueError):
            Origin({"mode": "R2", "authority": "any.invalid", "bucket": "bucket"})
        origin = Origin(
            {"mode": "R2", "authority": "b" * 32 + ".r2.cloudflarestorage.com", "bucket": "bucket"}
        )
        self.assertEqual(
            origin.target(HASH[:16], "index", OBJ),
            "/bucket/iceberg-a1/" + HASH[:16] + "/index/" + HASH + ".idx",
        )
        self.assertFalse(hasattr(Indexed, "put"))
        with self.assertRaises(ValueError):
            Indexed.span(None, OBJ, 4, 9, "data")

    def test_no_body_on_error(self):
        bad = dict(event(assignment()), anything="bad-body")
        context = Mock()
        context.get_remaining_time_in_millis.return_value = 3000
        with patch("remote_worker.origin", return_value=Mock()):
            self.assertEqual(handler(bad, context), {"rpc": RPC, "error": "refused"})
        context.get_remaining_time_in_millis.return_value = 200
        self.assertEqual(handler(bad, context), {"rpc": RPC, "error": "retry"})

    def test_reply_too_large(self):
        channel = Direct(event(assignment()), Mock(fetch=Mock(return_value=b"range")), 30, IMAGE)
        channel.span(OBJ, 4, 9, "data")
        payload = b"*" * (MAX_RESPONSE * 3 // 4)
        rec = {"key": assignment().key, "attempt": 1, "size": len(payload), "sha": digest(payload)}
        with self.assertRaisesRegex(ValueError, "reply will not fit"):
            channel.put(Mock(read_bytes=Mock(return_value=payload)), rec, lambda: None)
        self.assertIsNone(channel.result)

    def test_body_coverage_and_attempt(self):
        t = assignment()
        good = response(t)
        self.assertEqual(verify(encode(good), t, 1, IMAGE, 100, "raw")[2], b"body")
        for field, val in [
            ("attempt", 2),
            ("number", 2),
            ("key", HASH),
            ("size", 101),
            ("sha", HASH),
            ("state", HASH),
        ]:
            damaged = deepcopy(good)
            damaged["receipt"][field] = val
            with self.assertRaises(ValueError):
                verify(encode(damaged), t, 1, IMAGE, 100, "raw")
        for key, val in [("body", ""), ("rx", 1), ("gets", 2), ("read_ns", 9), ("image", HASH)]:
            with self.assertRaises(ValueError):
                verify(encode(dict(good, **{key: val})), t, 1, IMAGE, 100, "raw")

    def test_failed_endpoint_rotates_and_address_binds_envelope(self):
        t = assignment()
        client = PoolClient(CFG)
        client.limit(1)
        client.channels[0].send = Mock(side_effect=LostWorker())
        client.channels[1].send = Mock(return_value=encode(response(t)))
        sink = Mock()

        def deliver():
            return client.call(
                fake(), None, t, 1, None, timeout=6, fault=None, codec="raw", reply=sink
            )

        with self.assertRaises(LostWorker):
            deliver()
        client.limit(1)
        r = deliver()
        self.assertEqual(r["state"], digest(sink.call_args.args[0]))
        self.assertEqual(client.summary()["lost"], 1)
        self.assertEqual(client.summary()["peak_calls"], 1)
        self.assertEqual(client.busy, 0)
        self.assertTrue(
            0 == backoff(1, HASH) < backoff(2, HASH) < backoff(3, HASH) < backoff(4, HASH) < 2
        )

    def test_local_emulator_has_one_slot(self):
        with tempfile.NamedTemporaryFile() as lease:
            e = Endpoint(dict(ENDPOINT, lease_file=lease.name), emulator=True)
            with (
                e.exclusive(time.monotonic() + 1),
                self.assertRaises(TimeoutError),
                e.exclusive(time.monotonic() + 0.002),
            ):
                pass
            with e.exclusive(time.monotonic() + 1):
                pass


def batch(sizes):
    return [Task(i, HASH, b"payload", 1, 1, size) for i, size in enumerate(sizes, 1)]


class Scheduling(unittest.TestCase):
    def test_pressure_estimate_only_changes_auto(self):
        profile = Profile(
            warm=4,
            cold_ms=0,
            reader_mib_s=100,
            shared_mib_s=1000,
            task_us=5000,
            range_us=0,
            finish_us=0,
            reply_pct=0,
        )
        tasks = batch([MIB] * 8)

        def decide(share, work):
            s = Sizer(profile, deadline_ms=10000, share=share)
            s.begin(time.monotonic_ns(), 4)
            return s.reserve(work, 5)[0]

        self.assertEqual(decide(None, tasks), 1)
        self.assertEqual(decide(lambda: (4, 1), tasks), 4)
        self.assertEqual(decide(lambda: (4, 2), tasks), 2)
        self.assertEqual(decide(lambda: (2, 3), tasks), 1)
        self.assertEqual(decide(lambda: (4, 1), tasks[:2]), 1)
        with self.assertRaises(ValueError):
            Sizer(profile, fixed=1, share=lambda: (4, 2))
        with self.assertRaises(ValueError):
            decide(lambda: (1, 0), tasks)

    def test_decisions_exhaustive_small_domain(self):
        for sizes in product((1000, 500000, 2 * MIB), repeat=4):
            for warm, limit in product((0, 1, 4), (1, 2, 4)):
                p = Profile(warm=warm)
                rows = list(offers(batch(sizes), limit, p, 3 * MIB))
                self.assertTrue(rows)
                for row in rows:
                    self.assertLessEqual(row.lanes, limit)
                    self.assertEqual(row.live_bytes, sum(sorted(sizes, reverse=True)[: row.lanes]))
                    self.assertLessEqual(row.live_bytes, 3 * MIB)
                for goal in (-1, 65000, 250000, 1000000):
                    best, unreachable = choose(rows, goal)
                    feasible = [o for o in rows if o.duration_us <= goal]
                    self.assertEqual(unreachable, not feasible)
                    if feasible:
                        self.assertEqual(best, min(feasible, key=lambda o: (o.cost_us, o.lanes)))
                    else:
                        self.assertEqual(best.duration_us, min(r.duration_us for r in rows))

    def test_saturation_and_cold_starts(self):
        many = batch([MIB] * 8)

        def solve(**kwargs):
            return choose(list(offers(many, 8, Profile(**kwargs), 16 * MIB)), None)[0]

        self.assertEqual(solve(shared_mib_s=1, warm=8).lanes, 1)
        self.assertEqual(solve(cold_ms=5000, warm=1).lanes, 1)
        self.assertGreater(solve(shared_mib_s=1000, warm=8).lanes, 1)
        rows = list(offers(many, 8, Profile(), 2 * MIB))
        self.assertEqual(choose(rows, 1, 16)[0].lanes, 2)
        with self.assertRaises(ValueError):
            choose([], 0)

    def test_charge_loss_and_refuse_overspend(self):
        s = Sizer(max_calls=5, worker_budget_ms=150)
        s.begin(time.monotonic_ns(), 2)
        tasks = batch([100] * 2)
        self.assertEqual(s.reserve(tasks, 180)[1], 0.075)
        s.settle([4_300_001], 1, 7_000_000)
        self.assertEqual(s.report(7_100_000)["charged_worker_ms"], 80)
        with self.assertRaises(ValueError):
            s.reserve(batch([100] * 4), 180)
        s.reserve(tasks, 180)
        with self.assertRaises(ValueError):
            s.settle([40_000_000, 1], 0, 40_000_000)

    def test_refuse_before_first_launch(self):
        for args in [{"max_calls": 1}, {"worker_budget_ms": 3}, {"max_inflight_mib": 1}]:
            s = Sizer(**args)
            s.begin(time.monotonic_ns(), 4)
            with self.assertRaises(ValueError):
                s.reserve(batch([MIB * 2] * 2), 1)
            self.assertFalse(s.launches)

    def test_no_work_and_queue_age(self):
        s = Sizer(deadline_ms=25, queue_ms=30)
        s.begin(time.monotonic_ns(), 16)
        self.assertEqual(s.report(0)["peak_readers"], 0)
        self.assertFalse(s.report(0)["met"])
        self.assertEqual(s.reserve(batch([10]), 1)[0], 1)
        s.settle([1], 0, 1)
        self.assertTrue(s.report(1)["first"]["unreachable"])
        with self.assertRaises(ValueError):
            s.begin(0, 1)

    def test_invalid_inputs(self):
        for params in (
            {"task_us": -1},
            {"warm": True},
            {"shared_gets_s": 0},
            {"reader_mib_s": 1.5},
        ):
            with self.assertRaises(ValueError):
                Profile(**params)
        for params in (
            {"max_calls": 0},
            {"fixed": 17},
            {"queue_ms": False},
            {"worker_budget_ms": 0},
        ):
            with self.assertRaises(ValueError):
                Sizer(**params)

    def test_opt_in_and_resume(self):
        with tempfile.TemporaryDirectory() as d:
            pin = Path(d) / "pin"
            pin.write_bytes(encode({"mode": "emulator", "format": "ZDR1"}))

            def start(extra):
                args = parser().parse_args(
                    ["--worker-pool", "lab", "--pin", str(pin), "-q", "select 1", *extra]
                )
                return prepare(args, CFG, 16)

            self.assertEqual(start([])[1].fixed, 4)
            self.assertIsNone(start(["--readers", "auto"])[1].fixed)
            self.assertIsNone(start(["--checkpoint-dir", d])[1])
            with self.assertRaises(ValueError):
                start(["--readers", "auto", "--checkpoint-dir", d])
            with self.assertRaises(ValueError):
                start(["--resume", d])
            with self.assertRaises(ValueError):
                start(["--readers", "17"])
            with self.assertRaises(ValueError):
                start(["--restart-limit", "1"])
            with patch("pool_cli.sys.platform", "linux"):
                flags = ["--restart-limit", "1", "--native-dir", d, "--checkpoint-dir", d]
                self.assertIsNone(start(flags)[1])
                with self.assertRaises(ValueError):
                    start([*flags, "--max-calls", "5"])


if __name__ == "__main__":
    unittest.main()
