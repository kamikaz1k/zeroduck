"""Optional recovery of one vanished reader at a clean wave boundary.

Only descriptors for the unmerged tail are retained, in the coordinator's
memory. Owners keep their normal sorted runs. Recreating a partition
replaces its source address and never adds another logical input.
"""

from time import monotonic_ns as clock

from r2_pages import MIB, check, encode
from route_wire import MAX_HELD, MAX_MAP

DESCRIPTORS = 8 * MIB


class Rescue:
    def __init__(self):
        self.clear()

    def clear(self):
        self.entries = []
        self.bytes = 0

    def fits(self, wave):
        return self.bytes + sum(len(t.payload) for t in wave.values()) <= DESCRIPTORS

    def remember(self, driver, slot, t, r):
        if slot in driver.members.owners or driver.members.lost:
            return
        self.bytes += len(t.payload)
        check(self.bytes <= DESCRIPTORS, "reader replay memory")
        self.entries.append((driver.live, slot, t, r["attempt"], (r["size"], r["sha"])))
        driver.stats["peak_retry_bytes"] = max(driver.stats["peak_retry_bytes"], self.bytes)

    def restore(self, driver, window):
        m = driver.members
        if m.pending_loss is None:
            return
        lost = m.pending_loss
        start = clock()
        check(
            not m.inflight and lost not in m.joined and lost not in m.owners,
            "unconfirmed reader loss",
        )
        for offset, slot, t, attempt, expected in self.entries:
            if slot != lost:
                continue
            check(offset < driver.live, "reader retry past committed boundary")
            pos = offset - driver.live
            old = [parts[pos] for parts in driver.outputs]
            check(
                all(
                    p["source"] == lost
                    and p["task"] == t.key
                    and p["attempt"] == attempt
                    and p["input"] == expected[1]
                    and "through" not in p
                    for p in old
                ),
                "wrong lost partition",
            )
            # Retry on the least occupied survivor. Fail closed if the
            # unmerged tail cannot fit. Never fetch all prior stages again.
            target = min(m.ready, key=lambda i: driver.occupied[i])
            check(
                driver.occupied[target] + MAX_MAP + driver.fan * (65536 + 48) <= MAX_HELD,
                "no recovery space",
            )
            retry = window.replace(t, attempt)
            m.pace(driver.end)
            m.reserve(t.size)
            ticket = m.lease(target, t.number, retry.attempt)
            r, pieces, ns = driver.map((t, retry.attempt, target))
            window.replaced(retry, encode(r), expected)
            m.finish(ticket, m.joined[target], t.size, ns)
            for parts, new, prior in zip(driver.outputs, pieces, old, strict=True):
                check(
                    new["source"] == target
                    and new["input"] == prior["input"]
                    and new["task"] == prior["task"]
                    and new["attempt"] == attempt + 1
                    and new["sha"] == prior["sha"]
                    and new["size"] == prior["size"],
                    "replayed partition changed",
                )
                parts[pos] = new
                driver.occupied[lost] -= prior["wire"]
                driver.occupied[target] += new["wire"]
            driver.stats.update(recreated_tasks=1, recreated_bytes=t.size, recreated_gets=t.gets)
            driver.stats["peak_map_wire"] = max(driver.stats["peak_map_wire"], *driver.occupied)
        check(
            not driver.occupied[lost]
            and not any(p["source"] == lost for parts in driver.outputs for p in parts),
            "lost partition still referenced",
        )
        self.clear()
        m.pending_loss = None
        driver.stats.update(recreate_ns=clock() - start)
