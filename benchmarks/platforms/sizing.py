"""Choose concurrency per bounded wave. No lookup by SQL, key, table or engine."""

from collections import Counter
from dataclasses import dataclass, replace
from heapq import heapify, heapreplace
from time import monotonic_ns

from r2_pages import MIB, check, integer
from scatter_limits import MAX_READERS


def up(n, d):
    return (n + d - 1) // d


@dataclass(frozen=True)
class Profile:
    # Estimates, not service guarantees or a cloud tariff. All per-task
    # estimates use integer microseconds. Supply measured values per pool.
    task_us: int = 5000
    range_us: int = 4000
    file_us: int = 400
    reader_mib_s: int = 64
    shared_mib_s: int = 128
    shared_gets_s: int = 1200
    sign_us: int = 300
    finish_us: int = 20000
    merge_mib_s: int = 10
    reply_pct: int = 10
    warm: int = 1
    cold_ms: int = 150

    def __post_init__(self):
        for k in ("task_us", "range_us", "file_us", "sign_us", "finish_us", "cold_ms"):
            integer(getattr(self, k), 0, 10**9)
        for k in ("reader_mib_s", "shared_mib_s", "shared_gets_s", "merge_mib_s"):
            integer(getattr(self, k), 1, 10**9)
        integer(self.warm, 0, MAX_READERS)
        integer(self.reply_pct, 0, 10000)


@dataclass(frozen=True)
class Offer:
    lanes: int
    duration_us: int
    cost_us: int
    merge_us: int
    live_bytes: int


def offers(tasks, limit, profile, max_bytes):
    """FIFO prediction with a shared link and shared GET floor.

    Raw input ranges and payload lengths have already been planned. The
    volume of partial replies is unknown. Its prior is deployment supplied.
    Never require a second directory walk to forecast unseen work.
    """
    p = profile
    integer(len(tasks), 1, MAX_READERS)
    integer(limit, 1, MAX_READERS)
    sizes = sorted((integer(t.size, 1) for t in tasks), reverse=True)
    total = sum(sizes)
    gets = sum(integer(t.gets, 1) for t in tasks)
    base = [
        max(
            1,
            p.task_us
            + t.gets * p.range_us
            + t.files * p.file_us
            + up(t.size * 1_000_000, p.reader_mib_s * MIB),
        )
        for t in tasks
    ]
    partial = up(total * p.reply_pct, 100)
    merge = p.finish_us + up(partial * 1_000_000, p.merge_mib_s * MIB)
    traffic = total + partial + sum(len(t.payload) for t in tasks)
    floor = max(
        up(traffic * 1_000_000, p.shared_mib_s * MIB),
        up(gets * 1_000_000, p.shared_gets_s),
        gets * p.sign_us,
    )
    live = 0
    for count, peak in enumerate(sizes[:limit], 1):
        live += peak
        if live > max_bytes:
            break
        lanes = [0 if i < p.warm else p.cold_ms * 1000 for i in range(count)]
        cold = sum(lanes)
        # First wave really starts 'count' tasks. Do not let a hypothetical
        # already-free warm lane make the cold tasks disappear.
        for i in range(count):
            lanes[i] += base[i]
        heapify(lanes)
        for us in base[count:]:
            heapreplace(lanes, lanes[0] + us)
        span = max(lanes)
        # Cost proxy = summed occupied worker time with saturation wait.
        # Cheapest admissible offer wins ties by smaller reader count.
        cost = sum(base) + cold + max(0, floor - span) * count
        yield Offer(count, max(span, floor) + merge, cost, merge, live)


def choose(options, remaining_us, fixed=None):
    check(options, "one task exceeds the in-flight byte limit")
    fastest = min(options, key=lambda o: (o.duration_us, o.cost_us, o.lanes))
    impossible = remaining_us is not None and fastest.duration_us > remaining_us
    if fixed is not None:
        return options[min(fixed, len(options)) - 1], impossible
    if impossible:
        return fastest, True
    # No deadline means use the first cost-efficient point within 10% of
    # the fastest prediction. A deadline explicitly replaces that target.
    target = remaining_us if remaining_us is not None else up(fastest.duration_us * 11, 10)
    feasible = (o for o in options if o.duration_us <= target)
    return min(feasible, key=lambda o: (o.cost_us, o.lanes)), False


class Sizer:
    """Single-query budget ledger. Public execution uses a fresh ledger per query."""

    def __init__(
        self,
        profile=Profile(),
        *,
        deadline_ms=None,
        queue_ms=0,
        max_inflight_mib=256,
        max_calls=65536,
        worker_budget_ms=None,
        fixed=None,
        share=None,
    ):
        self.profile = profile
        self.deadline = None if deadline_ms is None else integer(deadline_ms, 1, 10**10)
        self.queue_ms = integer(queue_ms, 0, 10**10)
        self.max_bytes = integer(max_inflight_mib, 1, 1 << 30) * MIB
        self.max_calls = integer(max_calls, 1, 1 << 40)
        self.budget = None if worker_budget_ms is None else integer(worker_budget_ms, 1, 10**13)
        self.fixed = None if fixed is None else integer(fixed, 1, MAX_READERS)
        check(share is None or (callable(share) and fixed is None), "automatic share only")
        self.share = share
        self.hist = Counter()
        self.used_ms = self.launches = self.unreachable = self.max_live = 0
        self.predicted_cost_us = self.slot_ns = 0
        self.first = self.start = self.pending = None

    def begin(self, start, limit):
        check(self.start is None, "use a new budget for each query")
        self.start = integer(start)
        self.limit = integer(limit, 1, MAX_READERS)
        check(self.fixed is None or self.fixed <= self.limit, "worker count exceeds pool")

    def reserve(self, tasks, timeout):
        check(self.start is not None and self.pending is None, "invalid wave")
        n = len(tasks)
        check(self.launches + n <= self.max_calls, "worker call budget")
        remaining = None
        elapsed = (monotonic_ns() - self.start) // 1000
        if self.deadline is not None:
            remaining = 1000 * (self.deadline - self.queue_ms) - elapsed
        limit, profile = self.limit, self.profile
        if self.share is not None:
            # Take a snapshot for prediction only. The dispatcher still
            # enforces actual slot, rate and byte limits under its lock.
            slots, peers = self.share()
            limit = min(limit, up(integer(slots, 1, MAX_READERS), integer(peers, 1, MAX_READERS)))
            profile = replace(
                profile,
                shared_mib_s=max(1, profile.shared_mib_s // peers),
                shared_gets_s=max(1, profile.shared_gets_s // peers),
            )
        options = list(offers(tasks, limit, profile, self.max_bytes))
        # A full wave may be followed by more work. Spending the entire
        # remaining query deadline on each such wave serializes long scans.
        target = remaining
        if self.share is not None and n >= 2 * self.limit:
            near = up(min(o.duration_us for o in options) * 11, 10)
            target = near if remaining is None else min(near, remaining)
        chosen, unlikely = choose(options, target, self.fixed)
        cap = integer(int(timeout * 1000), 1, 180000)
        if self.budget is not None:
            # Reserve all pending attempts before the first send. An
            # ambiguous failure consumes the entire timeout reservation.
            cap = min(cap, (self.budget - self.used_ms) // n)
            check(cap > 0 and chosen.cost_us <= 1000 * cap * n, "worker time budget")
        self.pending = (cap, n, chosen.lanes)
        self.hist[chosen.lanes] += 1
        self.launches += n
        self.unreachable += int(unlikely)
        self.predicted_cost_us += chosen.cost_us
        self.max_live = max(self.max_live, chosen.live_bytes)
        if self.first is None:
            self.first = {
                "lanes": chosen.lanes,
                "estimate_us": chosen.duration_us,
                "merge_us": chosen.merge_us,
                "remaining_us": remaining,
                "tasks": n,
                "unreachable": unlikely,
            }
        return chosen.lanes, cap / 1000

    def settle(self, success_ns, failures, wall_ns):
        cap, n, lanes = self.pending
        check(len(success_ns) + failures == n, "missing charges")
        elapsed = [up(integer(ns), 1_000_000) for ns in success_ns]
        self.slot_ns += integer(wall_ns) * lanes
        if self.budget is not None:
            check(all(ms <= cap for ms in elapsed), "worker exceeded reservation")
        self.used_ms += sum(elapsed) + failures * cap
        check(self.budget is None or self.used_ms <= self.budget, "worker budget exhausted")
        self.pending = None

    def report(self, duration_ns):
        check(self.pending is None and self.start is not None, "unclosed budget")
        total = integer(duration_ns) + self.queue_ms * 1_000_000
        return {
            "policy": "balanced" if self.share else ("auto" if self.fixed is None else "fixed"),
            "fixed": self.fixed,
            "deadline_ms": self.deadline,
            "queue_ms": self.queue_ms,
            "met": None if self.deadline is None else total <= self.deadline * 1_000_000,
            "first": self.first,
            "waves": {str(k): v for k, v in sorted(self.hist.items())},
            "unreachable_waves": self.unreachable,
            "peak_readers": max(self.hist, default=0),
            "peak_inflight_bound": self.max_live,
            "attempts": self.launches,
            "estimated_worker_us": self.predicted_cost_us,
            "worker_budget_ms": self.budget,
            "charged_worker_ms": self.used_ms,
            "active_slot_ns": self.slot_ns,
        }
