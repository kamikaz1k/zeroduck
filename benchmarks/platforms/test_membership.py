"""Offline admission, assignment and scale-down protocol tests."""

import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from email.message import Message
from io import BytesIO
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / p) for p in ("elastic", "scatter", "remote_stream", "movielens")]
from coordinator import Window
from capacity_meter import Script
from exchange_driver import Exchange
from exchange_node import (
    CLEAR,
    INSTANCE,
    JOIN,
    PROCESS,
    ExchangeNode,
    Pieces,
    StateGone,
    post,
    serve_request,
)
from membership import FileControl, Membership, snapshot
from pod import Worker
from pool_cli import parser, prepare
from query_job import pack_selected
from r2_pages import MIB, digest, encode, read_ticket
from reader_retry import DESCRIPTORS, Rescue
from scatter_limits import VERSION, Pool
from worker import Task

SCOPE = "c" * 64


def ready(rev, *slots, generation=0):
    return dict(revision=rev, workers={str(i): f"{generation * 10 + i:016x}" for i in slots})


class ProcessFence(TestCase):
    def handler(self, ids):
        h = Mock()
        node = ExchangeNode.__new__(ExchangeNode)
        node.slot = 2
        node.pieces = Pieces(2)
        h.server.exchange = node
        h.server.auth = b"Bearer local"
        h.headers = Message()
        h.headers["Authorization"] = "Bearer local"
        for instance in ids:
            h.headers[PROCESS] = instance
        h.path = JOIN
        body = encode(dict(scope=SCOPE, slot=2, round=3))
        h.headers["Content-Length"] = str(len(body))
        h.rfile = BytesIO(body)
        h.wfile = BytesIO()
        return h

    def test_boot_identity_only_on_authenticated_probe(self):
        h = self.handler([])
        h.path = "/ready"
        with patch("pod.draining", False):
            Worker.do_GET(h)
            h.answer.assert_called_with(200, dict(slot=2, instance=INSTANCE))
            del h.headers["Authorization"]
            Worker.do_GET(h)
            h.answer.assert_called_with(200)
        with patch("pod.draining", True):
            Worker.do_GET(h)
            h.answer.assert_called_with(503)

    def test_wrong_destination_cannot_acquire_generation(self):
        for ids, status in (([], 400), (["wrong"], 410), ([INSTANCE, INSTANCE], 410)):
            h = self.handler(ids)
            serve_request(h, (JOIN,))
            h.answer.assert_called_once_with(status)
            self.assertIsNone(h.server.exchange.pieces.scope)
        h = self.handler([INSTANCE])
        serve_request(h, (JOIN,))
        h.send_response.assert_called_once_with(200)
        h.send_header.assert_any_call(PROCESS, INSTANCE)
        h.server.exchange.pieces.admitted(SCOPE)
        self.assertIn(INSTANCE.encode(), h.wfile.getvalue())

    def test_stale_http_reply_rejected_before_payload(self):
        for ids in ([], ["wrong"], [INSTANCE, INSTANCE]):
            with patch("exchange_node.HTTPSConnection") as conn:
                reply = conn.return_value.getresponse.return_value
                reply.status = 200
                reply.headers.get_all.return_value = ids
                with self.assertRaisesRegex(ValueError, "wrong responder"):
                    with post("unused", None, {PROCESS: INSTANCE}, CLEAR, b"{}", 1e18, 128):
                        self.fail("parsed stale response")
                reply.read.assert_not_called()
                conn.return_value.close.assert_called_once()


class MembershipChecks(TestCase):
    def setUp(self):
        self.driver = SimpleNamespace(
            folds=0, completed=0, join=lambda i: None, release=lambda i: None
        )
        self.pool = self.enterContext(ThreadPoolExecutor(4))
        self.signals = []
        self.want = ready(1, 0, 1, 2, 3)

        def control(s):
            self.signals.append(s)
            return self.want

        self.m = Membership(control, 1, SCOPE, Counter())
        self.m.observe("opening", self.driver)
        self.m.admit(self.driver, self.pool)

    def test_reject_bad_ready_lists(self):
        for x in [
            None,
            {},
            ready(0, 1),
            ready(True, 1),
            ready(1),
            ready(2, 4),
            dict(ready(1, 2), url="elsewhere"),
            dict(revision=1, workers={"0": "0"}),
            dict(revision=1, workers={"0": "a" * 16, "1": "a" * 16}),
        ]:
            with self.subTest(x=x), self.assertRaises(ValueError):
                snapshot(x)

    def test_revision_and_process_fences(self):
        self.want = ready(2, 0, 1, 2, 3)
        self.m.observe("queued", self.driver)
        for x in [ready(1, 0, 1, 2, 3), ready(2, 0, 1), ready(3, 0, 1, 2, 3, generation=1)]:
            self.want = x
            with self.assertRaises(ValueError):
                self.m.observe("queued", self.driver)

    def test_finish_inflight_and_drain(self):
        m = self.m
        ticket = m.lease(3, 11, 1)
        self.want = ready(2, 0, 1, 2)
        m.observe("reading", self.driver)
        with self.assertRaises(ValueError):
            m.lease(3, 12, 1)
        with self.assertRaises(ValueError):
            m.release(self.driver, self.pool)
        with self.assertRaises(ValueError):
            m.finish(ticket, "f" * 16)
        m.finish(ticket, ticket[1], 18, 5)
        m.release(self.driver, self.pool)
        self.assertIn(3, m.joined)
        with self.assertRaises(ValueError):
            m.finish(ticket, ticket[1])
        m.held.clear()
        m.release(self.driver, self.pool)
        self.assertEqual(self.signals[-1]["released"], {"3": ticket[1]})
        self.assertEqual(m.data_bytes, 18)
        self.want = ready(3, 0, 1, 2, 3)
        with self.assertRaises(ValueError):
            m.observe("queued", self.driver)
        self.want["workers"]["3"] = "9" * 16
        m.observe("queued", self.driver)
        m.admit(self.driver, self.pool)
        other = m.lease(3, 11, 2)
        with self.assertRaises(ValueError):
            m.finish(ticket, ticket[1])
        m.finish(other, other[1])
        self.assertEqual(m.data_bytes, 18)

    def test_retiring_reducer_stays_until_last_pull(self):
        self.want = ready(2, 3)
        m = self.m
        m.observe("folding", self.driver)
        m.release(self.driver, self.pool)
        self.assertEqual(m.ready, [3])
        self.assertEqual(sorted(m.joined), [0, 3])
        self.assertEqual(sorted(m.released), [1, 2])
        self.assertEqual(m.source_ids(), ["0" * 16, None, None, "0" * 15 + "3"])
        m.release(self.driver, self.pool, final=True)
        self.assertFalse(m.joined)
        self.assertEqual(m.stats["drained"], 3)
        self.assertEqual(self.signals[-1]["phase"], "closed")

    def test_no_ack_after_failed_clear(self):
        self.want = ready(2, 0)
        m = self.m
        m.observe("folding", self.driver)

        def fail(i):
            if i == 2:
                raise StateGone("simulated failed release")

        self.driver.release = fail
        with self.assertRaises(StateGone):
            m.release(self.driver, self.pool)
        self.assertEqual(m.released, {})
        self.assertTrue(all(not s["released"] for s in self.signals))

    def test_join_after_trim_and_expiry(self):
        p = Pieces(2)
        with self.assertRaises(StateGone):
            p.available(SCOPE, 5)
        p.join(SCOPE, 5)
        p.join(SCOPE, 5)
        p.available(SCOPE, 5)
        p.admitted(SCOPE)
        for scope, epoch in [(SCOPE, 6), ("1" * 64, 5)]:
            with self.assertRaises(ValueError):
                p.join(scope, epoch)
        p.trim(SCOPE, 5, [])
        p.clear(SCOPE)
        with self.assertRaises(StateGone):
            p.admitted(SCOPE)
        with self.assertRaises(ValueError):
            p.join(SCOPE, 6)
        s = "e" * 64
        p.join(s, 0)
        p.clear(SCOPE)
        with self.assertRaises(ValueError):
            p.clear(SCOPE, fenced=True)
        p.admitted(s)
        p.expires = 0
        with self.assertRaises(StateGone):
            p.admitted(s)
        with self.assertRaises(ValueError):
            p.join(s, 0)

    def test_admission_starts_after_ack_and_wait_includes_startup(self):
        now = [100]

        def join(i):
            now[0] += 10

        def control(s):
            if s["phase"] == "opening":
                return ready(1, 0)
            if s["phase"] == "queued":
                now[0] += 90
            return ready(2, 0, 1)

        self.driver.join = join
        with patch("membership.clock", lambda: now[0]):
            m = Membership(control, 1, SCOPE, Counter())
            m.observe("opening", self.driver)
            m.admit(self.driver, self.pool)
            now[0] = 150
            m.observe("queued", self.driver, 2, 150)
            m.admit(self.driver, self.pool)
            m.dispatching(150)
            now[0] = 350
            m.release(self.driver, self.pool, final=True)
            self.assertEqual(m.stats["slot_ns"], (350 - 110) + (350 - 250))
            self.assertEqual(m.stats["max_wait_ns"], 100)

    def test_private_controller_keeps_offering_work_during_startup(self):
        spec = dict(workers=ready(1, 0)["workers"], initial=1, cold=True, grow=1, retire="merging")
        script = Script(None, None, spec, 64)
        calls = []

        def host(op, **data):
            calls.append((op, data.get("completed")))
            if data.get("completed") == 9:
                return {"workers": ready(2, 1, 2, 3)["workers"]}
            return {}

        script.host = host
        m = Membership(script, 1, SCOPE, Counter())
        m.observe("opening", self.driver)
        m.admit(self.driver, self.pool)
        for n in range(1, 10):
            ticket = m.lease(0, n, 1)
            m.observe("reading", self.driver)
            m.finish(ticket, ticket[1])
            self.driver.completed = n
            m.observe("queued", self.driver)
            m.admit(self.driver, self.pool)
            self.assertEqual(m.ready, [0] if n < 9 else [0, 1, 2, 3])
        self.assertEqual(calls, [("launch", None), ("admit", 1), ("admit", 5), ("admit", 9)])

    def test_no_start_without_original_owners(self):
        for fan in (1, 2, 4):
            m = Membership(lambda s: ready(1, 3), fan, SCOPE, Counter())
            with self.assertRaises(ValueError):
                m.observe("opening", self.driver)

    def test_file_control(self):
        with TemporaryDirectory() as td:
            p = Path(td) / "ready"
            out = Path(td) / "state"
            p.write_bytes(encode(ready(1, 0)))
            with self.assertRaises(ValueError):
                FileControl(p, p)
            ctl = FileControl(p, out, 128)
            m = Membership(ctl, 1, SCOPE, Counter())
            m.observe("opening", self.driver)
            m.admit(self.driver, self.pool)
            m.observe("queued", self.driver, 4, 1)
            s = read_ticket(out)
            self.assertGreater(s["oldest_ns"], 0)
            self.assertEqual(s["runnable"], 4)
            self.assertEqual(s["ready"], [0])
            self.assertEqual(out.stat().st_mode & 0o777, 0o600)
            for raw in ['{"workers": {"0": 1, "0": 2}}', " " * 4097]:
                p.write_text(raw)
                with self.assertRaises(ValueError):
                    m.observe("queued", self.driver)
            m.release(self.driver, self.pool, final=True)
            self.assertEqual(read_ticket(out)["released"], {"0": "0" * 16})

    def test_interleavings(self):
        # Every prefix of three admission masks, two possible cuts per
        # round. A worker may retire either before or after its reply.
        for masks in product(range(4), repeat=3):
            for cuts in product(range(2), repeat=3):
                have = {0: "0" * 16}
                m = Membership(lambda s: want, 1, SCOPE, Counter())
                for r, (mask, late) in enumerate(zip(masks, cuts, strict=True), 1):
                    chosen = {0} | {i for i in (1, 2) if mask & (1 << (i - 1))}
                    have = {i: have.get(i, f"{r * 10 + i:016x}") for i in chosen}
                    want = dict(revision=r, workers={str(k): v for k, v in have.items()})
                    tickets = [m.lease(i, r, 1) for i in m.ready]
                    if late:
                        for ticket in tickets:
                            m.finish(ticket, ticket[1])
                    m.observe("reading", self.driver)
                    if not late:
                        for ticket in tickets:
                            m.finish(ticket, ticket[1])
                    m.release(self.driver, self.pool)
                    self.assertTrue(m.held <= m.joined.keys())
                    m.held.clear()
                    m.release(self.driver, self.pool)
                    m.admit(self.driver, self.pool)
                    self.assertEqual(m.joined, have)
                    self.assertEqual(set(m.ready), chosen)
                    self.assertFalse(set(m.released.values()) & set(have.values()))


class Scheduling(TestCase):
    def test_streaming_assignment(self):
        # A rolling change at a window edge must not lose the unissued
        # tail of a four-task lookahead or accept two receipts for a task.
        for bound in (1, 3, 4, 7, 32, 256):
            ex = Exchange(1)
            ex.spec = {"stage_tasks": bound}
            ex.scope = SCOPE
            accepted = []

            def control(s):
                if s["completed"] >= 19:
                    return ready(3, 0)
                if s["completed"] >= 5:
                    return ready(2, 0, 1, 2, 3)
                return ready(1, 0)

            ex.fleet = SimpleNamespace(membership=control)
            ex.join = ex.release = lambda i: None
            receipt = dict(size=48, sha=digest(bytes(48)))

            def issue(t):
                window.slots[t.number] = SimpleNamespace(receipt=receipt)

            def accept(n):
                window.slots.pop(n)
                window.accepted += 1
                accepted.append(n)

            def dispatch(item):
                task, a, i = item
                return receipt, [dict(source=i, wire=12, number=task.number)], 10

            def fold(workers, window):
                ex.outputs = [[]]
                ex.live = 0
                ex.folds += 1
                ex.members.held.clear()
                ex.members.release(ex, workers)

            ex.map = dispatch
            ex.fold = fold
            window = SimpleNamespace(
                issue=issue,
                accept=accept,
                accepted=0,
                slots={},
                lease=lambda n: (n, None, 1),
                deliver=lambda *a: True,
            )
            tasks = (SimpleNamespace(number=i, size=i) for i in range(1, 44))
            with ThreadPoolExecutor(4) as workers:
                _, stats = ex.maps(tasks, window, workers, lambda: None)
                ex.cleanup(workers)
            self.assertEqual(accepted, list(range(1, 44)))
            self.assertEqual(stats["launched"], 43)
            self.assertEqual(ex.stats["drained"], 3)
            self.assertEqual(ex.members.data_bytes, sum(accepted))
            self.assertLessEqual(ex.stats["peak_window"], bound)


class ReaderRecovery(TestCase):
    def setUp(self):
        self.t = Task(1, "3" * 64, b"task", 2, 3, 8192)
        self.window = Window(
            Path("."), SimpleNamespace(reads=6, data_mib=1, stage_mib=256), Pool(readers=4)
        )
        self.r = dict(
            version=VERSION,
            number=1,
            key=self.t.key,
            attempt=1,
            size=48,
            sha="d" * 64,
            stats=dict(consumed=2),
            usage=dict(rc=0, user_us=2, system_us=1, rss_kib=1),
            stage=1,
        )
        self.window.issue(self.t)
        self.window.lease(1)
        self.assertTrue(self.window.deliver(1, 1, encode(self.r)))
        self.window.accept(1)
        self.pool = self.enterContext(ThreadPoolExecutor(4))
        d = self.driver = Exchange(1)
        d.rescue = Rescue()
        d.join = d.release = lambda i: None
        d.end = 1e18
        self.want = ready(1, 0, 3)
        m = self.m = d.members = Membership(lambda s: self.want, 1, SCOPE, d.stats)
        m.observe("opening", d)
        m.admit(d, self.pool)
        token = m.lease(3, 1, 1)
        m.finish(token, token[1], self.t.size)
        self.p = dict(
            wire=30,
            source=3,
            task=self.t.key,
            attempt=1,
            input=self.r["sha"],
            sha="a" * 64,
            size=48,
        )
        self.prefix = {"through": 80, "source": 0}
        d.outputs[0].append(self.prefix)
        d.rescue.remember(d, 3, self.t, self.r)
        d.remember([self.p])
        self.lost = dict(ready(2, 0), lost={"3": m.joined[3]})
        self.new = dict(self.p, attempt=2, source=0)
        d.map = lambda t: (dict(self.r, attempt=2), [self.new], 101)

    def restore(self):
        self.want = self.lost
        self.m.observe("queued", self.driver)
        self.driver.rescue.restore(self.driver, self.window)

    def test_replace_without_double_accept(self):
        self.restore()
        self.restore()
        self.assertEqual(self.driver.outputs, [[self.prefix, self.new]])
        self.assertEqual((self.driver.live, self.driver.completed), (1, 1))
        self.assertEqual(self.driver.occupied, [30, 0, 0, 0])
        self.assertEqual(self.driver.rescue.bytes, 0)
        stats = self.window.close(1, 2, 3, 8192)
        for key, value in dict(
            tasks=1,
            retries=1,
            charged_gets=6,
            charged_bytes=16384,
            worker_cpu_us=6,
            partial_bytes=96,
        ).items():
            self.assertEqual(stats[key], value)
        self.assertFalse(self.window.deliver(1, 1, encode(self.r)))
        self.assertEqual(self.driver.stats["recreated_tasks"], 1)

    def test_reject_owner_loss_stale_proof_and_unconfirmed_process(self):
        for phase, want in [
            ("reading", self.lost),
            ("merging", self.lost),
            ("queued", dict(ready(2, 3), lost={"0": self.m.joined[0]})),
            ("queued", dict(ready(2, 0), lost={"3": "f" * 16})),
            ("queued", dict(ready(2, 0), lost={"3": self.m.joined[3], "1": "e" * 16})),
        ]:
            self.want = want
            with self.assertRaises(ValueError):
                self.m.observe(phase, self.driver)
        self.restore()
        self.want = dict(ready(3, 0), lost={"2": "f" * 16})
        with self.assertRaises(ValueError):
            self.m.observe("queued", self.driver)

    def test_changed_receipt_and_wrong_partition(self):
        self.new["sha"] = "b" * 64
        with self.assertRaisesRegex(ValueError, "partition changed"):
            self.restore()
        self.assertEqual(self.driver.outputs, [[self.prefix, self.p]])

    def test_changed_digest(self):
        self.r["sha"] = "5" * 64
        with self.assertRaisesRegex(ValueError, "changed accepted result"):
            self.restore()

    def test_no_remaining_budget(self):
        self.window.opts.reads = 5
        self.driver.map = lambda item: self.fail("must reject before download")
        with self.assertRaisesRegex(ValueError, "transfer budget"):
            self.restore()

    def test_attempt_exhaustion(self):
        self.window.pool = Pool(readers=4, attempts=1)
        with self.assertRaisesRegex(ValueError, "attempts exhausted"):
            self.restore()

    def test_retention_cap_and_trim(self):
        r = self.driver.rescue
        r.bytes = DESCRIPTORS - 4
        self.assertTrue(r.fits({3: self.t}))
        self.assertFalse(r.fits({3: self.t, 2: self.t}))
        r.clear()
        self.assertFalse(r.entries)
        self.assertEqual(r.bytes, 0)
        with self.assertRaisesRegex(ValueError, "still referenced"):
            self.restore()


class Packing(TestCase):
    @staticmethod
    def item(i, sizes, staged=20 * MIB):
        return (i, SimpleNamespace(size=staged), None, None, None, [(0, s) for s in sizes])

    def groups(self, values, stage=1024 * MIB, files=8, **targets):
        stats = {}
        plans = list(
            pack_selected(iter(values), files, stage, dict(mib=8, gets=8) | targets, stats)
        )
        self.assertEqual([x for group in plans for x in group], values)
        for group in plans:
            self.assertTrue(1 <= len(group) <= files)
            self.assertLessEqual(sum(t[1].size for t in group), stage)
        return list(map(len, plans)), stats

    def test_tiny_and_empty(self):
        self.assertEqual(self.groups([])[0], [])
        lengths, stats = self.groups([self.item(i, [1]) for i in range(17)])
        self.assertEqual(lengths, [8, 8, 1])
        self.assertEqual(stats["max_gets"], 8)

    def test_indivisible_file_and_limits(self):
        sizes = ([MIB] * 2, [MIB] * 6, [1] * 9, [1], [MIB * 7], [MIB * 8, MIB], [1])
        items = [self.item(i, s) for i, s in enumerate(sizes)]
        lengths, stats = self.groups(items)
        self.assertEqual(lengths, [2, 1, 2, 1, 1])
        self.assertEqual(stats["singles_over_target"], 2)
        self.assertEqual(stats["max_gets"], 9)
        self.assertEqual(stats["max_bytes"], 9 * MIB)
        self.assertEqual(self.groups(items, stage=20 * MIB)[0], [1] * 7)
        with self.assertRaises(ValueError):
            self.groups(items, stage=20 * MIB - 1)
        for options in [dict(gets=0), dict(mib=513), dict(mib=True), dict(magic=1)]:
            with self.assertRaises(ValueError):
                self.groups(items, **options)

    def test_mixed_layouts(self):
        # Bounded exhaustive check over short streams including repeats.
        variants = ([1024], [4 * MIB], [7 * MIB], [1] * 5, [5 * MIB] * 2)
        for pattern in product(variants, repeat=4):
            items = [self.item(i, arr) for i, arr in enumerate(pattern)]
            lengths, _ = self.groups(items, files=3)
            at = 0
            for n in lengths:
                rows = pattern[at : at + n]
                self.assertTrue(
                    n == 1 or sum(map(len, rows)) <= 8 and sum(map(sum, rows)) <= 8 * MIB
                )
                if at + n < len(pattern) and n < 3:
                    rows = pattern[at : at + n + 1]
                    self.assertTrue(sum(map(len, rows)) > 8 or sum(map(sum, rows)) > 8 * MIB)
                at += n

    def test_admission_rate_does_not_reset_on_resize(self):
        now = [100]

        def sleep(dt):
            now[0] += round(dt * 10**9)

        with patch("membership.clock", lambda: now[0]), patch("membership.sleep", sleep):

            def control(s):
                return wanted

            control.link_mib_s = 16
            wanted = ready(1, 0)
            m = Membership(control, 1, SCOPE, Counter())
            driver = SimpleNamespace(folds=0, completed=0)
            m.observe("opening", driver)
            m.reserve(4 * MIB)
            wanted = ready(2, 0, 1, 2, 3)
            m.observe("queued", driver)
            m.pace(1)
            self.assertEqual(now[0], 250000100)
            m.reserve(32 * MIB)
            with self.assertRaises(TimeoutError):
                m.pace(1)
            m.pace(3)
            self.assertEqual(m.stats["scheduled_bytes"], 36 * MIB)
            self.assertEqual(m.stats["rate_wait_ns"], 2250000000)

    def test_explicit_flags(self):
        with TemporaryDirectory() as directory:
            pin = Path(directory) / "pin"
            pin.write_bytes(encode(dict(mode="emulator", format="ZDR1")))

            def parse(*flags):
                args = parser().parse_args(
                    [
                        "--pin",
                        str(pin),
                        "--worker-pool",
                        "cfg",
                        "--native-dir",
                        directory,
                        "-q",
                        "select 1",
                        *flags,
                    ]
                )
                return prepare(args, dict(origin=dict(mode="emulator"), dedicated_peers=True), 4)

            elastic = [
                "--peer-membership",
                "workers",
                "--peer-status",
                "status",
                "--distributed-sql",
            ]
            spec, sizing = parse(*elastic, "--auto-batch", "--batch-mib", "16")
            self.assertIsNone(sizing)
            self.assertEqual(spec["packing"], dict(mib=16, gets=8))
            self.assertEqual(spec["pool"]["batch_files"], 8)
            self.assertNotIn("packing", parse()[0])
            self.assertEqual(parse()[0]["pool"]["batch_files"], 4)
            for bad in [
                ["--peer-membership", "only"],
                ["--peer-status", "only"],
                ["--peer-link-mib-s", "8"],
                ["--batch-gets", "4"],
                ["--auto-batch", "--checkpoint-dir", "a"],
                [*elastic, "--peer-replay"],
                [*elastic, "--peer-link-mib-s", "0"],
            ]:
                with self.subTest(bad=bad), self.assertRaises(ValueError):
                    parse(*bad)


if __name__ == "__main__":
    main()
