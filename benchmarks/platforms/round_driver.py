"""A bounded rolling barrier for the dedicated peer pool.

The driver holds only one window of map receipts plus one receipt per
sorted run and input. Each owner can keep at most one run per ordinal
bit on each input. Its counters and
commitment cover the entire query, across both inputs and all retries.
"""

import json
from time import monotonic_ns

from exchange_node import FOLD, TRIM, traffic
from native import LostWorker
from r2_pages import check, digest, encode, integer
from ranged import time_left
from rounds import active, split, verify_fold
from route_wire import DEFAULT_WINDOW, MAX_HELD, MAX_MAP, MAX_META, MAX_WINDOW, address


def milliseconds(end):
    # Range grants and HTTP requests have short lives even for long jobs.
    return max(1, int(min(180, time_left(end)) * 1000))


def window_size(spec):
    return integer(spec.get("stage_tasks", DEFAULT_WINDOW), 1, MAX_WINDOW)


def job_timeout(spec, timeout):
    return min(timeout, integer(spec.get("peer_timeout_s", 180), 1, 86400))


class Stages:
    def start_rounds(self):
        self.outputs = [[] for _ in range(self.fan)]
        self.completed = 0
        self.live = 0
        self.occupied = [0] * 4
        self.folds = 0
        self.root = "0" * 64

    def before_batch(self, n, bound, workers, window):
        # Leave room for one more maximum-size partial and its framing.
        # A lost attempt can still hit the worker's independent hard limit.
        tight = max(self.occupied) > MAX_HELD - (MAX_MAP + self.fan * (65536 + 48))
        if self.live and (self.live + n > bound or tight):
            self.fold(workers, window)
        check(self.live + n <= bound, "map window overflow")
        self.stats["peak_window"] = max(self.stats["peak_window"], self.live + n)

    def remember(self, pieces):
        for target, p in zip(self.outputs, pieces, strict=True):
            target.append(p)
            self.occupied[p["source"]] += p["wire"]
        self.live += 1
        self.completed += 1
        self.stats["peak_map_wire"] = max(self.stats["peak_map_wire"], *self.occupied)

    def acknowledged(self, slot, path, q, attempts, retry_cost=0):
        # Resend exactly the same request. The worker caches an affirmative
        # receipt until the following barrier. A retry cannot add a count.
        expected = digest(encode(q))
        for i in range(attempts):
            if self.ledger:
                self.ledger.attempt(i + 1)
            if i and retry_cost:
                # A connection can fail during a remote pull. Even if the
                # worker can return its cached receipt, reserve a full pull.
                with self.fleet.lock:
                    self.charge(retry_cost)
                    self.stats.update(peer_reserved=retry_cost)
            try:
                raw = self.send(slot, path, q, MAX_META)
                if self.fault == ("fold" if path == FOLD else "advance") and (
                    slot == i == self.folds == 0
                ):
                    raise LostWorker("lost acknowledgement")
            except LostWorker:
                with self.fleet.lock:
                    self.stats.update(barrier_retries=1)
                if i + 1 >= attempts:
                    raise
                continue
            meta = json.loads(raw)
            check(encode(meta) == raw, "noncanonical barrier receipt")
            if path == TRIM:
                check(
                    meta
                    == dict(
                        advanced=digest(encode([self.scope, self.folds, q["keep"]]))
                    ),
                    "advance receipt",
                )
            else:
                check(meta["request"] == expected, "wrong fold request")
            return meta
        raise ValueError("barrier attempts exhausted")

    def fold(self, workers, window):
        start = monotonic_ns()
        check(self.live > 0, "empty fold")
        attempts = window.pool.attempts
        requests = []
        counts = []
        if self.side is not None:
            counts = [*self.counts, window.accepted]
            counts.extend([0] * (len(self.plan["relation"]["jobs"]) - len(counts)))
            check(sum(counts) == self.completed, "input barrier")
        else:
            check(window.accepted == self.completed, "map barrier")
        for i, parts in enumerate(self.outputs):
            q = dict(
                plan=self.plan,
                slot=i,
                owner=i,
                attempt=1,
                round=self.folds,
                tasks=self.completed,
                parts=parts,
                ms=milliseconds(self.end),
            )
            if counts:
                q["counts"] = counts
            if self.members:
                q["sources"] = self.members.source_ids()
            if self.spec.get("merge_all", False):
                q["merge_all"] = True
            t = traffic(self.scope, active(split(q), q), i)
            amount = t["peer_bytes"] + t["peer_requests"]
            self.charge(amount)
            self.stats.update(peer_reserved=amount)
            requests.append((q, t))

        def prepare(item):
            q, t = item
            meta = self.acknowledged(
                q["slot"], FOLD, q, attempts, t["peer_requests"] + t["peer_bytes"]
            )
            out = verify_fold(q, meta, self.scope, t)
            return out, meta

        calls = [workers.submit(prepare, req) for req in requests]
        if self.members:
            self.members.observe("folding", self)
        prepared = [call.result() for call in calls]
        keep = [[] for _ in range(4)]
        held = 0
        for parts, meta in prepared:
            for p in parts:
                keep[p["source"]].append(address(self.scope, p))
                held += p["wire"]
            self.stats["peak_runs"] = max(self.stats["peak_runs"], len(parts))
            self.stats.update(meta["transfers"])
            for key, val in meta["stats"].items():
                name = "fold_" + key
                if key in ("peak_scratch", "peak_keys", "passes", "rss_kib"):
                    self.stats[name] = max(self.stats[name], integer(val))
                else:
                    self.stats[name] += integer(val)

        # No source drops a single map piece until all acknowledgements
        # have passed identity, lineage, byte and complete-coverage checks.
        def advance(i):
            q = dict(scope=self.scope, round=self.folds, keep=keep[i])
            self.acknowledged(i, TRIM, q, attempts)

        slots = sorted(self.members.joined) if self.members else range(4)
        list(workers.map(advance, slots))
        self.outputs = [item[0] for item in prepared]
        self.root = digest(encode([self.root, self.scope, self.completed, keep]))
        self.stats["peak_prefix_wire"] = max(self.stats["peak_prefix_wire"], held)
        if "disk" in self.plan:
            self.stats["peak_retained"] = max(
                self.stats["peak_retained"],
                *(sum(r["size"] for r in parts) for parts in self.outputs),
            )
            self.stats["disk_retained_written"] += sum(
                r["size"]
                for parts, meta in prepared
                for r in parts
                if r["request"] == meta["request"]
            )
        self.stats.update(
            folds=1, folded_tasks=self.live, fold_ns=monotonic_ns() - start
        )
        self.live = 0
        self.occupied = [0] * 4
        self.folds += 1
        if self.rescue:
            self.rescue.clear()
        if self.members:
            self.members.held.clear()
            self.members.release(self, workers)
        if self.fault == "forget-prefix" and self.folds == 1:
            self.release(0)
        time_left(self.end)

    def final_barrier(self, q):
        check(
            q["tasks"] == self.completed
            and self.stats["folded_tasks"] + self.live == self.completed,
            "incomplete distributed plan",
        )
        split(q)
        self.stats["final_window"] = self.live
        if self.folds:
            self.stats["prefix_root"] = self.root
