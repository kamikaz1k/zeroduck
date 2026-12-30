"""One bounded queue for several indexed queries in one coordinator process."""

from collections import deque
from contextlib import contextmanager
from copy import deepcopy
from threading import Condition
from time import monotonic, monotonic_ns

from attached import Attached
from endpoints import Indexed, PoolClient, channel, signer
from pool_budget import DISK_LIMIT, PoolBudget
from query_job import execute_query
from r2_pages import MIB, check, integer
from ranged import time_left
from sizing import Profile, Sizer, up

SECOND = 1_000_000_000


class Allocation:
    """A query owns a turn, never a dedicated worker. All changes use the same lock."""

    def __init__(self, pool):
        self.pool = pool
        self.active = False
        self.last = self.wait_ns = self.index_bytes = self.data_bytes = self.calls = 0

    def index(self, size):
        p = self.pool
        with p.ready:
            check(self.active, "query has ended")
            mark = p.charge(integer(size, 1), 1, 0)
            self.index_bytes += size
        if p.ledger is not None:
            p.ledger.flush(p, mark)

    def acquire(self, size, gets, end):
        p = self.pool
        start = monotonic_ns()
        token = (self, object())
        with p.ready:
            integer(size, 1, p.max_live)
            integer(gets, 1)
            check(self.active, "query has ended")
            p.waiting.append(token)
            p.ready.notify_all()
            try:
                while True:
                    if p.ledger is not None:
                        p.ledger.check_owner()
                    left = time_left(end)
                    check(
                        len(p.held) < p.width and size + p.held_bytes <= p.max_live,
                        "capacity held for unconfirmed attempts",
                    )
                    wait = left
                    if p.idle and p.turn() is token and p.live + size <= p.max_live:
                        delay = p.refill(size)
                        if not delay:
                            # Prefer healthy slots, then rotate across equals.
                            endpoint = min(p.idle, key=lambda e: p.cooldown.get(e, 0))
                            mark = p.charge(size, gets, 1, endpoint)
                            p.cooldown.pop(endpoint, None)
                            p.idle.remove(endpoint)
                            p.running[endpoint] = self, size
                            p.live += size
                            p.peak_bytes = max(p.peak_bytes, p.live)
                            p.peak_slots = max(p.peak_slots, len(p.running) + len(p.held))
                            self.wait_ns += monotonic_ns() - start
                            self.data_bytes += size
                            self.calls += 1
                            self.last = p.calls
                            break
                        wait = min(wait, delay)
                    p.ready.wait(wait)
            finally:
                p.waiting.remove(token)
                p.ready.notify_all()
        if p.ledger is not None:
            try:
                p.ledger.flush(p, mark)
            except BaseException:
                self.release(endpoint, lost=True)
                raise
        return endpoint

    def release(self, endpoint, lost=False):
        p = self.pool
        if not lost and p.ledger is not None:
            try:
                with p.ready:
                    check(endpoint in p.running and p.running[endpoint][0] is self, "unowned slot")
                    mark = p.ledger.mark(p, endpoint, 0)
                p.ledger.flush(p, mark)
            except BaseException:
                self.release(endpoint, lost=True)
                raise
        with p.ready:
            check(endpoint in p.running and p.running[endpoint][0] is self, "unowned slot")
            size = p.running.pop(endpoint)[1]
            if lost and p.hold_uncertain:
                p.held.add(endpoint)
                p.held_bytes += size
            else:
                p.live -= size
                if lost:
                    p.cooldown[endpoint] = monotonic() + 3
                p.idle.append(endpoint)
            p.ready.notify_all()


class SharedPool:
    """Hard dispatch limits. Account for uncertain attempts even when a worker disappears.

    Query admission is FIFO. Task-level round robin rotates between queries
    with work ready now. No key, SQL string or future wave is inspected.
    """

    def __init__(
        self,
        config,
        *,
        active=4,
        queued=16,
        max_inflight_bytes=256 * MIB,
        max_calls=65536,
        max_gets=1 << 22,
        max_bytes=1 << 40,
        data_bytes_s=None,
        hold_uncertain=False,
        order="round-robin",
        client=None,
    ):
        self.config = config
        self.width = integer(len(config["workers"]), 1, 16)
        self.active = integer(active, 1, 16)
        self.queued = integer(queued, 0, 1024)
        self.max_live = integer(max_inflight_bytes, 1)
        self.max_calls = integer(max_calls, 1)
        self.max_gets = integer(max_gets, 1)
        self.max_bytes = integer(max_bytes, 1)
        self.rate = None if data_bytes_s is None else integer(data_bytes_s, 1)
        check(type(hold_uncertain) is bool, "uncertain attempt policy")
        self.hold_uncertain = hold_uncertain
        self.held = set()
        self.held_bytes = 0
        self.credit = self.max_live * SECOND
        self.updated = monotonic_ns()
        self.channels = tuple(
            channel(item, emulator=config["origin"]["mode"] == "emulator")
            for item in config["workers"]
        )
        self.signer = signer(config) if client is None else client
        check(order in ("fifo", "round-robin"), "unknown dispatch order")
        self.order = order
        self.ready = Condition()
        self.idle = list(self.channels)
        self.cooldown = {}
        self.admission = deque()
        self.running = {}
        self.waiting = []
        self.admitted = self.live = self.calls = self.gets = self.bytes = 0
        self.peak_queries = self.peak_slots = self.peak_bytes = 0
        self.ledger = None

    @classmethod
    @contextmanager
    def retained(cls, config, path, *, resume=False, **options):
        """Optional shared read budget on one private, retained POSIX volume.

        Restart with the same limits, origin and ordered endpoints. This
        reopens a pool, not individual SQL jobs. Never infer a fresh budget
        when a required ledger is missing.
        """
        check(
            type(resume) is bool and options.pop("hold_uncertain", True) is True,
            "retained pools must keep uncertain slots",
        )
        with Attached(path, resume=resume, limit=DISK_LIMIT) as disk:
            pool = cls(deepcopy(config), hold_uncertain=True, **options)
            pool.ledger = PoolBudget(disk, pool)
            try:
                yield pool
            finally:
                # Do not release the directory lock while another thread
                # is still installing the old owner's last head.
                with pool.ledger.writer, pool.ready:
                    pool.ledger.failed = True
                    pool.ready.notify_all()
                    check(
                        not (pool.admitted or pool.admission or pool.running or pool.waiting),
                        "join all callers before closing the pool",
                    )

    def turn(self):
        # FIFO within one query. Reserve room for the chosen task rather
        # than starving a large range by constantly skipping over it.
        if self.order == "fifo":
            return self.waiting[0]
        return min(self.waiting, key=lambda pair: pair[0].last)

    def refill(self, size):
        if self.rate is not None:
            now = monotonic_ns()
            self.credit = min(
                self.max_live * SECOND, self.credit + self.rate * (now - self.updated)
            )
            self.updated = now
            if self.credit < size * SECOND:
                return (size * SECOND - self.credit) / (self.rate * SECOND)
        return 0

    def charge(self, size, gets, calls, endpoint=None):
        if self.ledger is not None:
            self.ledger.check_owner()
            check(calls == int(endpoint is not None), "missing slot reservation")
        check(
            self.calls + calls <= self.max_calls
            and self.gets + gets <= self.max_gets
            and self.bytes + size <= self.max_bytes,
            "shared read budget",
        )
        if self.rate is not None and calls:
            self.credit -= size * SECOND
        self.calls += calls
        self.gets += gets
        self.bytes += size
        if self.ledger is not None:
            return self.ledger.mark(self, endpoint, size)
        return None

    @contextmanager
    def admit(self, timeout=30):
        end = monotonic() + integer(timeout, 1, 180)
        job = Allocation(self)
        with self.ready:
            if self.ledger is not None:
                self.ledger.check_owner()
            check(
                self.admitted + len(self.admission) < self.active + self.queued, "query queue full"
            )
            self.admission.append(job)
            try:
                while self.admission[0] is not job or self.admitted >= self.active:
                    self.ready.wait(time_left(end))
                time_left(end)
                if self.ledger is not None:
                    self.ledger.check_owner()
                # A newcomer can precede the most recent winner once. A
                # stream of arrivals cannot jump ahead of an older waiter.
                job.last = max(0, self.calls - 1)
                job.active = True
                self.admitted += 1
                self.peak_queries = max(self.peak_queries, self.admitted)
            finally:
                self.admission.remove(job)
                self.ready.notify_all()
        try:
            yield job
        finally:
            with self.ready:
                job.active = False
                self.admitted -= 1
                self.ready.notify_all()
                check(
                    all(j is not job for j, _ in [*self.running.values(), *self.waiting]),
                    "query exited with live leases",
                )

    def execute(
        self,
        spec,
        *,
        installed,
        scratch,
        output=None,
        profile=None,
        schedule=None,
        queue_timeout=30,
        attempt_timeout=180,
        hook=lambda *args: None,
    ):
        """Synchronous, thread-safe native API. One private spool per caller."""
        start = monotonic_ns()
        with self.admit(queue_timeout) as job:
            store = Indexed(
                self.config, spec["pin"]["run"], client=self.signer, account_index=job.index
            )
            fleet = PoolClient(self.config, controls=installed.duck is not None, allocation=job)
            options = (
                dict(schedule)
                if schedule is not None
                else {"fixed": min(4, spec["pool"]["readers"])}
            )
            queue = monotonic_ns() - start
            options["queue_ms"] = integer(options.get("queue_ms", 0)) + up(queue, 1_000_000)
            sizer = Sizer(profile or Profile(**self.config.get("profile", {})), **options)
            row = execute_query(
                store,
                fleet,
                spec=spec,
                timeout=integer(attempt_timeout, 1, 180),
                sizing=sizer,
                installed=installed,
                scratch=scratch,
                output=output,
                hook=hook,
            )
            row["elapsed_ns"] = monotonic_ns() - start
            row["admission_ns"] = queue
            row["slot_wait_ns"] = job.wait_ns
            row["rpc"] = fleet.summary()
            row["reserved"] = {"index": job.index_bytes, "data": job.data_bytes, "calls": job.calls}
            return row

    def summary(self):
        with self.ready:
            return {
                "calls": self.calls,
                "bytes": self.bytes,
                "gets": self.gets,
                "running": len(self.running),
                "admitted": self.admitted,
                "queued": len(self.admission),
                "waiting": len(self.waiting),
                "inflight": self.live,
                "held_slots": len(self.held),
                "held_bytes": self.held_bytes,
                "peak_slots": self.peak_slots,
                "peak_bytes": self.peak_bytes,
                "peak_queries": self.peak_queries,
            }
