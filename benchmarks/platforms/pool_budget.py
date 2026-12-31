"""Optional single-writer pool reservations on a retained POSIX disk.

Reuse the query checkpoint's bounded, checksummed atomic replacement.
A single small head covers all queries. Never save SQL, object paths,
grants, tokens, task payloads or partials. The two checkpoint protocols
use different directories and identities.
"""

import json
import os
from threading import Lock

from r2_pages import MIB, check, digest, encode, hexword, integer

# Job + head + pending replacement. Even orphaned temporary files left
# by repeated process kills count against the quota in Attached.
DISK_LIMIT = MIB


class PoolBudget:
    """Mark under the admission lock, sync outside it before dispatch."""

    def __init__(self, disk, pool):
        self.disk = disk
        self.pid = os.getpid()
        self.failed = False
        self.writer = Lock()
        self.committed = self.sequence = 0
        self.slots = {ep: i for i, ep in enumerate(pool.channels)}
        scope = {k: pool.config[k] for k in ("origin", "workers")}
        contract = encode(
            {
                "format": "ZDB2" if pool.confirm_finished else "ZDB1",
                "scope": digest(encode(scope)),
                "width": pool.width,
                "bytes": pool.max_bytes,
                "live": pool.max_live,
                "calls": pool.max_calls,
                "gets": pool.max_gets,
                "rate": pool.rate,
            }
        )
        self.job = digest(contract)
        if disk.resume:
            check(disk.job == self.job, "pool configuration or limits changed")
            self.tag, raw = disk.get(self.job, "head")
            item = json.loads(raw)
            check(
                isinstance(item, dict)
                and set(item)
                == (
                    {"job", "calls", "gets", "bytes", "slots"}
                    | ({"tickets"} if pool.confirm_finished else set())
                )
                and item["job"] == self.job
                and encode(item) == raw,
                "invalid pool reservation",
            )
            pool.calls = integer(item["calls"], 0, pool.max_calls)
            pool.gets = integer(item["gets"], pool.calls, pool.max_gets)
            pool.bytes = integer(item["bytes"], pool.gets, pool.max_bytes)
            saved = item["slots"]
            check(type(saved) is list and len(saved) == pool.width, "wrong slot count")
            self.sizes = [integer(size, 0, pool.max_live) for size in saved]
            check(
                sum(bool(n) for n in self.sizes) <= pool.calls
                and sum(self.sizes) <= min(pool.max_live, pool.bytes),
                "invalid slot charges",
            )
            # Neither a crash nor elapsed local time confirms completion.
            # Charge reserved but unsent work too. No fresh rate burst.
            tickets = item.get("tickets", [None] * pool.width)
            check(type(tickets) is list and len(tickets) == pool.width, "wrong ticket count")
            for ep, n, ticket in zip(pool.channels, self.sizes, tickets, strict=True):
                if pool.confirm_finished and n:
                    check(hexword(ticket) not in pool.tickets.values(), "duplicate ticket")
                    pool.tickets[ep] = ticket
                else:
                    check(ticket is None, "no reservation for ticket")
                if n:
                    pool.held.add(ep)
                    pool.held_sizes[ep] = n
                    pool.idle.remove(ep)
            pool.live = pool.peak_bytes = pool.held_bytes = sum(self.sizes)
            pool.peak_slots = len(pool.held)
            pool.credit = 0
        else:
            self.sizes = [0] * pool.width
            self.tag = None
            disk.put(self.job, "job", contract)
            self.flush(pool, self.mark(pool, None, 0))

    def check_owner(self):
        check(
            not self.failed and self.pid == os.getpid() and self.disk.lock is not None,
            "pool ledger is closed or uncertain",
        )

    def mark(self, pool, ep, size):
        self.check_owner()
        try:
            if ep is not None:
                i = self.slots[ep]
                check(bool(size) != bool(self.sizes[i]), "invalid pool slot transition")
                self.sizes[i] = size
            raw = encode(
                {
                    "job": self.job,
                    "calls": pool.calls,
                    "gets": pool.gets,
                    "bytes": pool.bytes,
                    "slots": self.sizes,
                    **(
                        {
                            "tickets": [
                                pool.tickets[ep] if n else None
                                for ep, n in zip(pool.channels, self.sizes, strict=True)
                            ]
                        }
                        if pool.confirm_finished
                        else {}
                    ),
                }
            )
            self.sequence += 1
            self.head = raw
            return self.sequence
        except BaseException:
            self.failed = True
            raise

    def flush(self, pool, sequence):
        # A single writer can commit all callers that arrived during the
        # previous sync. No batching delay, background thread or queue.
        # An endpoint remains busy until its release has committed.
        with self.writer:
            with pool.ready:
                self.check_owner()
                if self.committed >= sequence:
                    return
                version, raw = self.sequence, self.head
            try:
                self.tag = self.disk.put(self.job, "head", raw, match=self.tag)
                self.committed = version
            except BaseException:
                # It is unclear which head reached disk. A new owner
                # must reopen the ledger before any further dispatch.
                with pool.ready:
                    self.failed = True
                    pool.ready.notify_all()
                raise
