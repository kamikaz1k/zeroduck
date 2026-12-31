"""Deterministic admission, accounting and contention tests. No external services."""

import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
from pathlib import Path
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / s) for s in ("elastic", "scatter", "remote_stream", "movielens")]
from endpoints import PoolClient
from native import LostWorker
from r2_pages import encode
from shared import Allocation, SharedPool
from test_pool import CFG, assignment, fake, response


def pool(n=2, **opts):
    cfg = dict(CFG, workers=CFG["workers"][:n])
    return SharedPool(cfg, client=Mock(), **opts)


def await_count(p, n):
    with p.ready:
        if not p.ready.wait_for(lambda: len(p.waiting) == n, timeout=2):
            raise RuntimeError("not queued")


class Shared(unittest.TestCase):
    def test_bounded_preference_for_earlier_deadlines(self):
        for bound, expected in ((0, [0, 1, 2, 3, 4]), (2, [3, 4, 0, 1, 2])):
            p = pool(active=1, queued=5, max_bypasses=bound)
            order = []

            def run(i, target, p=p, order=order):
                with p.admit(deadline_ns=target) as job:
                    order.append((i, job.passed, job.overtaken))

            with ThreadPoolExecutor(5) as group:
                tasks = []
                with p.admit():
                    for i, target in enumerate((None, 400, 100, 50, 50)):
                        tasks.append(group.submit(run, i, target))
                        end = time.monotonic() + 2
                        while p.summary()["queued"] != i + 1:
                            self.assertLess(time.monotonic(), end)
                            time.sleep(0.001)
                for t in tasks:
                    t.result(timeout=2)
            self.assertEqual([v[0] for v in order], expected)
            self.assertEqual(sum(v[1] for v in order), sum(v[2] for v in order))
            self.assertLessEqual(max(v[2] for v in order), bound)
            self.assertEqual(p.summary()["peak_queries"], 1)

    def test_all_six_request_permutations_respect_bypass_limit(self):
        p = pool(max_bypasses=2)
        for targets in permutations(range(6)):
            jobs = [Allocation(p) for _ in targets]
            for job, d in zip(jobs, targets, strict=True):
                job.target = d
                p.admission.append(job)
            order = []
            while p.admission:
                chosen = p.next_waiter()
                order.append(chosen)
                for older in p.admission:
                    if older is chosen:
                        break
                    older.overtaken += 1
                p.admission.remove(chosen)
            self.assertEqual(order[0].target, 0)
            for i, job in enumerate(jobs):
                passed = sum(order.index(x) < order.index(job) for x in jobs[i + 1 :])
                self.assertEqual(job.overtaken, passed)
                self.assertLessEqual(passed, 2)

    def test_when_full_reject_without_starting_another_query(self):
        p = pool(active=1, queued=0)
        with p.admit() as a:
            with self.assertRaisesRegex(ValueError, "queue full"), p.admit():
                pass
            self.assertEqual(p.summary()["admitted"], 1)
        with self.assertRaisesRegex(ValueError, "ended"):
            a.index(1)
        self.assertEqual(p.summary()["admitted"], 0)

    def test_round_robin_versus_fifo(self):
        for order in ("fifo", "round-robin"):
            with self.subTest(order=order), ThreadPoolExecutor(2) as group:
                p = pool(1, order=order)
                sequence = []

                def complete(job, name, sequence=sequence):
                    slot = job.acquire(99, 2, time.monotonic() + 5)
                    sequence.append(name)
                    job.release(slot)

                with p.admit() as long, p.admit() as short:
                    slot = long.acquire(99, 2, time.monotonic() + 5)
                    first = group.submit(complete, long, "continued")
                    await_count(p, 1)
                    second = group.submit(complete, short, "new")
                    await_count(p, 2)
                    long.release(slot)
                    first.result(3)
                    second.result(3)
                self.assertEqual(sequence[0], "new" if order == "round-robin" else "continued")
                self.assertEqual(p.summary()["calls"], 3)
                self.assertEqual(p.summary()["bytes"], 297)
                self.assertEqual(p.summary()["gets"], 6)

    def test_byte_limit_without_starving_large_work(self):
        p = pool(max_inflight_bytes=120)
        with p.admit() as a, p.admit() as b, ThreadPoolExecutor(2) as group:
            end = time.monotonic() + 4
            one = a.acquire(90, 1, end)
            first = group.submit(b.acquire, 85, 1, end)
            await_count(p, 1)
            second = group.submit(a.acquire, 10, 1, end)
            await_count(p, 2)
            self.assertEqual(p.summary()["inflight"], 90)
            self.assertEqual(p.summary()["running"], 1)
            a.release(one)
            x, y = first.result(2), second.result(2)
            self.assertNotEqual(x, y)
            self.assertEqual(p.summary()["inflight"], 95)
            with self.assertRaisesRegex(ValueError, "unowned"):
                a.release(x)
            b.release(x)
            a.release(y)
            with self.assertRaisesRegex(ValueError, "unowned"):
                a.release(y)
        self.assertEqual(p.summary()["peak_bytes"], 95)
        self.assertFalse(p.summary()["inflight"])

    def test_timed_out_waiter_neither_blocks_nor_charges(self):
        p = pool(1)
        with p.admit() as a, p.admit() as b:
            held = a.acquire(8, 1, time.monotonic() + 1)
            with self.assertRaises(TimeoutError):
                b.acquire(8, 1, time.monotonic() + 0.005)
            a.release(held, lost=True)
            b.release(b.acquire(7, 1, time.monotonic() + 1))
        self.assertEqual(p.summary()["calls"], 2)
        self.assertEqual(p.summary()["waiting"], 0)
        self.assertEqual(p.summary()["bytes"], 15)

    def test_shared_budget_includes_index_and_lost_work(self):
        for constraint in ({"max_calls": 1}, {"max_bytes": 25}, {"max_gets": 4}):
            p = pool(**constraint)
            with p.admit() as a, p.admit() as b:
                a.index(10)
                b.index(5)
                a.release(a.acquire(10, 2, time.monotonic() + 2), lost=True)
                before = p.summary()
                with self.assertRaisesRegex(ValueError, "read budget"):
                    b.acquire(1, 1, time.monotonic() + 2)
                self.assertEqual(before, p.summary())
            self.assertEqual(p.summary()["bytes"], 25)
            self.assertEqual(p.summary()["gets"], 4)

    def test_refill_stops_at_one_burst(self):
        with patch("shared.monotonic_ns", return_value=0) as now:
            p = pool(data_bytes_s=50, max_inflight_bytes=75)
            p.charge(75, 1, 1)
            self.assertEqual(p.refill(75), 1.5)
            now.return_value = 500_000_000
            self.assertEqual(p.refill(50), 0.5)
            now.return_value = 10**12
            self.assertEqual(p.refill(75), 0)
            p.charge(75, 1, 1)
            self.assertEqual(p.refill(1), 0.02)

    def test_failure_releases_slot_and_does_not_refund_bytes(self):
        p = pool()
        t = assignment()
        good = Mock(return_value=encode(response(t)))
        p.channels[0].send = Mock(side_effect=LostWorker())
        p.channels[1].send = good
        for failure in [True, False]:
            with p.admit() as a:
                client = PoolClient(CFG, allocation=a)

                def send(client=client):
                    return client.call(
                        fake(), None, t, 1, None, timeout=1, fault=None, codec="raw", reply=Mock()
                    )

                if failure:
                    with self.assertRaises(LostWorker):
                        send()
                else:
                    send()
        self.assertEqual(p.summary()["bytes"], 2 * t.size)
        self.assertEqual(p.summary()["running"], 0)
        self.assertEqual(good.call_count, 1)

    def test_signing_error_isolated_from_following_clients(self):
        p = pool(1)
        with p.admit() as a:
            client = PoolClient(p.config, allocation=a)
            with (
                patch("endpoints.request", side_effect=ValueError("failed")),
                self.assertRaises(ValueError),
            ):
                client.call(
                    fake(),
                    None,
                    assignment(),
                    1,
                    None,
                    timeout=1,
                    fault=None,
                    codec="raw",
                    reply=Mock(),
                )
        self.assertEqual(p.summary()["running"], 0)
        self.assertEqual(p.summary()["inflight"], 0)
        self.assertFalse(client.summary().get("calls"))
        self.assertEqual(p.summary()["calls"], 1)

    def test_hold_keeps_both_resources_after_timeout(self):
        p = pool(max_inflight_bytes=100, hold_uncertain=True)
        with p.admit() as a:
            old = a.acquire(65, 1, time.monotonic() + 1)
            a.release(old, lost=True)
        with p.admit() as b:
            with self.assertRaisesRegex(ValueError, "capacity held"):
                b.acquire(36, 1, time.monotonic() + 1)
            live = b.acquire(35, 1, time.monotonic() + 1)
            self.assertIsNot(old, live)
            b.release(live, lost=True)
        self.assertEqual(p.summary()["held_slots"], 2)
        self.assertEqual(p.summary()["held_bytes"], 100)
        self.assertEqual(p.summary()["peak_bytes"], 100)
        self.assertEqual(p.summary()["inflight"], 100)
        with p.admit() as next_query, self.assertRaisesRegex(ValueError, "capacity held"):
            next_query.acquire(1, 1, time.monotonic() + 30)

    def test_slot_loss_without_return_keeps_one_attempt(self):
        p = pool(1, hold_uncertain=True)
        p.channels[0].send = Mock(side_effect=TimeoutError())
        with p.admit() as a, self.assertRaises(TimeoutError):
            PoolClient(p.config, allocation=a).call(
                fake(),
                None,
                assignment(),
                1,
                None,
                timeout=2,
                fault=None,
                codec="raw",
                reply=Mock(),
            )
        self.assertEqual(p.summary()["held_slots"], 1)
        self.assertEqual(p.summary()["held_bytes"], assignment().size)
        self.assertEqual(p.summary()["running"], 0)


if __name__ == "__main__":
    unittest.main()
