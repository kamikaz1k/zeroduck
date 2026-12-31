"""Query-local membership for the dedicated TLS exchange.

An operator publishes ready processes, never task or object addresses. A
withdrawal closes admission. The process must stay reachable until released.
Only the coordinator thread changes membership. Worker threads use immutable
tickets, and the coordinator never reassigns a slot inside a wave.
"""

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import monotonic_ns as clock
from time import sleep

from r2_pages import MIB, check, encode, hexword, integer


class FileControl:
    """Private operator files. Replace the input atomically, keep status in tmpfs."""

    def __init__(self, source, status, link_mib_s=None):
        self.source, self.status = Path(source), Path(status)
        check(self.source.resolve() != self.status.resolve(), "separate capacity files")
        self.link_mib_s = link_mib_s
        self.published = None
        self.then = 0

    def __call__(self, signal):
        # Poll a small ready list at wave boundaries. Publish transitions at
        # once, rate limit unchanged samples. This file is never recovery state.
        state = [signal[k] for k in ("scope", "revision", "ready", "draining", "released")]
        now = clock()
        if state != self.published or now - self.then >= 250_000_000 or signal["phase"] == "closed":
            with NamedTemporaryFile(dir=self.status.parent, delete=False) as f:
                tmp = Path(f.name)
                try:
                    f.write(encode(signal))
                    f.close()
                    os.replace(tmp, self.status)
                finally:
                    tmp.unlink(missing_ok=True)
            self.then, self.published = now, state
        if signal["phase"] == "closed":
            return None
        with self.source.open("rb") as f:
            raw = f.read(4097)
        check(len(raw) <= 4096, "oversized capacity file")
        return json.loads(raw, object_pairs_hook=unique)


def unique(pairs):
    d = dict(pairs)
    check(len(d) == len(pairs), "duplicate membership field")
    return d


def snapshot(d):
    check(
        type(d) is dict and set(d) in ({"revision", "workers"}, {"revision", "workers", "lost"}),
        "capacity fields",
    )
    ready = d["workers"]
    check(type(ready) is dict and 1 <= len(ready) <= 4, "no available readers")
    check(set(ready) <= set("0123"), "unknown reader")
    workers = {int(k): hexword(v, 16) for k, v in ready.items()}
    check(len(set(workers.values())) == len(workers), "duplicate process")
    lost = d.get("lost", {})
    check(
        type(lost) is dict and len(lost) <= 1 and set(lost) <= set("0123") - set(ready),
        "declare at most one absent process",
    )
    return integer(d["revision"], 1), workers, {int(k): hexword(v, 16) for k, v in lost.items()}


class Membership:
    def __init__(self, control, fan, scope, stats):
        self.control = control
        self.owners = set(range(fan))
        self.scope = scope
        self.stats = stats
        self.revision = 0
        self.desired = {}
        self.joined = {}
        self.draining = {}
        self.released = {}
        self.reported = {}
        self.lost = {}
        self.pending_loss = None
        self.inflight = {}
        self.held = set()
        self.start = self.tick = clock()
        self.data_bytes = self.busy_ns = self.slot_ns = 0
        self.sequence = 0
        rate = getattr(control, "link_mib_s", None)
        self.rate = integer(rate, 1, 1_000_000) * MIB if rate is not None else None
        self.free = 0

    def pace(self, end):
        # One allowance per query across all slots and both inputs. Each
        # wave can burst once. Never bank idle time for a later scale-up.
        if self.rate:
            wait = self.free - clock()
            if wait > 0:
                if self.free >= end * 10**9:
                    raise TimeoutError("shared read rate would exceed deadline")
                start = clock()
                sleep(wait / 10**9)
                self.stats.update(rate_wait_ns=clock() - start)

    def reserve(self, size):
        if self.rate:
            self.stats.update(scheduled_bytes=size)
            self.stats["peak_wave_bytes"] = max(self.stats["peak_wave_bytes"], size)
            self.free = max(self.free, clock()) + (size * 10**9 + self.rate - 1) // self.rate

    @property
    def ready(self):
        return sorted(self.joined.keys() - self.draining.keys())

    def source_ids(self):
        return [self.joined.get(i) for i in range(4)]

    def accrue(self, now, *, joining=0):
        # A request for more capacity is not an admission. Until every
        # JOIN succeeds, only the existing readers own slots.
        self.slot_ns += (len(self.joined) - joining) * (now - self.tick)
        self.tick = now

    def dispatching(self, since):
        # A readiness callback or a JOIN can block after the queued
        # sample. Measure the age again at actual assignment.
        self.stats["max_wait_ns"] = max(self.stats["max_wait_ns"], clock() - since)

    def observe(self, phase, driver, queued=0, since=None):
        now = clock()
        self.accrue(now)
        age = now - since if since else 0
        self.stats["max_wait_ns"] = max(self.stats["max_wait_ns"], age)
        self.stats["max_queue"] = max(self.stats["max_queue"], queued)
        ratio = None
        if self.rate:
            ratio = self.data_bytes * 10**12 // (self.rate * max(now - self.start, 1))
        signal = dict(
            scope=self.scope,
            phase=phase,
            revision=self.revision,
            round=driver.folds,
            completed=driver.completed,
            runnable=queued,
            oldest_ns=age,
            max_wait_ns=self.stats["max_wait_ns"],
            max_runnable=self.stats["max_queue"],
            ready=self.ready,
            inflight=sorted(self.inflight),
            held=sorted(self.held),
            draining=sorted(self.draining),
            owners=sorted(self.owners),
            released={str(i): v for i, v in self.released.items()},
            read_bytes=self.data_bytes,
            elapsed_ns=now - self.start,
            link_permille=ratio,
        )
        reply = self.control(signal)
        if phase == "closed":
            self.stats.update(slot_ns=self.slot_ns, map_busy_ns=self.busy_ns)
            return
        rev, wanted, lost = snapshot(reply)
        check(
            rev > self.revision
            or (rev == self.revision and wanted == self.desired and lost == self.reported),
            "stale or conflicting capacity revision",
        )
        if lost and lost != self.lost:
            slot, instance = next(iter(lost.items()))
            check(
                getattr(driver, "rescue", None)
                and phase in ("queued", "sealing")
                and not self.lost
                and not self.inflight
                and slot not in self.owners
                and self.joined.get(slot) == instance,
                "cannot replay this process loss",
            )
            self.lost = lost
            self.pending_loss = slot
            self.held.discard(slot)
            self.draining.pop(slot, None)
            self.accrue(clock())
            del self.joined[slot]
            self.stats.update(lost_readers=1)
        self.reported = lost
        if not self.revision:
            check(self.owners <= wanted.keys(), "start all pinned reducers")
        for slot, instance in wanted.items():
            check(slot not in self.draining, "retirement in progress")
            check(self.joined.get(slot, instance) == instance, "live slot replaced")
            check(
                instance not in self.released.values() and instance not in self.lost.values(),
                "retired process returned",
            )
        for slot in self.joined.keys() - wanted.keys():
            if slot not in self.draining:
                self.draining[slot] = now
                self.stats.update(
                    withdrawn=1,
                    held_on_withdrawal=int(slot in self.held),
                    active_on_withdrawal=int(slot in self.inflight),
                )
        self.revision, self.desired = rev, wanted

    def admit(self, driver, workers):
        # A late reader joins the current round empty. No prefix moves.
        add = sorted(self.desired.keys() - self.joined.keys())
        if add:
            check(not self.inflight, "joining during a wave")
            self.joined.update({i: self.desired[i] for i in add})
            list(workers.map(driver.join, add))
            self.accrue(clock(), joining=len(add))
            self.stats.update(admissions=len(add))
        self.stats["peak_readers"] = max(self.stats["peak_readers"], len(self.ready))
        self.stats["peak_resident"] = max(self.stats["peak_resident"], len(self.joined))
        check(bool(self.ready), "no admitted readers")

    def lease(self, slot, number, attempt):
        check(slot in self.ready and slot not in self.inflight, "unavailable reader")
        self.sequence += 1
        ticket = (slot, self.joined[slot], self.sequence, number, attempt)
        self.inflight[slot] = ticket
        return ticket

    def finish(self, ticket, instance, n=0, elapsed=0):
        slot = ticket[0]
        check(
            ticket == self.inflight.get(slot) and instance == ticket[1] == self.joined[slot],
            "stale reader reply",
        )
        del self.inflight[slot]
        self.held.add(slot)
        self.data_bytes += n
        self.busy_ns += elapsed
        self.stats.update({f"slot_{slot}_maps": 1})

    def release(self, driver, workers, *, final=False):
        check(not self.inflight or final, "active readers")
        # At a barrier every owner has acknowledged coverage and every source
        # has advanced. The owners themselves remain until the final merge.
        slots = sorted(self.joined if final else self.draining.keys() - self.owners - self.held)
        if slots:
            list(workers.map(driver.release, slots))
            now = clock()
            self.accrue(now)
            for i in slots:
                self.released[i] = self.joined.pop(i)
                if i in self.draining:
                    wait = now - self.draining.pop(i)
                    self.stats.update(drained=1)
                    self.stats["max_drain_ns"] = max(self.stats["max_drain_ns"], wait)
        if final:
            self.held.clear()
            self.inflight.clear()
            self.observe("closed", driver)
        elif slots:
            self.observe("released", driver)
