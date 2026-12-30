"""A bounded durable prefix with one conditional head per opt-in query.

A wave of tasks is admitted in one head update. A completed wave links
an immutable page of receipts in the next update. An earlier owner can
still upload orphans but cannot advance or seal the job after takeover.
"""

import json
from secrets import token_hex
from tempfile import TemporaryFile

from r2_pages import MIB, check, digest, encode, hexword, integer

LOG_LIMIT = 32 * MIB
MAX_WAVE = 8


def document(raw):
    obj = json.loads(raw)
    check(type(obj) is dict and encode(obj) == raw, "invalid control object")
    return obj


class Journal:
    def __init__(self, store, job, opt, pool):
        self.store = store
        self.job = hexword(job)
        self.opts = opt
        self.pool = pool
        self.width = min(MAX_WAVE, 2 * pool.readers)
        self.head = self.tag = None
        self.owner = token_hex(16)

    def start(self, spec):
        check(digest(encode(spec)) == self.job, "wrong job")
        self.store.put(self.job, "job", encode(spec))
        self.save(
            {
                "job": self.job,
                "owner": self.owner,
                "epoch": 1,
                "accepted": 0,
                "tip": None,
                "active": [],
                "reads": 0,
                "data": 0,
                "descriptors": 0,
                "retries": 0,
                "parts": 0,
                "log": 0,
                "closed": None,
            }
        )

    def validate(self, h):
        check(
            set(h)
            == {
                "job",
                "owner",
                "epoch",
                "accepted",
                "tip",
                "active",
                "reads",
                "data",
                "descriptors",
                "retries",
                "parts",
                "log",
                "closed",
            },
            "head schema",
        )
        check(h["job"] == self.job, "mixed job")
        hexword(h["owner"], 32)
        integer(h["epoch"], 1)
        n = integer(h["accepted"], 0, self.opts.reads)
        if n:
            hexword(h["tip"])
        else:
            check(h["tip"] is None, "nonempty log")
        check(type(h["active"]) is list and len(h["active"]) <= self.width, "unbounded admission")
        for key, a in h["active"]:
            hexword(key)
            integer(a, 1, self.pool.attempts)
        check(len({k for k, _ in h["active"]}) == len(h["active"]), "duplicate active task")
        integer(h["reads"], n + len(h["active"]), self.opts.reads)
        integer(h["data"], 0, self.opts.data_mib * MIB)
        integer(h["descriptors"], 0, self.opts.reads * 1000000)
        integer(h["retries"], 0, self.opts.reads)
        integer(h["parts"], 0, self.pool.exchange_mib * MIB)
        integer(h["log"], 0, LOG_LIMIT)
        admitted = n + len(h["active"]) + h["retries"]
        check(h["reads"] >= admitted and h["descriptors"] >= admitted, "unaccounted admission")
        check(h["retries"] >= sum(a - 1 for _, a in h["active"]), "unaccounted attempt")
        check((n > 0) == (h["log"] > 0) and (n > 0 or h["parts"] == 0), "unaccounted prefix")
        if h["closed"] is not None:
            check(not h["active"], "unfinished seal")
            hexword(h["closed"])

    def take(self):
        self.tag, raw = self.store.get(self.job, "head")
        h = document(raw)
        self.validate(h)
        if h["closed"] is not None:
            self.head = h
        else:
            self.save(dict(h, owner=self.owner, epoch=h["epoch"] + 1))

    def save(self, h):
        self.validate(h)
        check(h["owner"] == self.owner and not (self.head and self.head["closed"]), "inactive owner")
        tag = self.store.put(self.job, "head", encode(h), match=self.tag)
        self.head, self.tag = h, tag

    def reserve(self, tasks, *, retry=None):
        h = self.head
        slots = h["active"]
        check(0 < len(tasks) <= self.width and not h["closed"], "bad allocation")
        if slots:
            check([s[0] for s in slots] == [t.key for t in tasks], "changes to uncommitted tasks")
        else:
            check(retry is None, "no task to retry")
        if retry is not None:
            check(retry and set(retry) <= {t.number for t in tasks}, "unknown retry")
        now = dict(h, active=[])
        for i, t in enumerate(tasks):
            check(t.number == h["accepted"] + i + 1, "task gap")
            a = slots[i][1] if slots else 0
            if retry is None or t.number in retry:
                now["reads"] += t.gets
                now["data"] += t.size
                now["descriptors"] += len(t.payload)
                now["retries"] += int(a > 0)
                a += 1
            now["active"].append([t.key, integer(a, 1, self.pool.attempts)])
        self.save(now)
        return [a for _, a in now["active"]]

    def checkpoint(self, receipts):
        h = self.head
        check(receipts and len(receipts) == len(h["active"]), "incomplete wave")
        for i, r in enumerate(receipts):
            check(
                [r["key"], r["attempt"]] == h["active"][i] and r["number"] == h["accepted"] + i + 1,
                "stale or unordered receipt",
            )
        page = encode({"job": self.job, "prev": h["tip"], "start": h["accepted"] + 1, "receipts": receipts})
        next_head = dict(
            h,
            accepted=h["accepted"] + len(receipts),
            active=[],
            tip=digest(page),
            log=h["log"] + len(page) + 4,
            parts=h["parts"] + sum(r["size"] for r in receipts),
        )
        self.validate(next_head)
        self.store.put(self.job, "page", page)
        self.save(next_head)

    def replay(self):
        """Read backward, then visit in plan order from a bounded disk stack."""
        # A generator starts on its first next(). Freeze the exact prefix
        # now, before this owner appends new checkpoints to the same job.
        return self._walk(self.head)

    def _walk(self, head):
        remaining = head["accepted"]
        key = head["tip"]
        parts = 0
        with TemporaryFile() as stack:
            while remaining:
                raw = self.store.get(self.job, "page", key)[1]
                check(digest(raw) == key, "checkpoint digest")
                page = document(raw)
                rec = page["receipts"]
                check(
                    page["job"] == self.job
                    and type(rec) is list
                    and 0 < len(rec) <= self.width
                    and page["start"] + len(rec) == remaining + 1,
                    "broken checkpoint chain",
                )
                remaining -= len(rec)
                key = page["prev"]
                check(stack.tell() + len(raw) + 4 <= head["log"], "oversized replay")
                stack.write(raw)
                stack.write(len(raw).to_bytes(4, "little"))
                parts += sum(integer(r["size"], 0, self.pool.partial_mib * MIB) for r in rec)
            pos = stack.tell()
            check(key is None and pos == head["log"] and parts == head["parts"], "incomplete log")
            while pos:
                stack.seek(pos - 4)
                n = int.from_bytes(stack.read(4), "little")
                integer(n, 1, min(65536, pos - 4))
                pos -= n + 4
                stack.seek(pos)
                raw = stack.read(n)
                # Also verify the local stack on the forward pass.
                page = document(raw)
                check(page["prev"] == key and page["job"] == self.job, "damaged replay")
                key = digest(raw)
                yield page["receipts"]
            check(key == head["tip"], "changed replay stack")

    def finish(self, proof):
        h = self.head
        check(
            not h["active"] and h["accepted"] == proof["tasks"] and h["parts"] == proof["partial_bytes"],
            "incomplete plan",
        )
        stamp = digest(encode({"job": self.job, "tip": h["tip"], "proof": proof}))
        if h["closed"] is None:
            self.save(dict(h, closed=stamp))
        else:
            check(stamp == h["closed"], "different result on closed replay")
