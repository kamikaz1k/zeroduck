"""A bounded local delivery adapter for a pinned stream of ZDS1 tasks.

The coordinator transfers opaque result bytes. Only the native gatherer
combines counts, computes a sum, applies LIMIT or renders a SQL answer.
"""

import json
import secrets
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import asdict, dataclass
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory, TemporaryFile
from time import monotonic_ns as clock

from native import LocalPlanner, LostWorker
from query import Options, rss
from r2_pages import MIB, Directory, check, chunks, digest, encode, hexword, integer
from runtime import Result, project, sql_text
from scatter_limits import VERSION, Pool
from worker import BLOCK, Task, execute, task


@dataclass
class Slot:
    task: Task
    attempt: int = 0
    receipt: dict | None = None


class Window:
    """Contiguous committed prefix plus a fixed number of unfinished tasks.

    Local query lifetime only. A coordinator crash discards the entire
    unpublished query. A future durable implementation must fence writers.
    """

    def __init__(self, folder, opts, pool):
        self.folder, self.opts, self.pool = folder, opts, pool
        self.slots = {}
        self.issued = self.accepted = self.retries = 0
        self.files = self.gets = self.size = 0
        self.charged_gets = self.charged_bytes = 0
        self.peak = self.exchange = self.descriptors = 0
        self.worker_peak = self.cpu = self.stage = 0
        self.scratch = self.runs = None

    def room(self):
        return len(self.slots) < 2 * self.pool.readers

    def issue(self, t):
        check(self.room() and t.number == self.issued + 1, "batch gap or window full")
        self.files += t.files
        self.gets += t.gets
        self.size += t.size
        self.issued += 1
        self.slots[t.number] = Slot(t)
        self.peak = max(self.peak, len(self.slots))

    def path(self, n, attempt):
        return self.folder / f"{n}-{attempt}.state"

    def lease(self, n):
        return self._lease(self.slots[n])

    def replace(self, t, attempt):
        """Charge a replacement for one accepted, still unmerged map.

        The caller retains the original task and receipt digest. Keep the
        replacement out of the ordered queue so it cannot be accepted again.
        """
        integer(t.number, 1, self.accepted)
        slot = Slot(t, integer(attempt, 1, self.pool.attempts))
        self._lease(slot)
        return slot

    def _lease(self, slot):
        check(slot.receipt is None and slot.attempt < self.pool.attempts, "attempts exhausted")
        t = slot.task
        # Reserve full transfer even for a worker that dies before its first read.
        self.charged_gets += t.gets
        self.charged_bytes += t.size
        check(
            self.charged_gets <= self.opts.reads and self.charged_bytes <= self.opts.data_mib * MIB,
            "attempt transfer budget",
        )
        self.descriptors += len(t.payload)
        self.retries += bool(slot.attempt)
        slot.attempt += 1
        return t.payload, t.key, slot.attempt, self.path(t.number, slot.attempt)

    def deliver(self, n, attempt, raw):
        # Delivery handles are authoritative. A result cannot name its own slot.
        integer(n, 1)
        integer(attempt, 1, self.pool.attempts)
        if 0 < n <= self.accepted:
            return False
        check(n in self.slots, "unknown task")
        s = self.slots[n]
        if 0 < attempt < s.attempt:
            return False
        check(0 < attempt == s.attempt, "unknown attempt")
        return self._deliver(s, raw)

    def replaced(self, slot, raw, expected):
        check(slot.receipt is None and slot.attempt > 1, "invalid replacement slot")
        self._deliver(slot, raw)
        r = slot.receipt
        check((r["size"], r["sha"]) == expected, "replacement changed accepted result")
        self._usage(r)

    def _deliver(self, s, raw):
        n, attempt = s.task.number, s.attempt
        check(type(raw) is bytes and 0 < len(raw) <= 4096, "missing or oversized receipt")
        r = json.loads(raw)
        check(
            encode(r) == raw
            and r["version"] == VERSION
            and r["key"] == s.task.key
            and integer(r["number"], 1) == n
            and integer(r["attempt"], 1) == attempt,
            "mixed task or snapshot",
        )
        if s.receipt is not None:
            # Re-execution may report different timing. Only the task-bound
            # body can affect the answer, and we keep the first receipt.
            check((s.receipt["size"], s.receipt["sha"]) == (r["size"], r["sha"]), "conflicting reply")
            return False
        size = integer(r["size"], 0, self.pool.partial_mib * MIB)
        check(self.exchange + size <= self.pool.exchange_mib * MIB, "exchange budget")
        hexword(r["sha"])
        check(
            integer(r["stats"]["consumed"]) == s.task.files and integer(r["usage"]["rc"]) == 0,
            "incomplete worker",
        )
        integer(r["stage"], 1, self.opts.stage_mib * MIB // self.pool.readers)
        for metric in ("rss_kib", "user_us", "system_us"):
            integer(r["usage"][metric])
        self.exchange += size
        s.receipt = r
        return True

    def flush(self, engine, proc):
        while (s := self.slots.get(self.accepted + 1)) and s.receipt is not None:
            r, n = s.receipt, s.task.number
            path = self.path(n, s.attempt)
            h = sha256()
            remaining = r["size"]
            with path.open("rb") as f:
                proc.send(engine.header(n, remaining))
                while remaining:
                    block = f.read(min(remaining, BLOCK))
                    check(block, "truncated partial")
                    h.update(block)
                    proc.send(block)
                    remaining -= len(block)
                check(not f.read(1) and h.hexdigest() == r["sha"], "partial integrity")
            # No final trailer (and therefore no answer) if a read, digest
            # or write fails. A partial sent before that point is speculative.
            path.unlink()
            self.accept(n)

    def accept(self,n):
        """Advance only in contiguous receipt order, after transport verification."""
        check(n==self.accepted+1 and n in self.slots,"unexpected committed task")
        r=self.slots[n].receipt
        check(r is not None,"missing worker receipt")
        self._usage(r)
        del self.slots[n]
        self.accepted = n

    def _usage(self, r):
        self.worker_peak = max(self.worker_peak, r["usage"]["rss_kib"])
        self.cpu += r["usage"]["user_us"] + r["usage"]["system_us"]
        if "peak_scratch" in r["stats"]:
            self.scratch = max(self.scratch or 0, r["stats"]["peak_scratch"])
            self.runs = (self.runs or 0) + r["stats"]["runs"]
        self.stage = max(self.stage, r["stage"])

    def close(self, expected, files, gets, size):
        check(self.accepted == self.issued == expected and not self.slots, "missing work")
        check((self.files, self.gets, self.size) == (files, gets, size), "plan coverage")
        return {
            "tasks": self.accepted,
            "retries": self.retries,
            "peak_tasks": self.peak,
            "request_bytes": self.descriptors,
            "partial_bytes": self.exchange,
            "charged_gets": self.charged_gets,
            "charged_bytes": self.charged_bytes,
            "worker_kib": self.worker_peak,
            "worker_cpu_us": self.cpu,
            "worker_scratch": self.scratch,
            "worker_runs": self.runs,
            "worker_stage": self.stage,
        }


def dispatch(tasks, window, engine, store, proc, worker):
    """Bound queued, executing AND finished-but-uncommitted work together."""
    pending = {}

    def submit(n):
        args = window.lease(n)
        future = workers.submit(worker, engine, store, *args)
        pending[future] = (n, args[2])

    with ThreadPoolExecutor(max_workers=window.pool.readers) as workers:
        try:
            exhausted = False
            while True:
                while window.room() and not exhausted:
                    item = next(tasks, None)
                    if item is None:
                        exhausted = True
                        break
                    window.issue(item)
                    submit(item.number)
                if not pending:
                    check(exhausted, "stopped before plan close")
                    return
                for future in wait(pending, return_when=FIRST_COMPLETED).done:
                    n, attempt = pending.pop(future)
                    try:
                        raw = future.result()
                    except LostWorker:
                        window.path(n, attempt).unlink(missing_ok=True)
                        submit(n)
                        continue
                    check(window.deliver(n, attempt, raw), "missing live reply")
                window.flush(engine, proc)
        finally:
            for f in pending:
                f.cancel()


DEFAULT_OPTIONS = Options()
DEFAULT_POOL = Pool()


def run(
    engine, store, ticket, sql, opts=DEFAULT_OPTIONS, pool=DEFAULT_POOL, output=None, *, worker=execute
):
    """No caller-visible output until the plan, workers, merge and spool all succeed."""
    if output is None:
        return _query(engine, store, ticket, sql, opts, pool, None, worker)
    with TemporaryFile() as spool:
        metrics = _query(engine, store, ticket, sql, opts, pool, spool, worker)
        check(spool.tell() == metrics["answer"]["bytes"], "wrong CSV length")
        spool.seek(0)
        check(file_digest(spool, "sha256").hexdigest() == metrics["answer"]["sha"], "CSV integrity")
        spool.seek(0)
        while raw := spool.read(BLOCK):
            check(output.write(raw) == len(raw), "short result write")
        return metrics


def _query(engine, store, ticket, sql, opts, pool, output, worker):
    start = clock()
    check(store.mode == ticket["mode"] == "disk", "local pin required")
    check(not opts.data_cache_mib and not opts.prefetch_files, "scatter uses task-local staging")
    directory = Directory(
        store,
        ticket,
        byte_limit=opts.index_mib * MIB,
        get_limit=opts.index_gets,
        cache=opts.cache_pages,
    )
    job = {
        "snapshot": digest(encode(ticket)),
        "query": secrets.token_hex(32),
        "image": engine.image,
        "sql": sql_text(sql),
        "groups": opts.groups,
        "scratch": opts.scratch_mib,
        "partial_limit": pool.partial_mib * MIB,
        "stage_limit": opts.stage_mib * MIB // pool.readers,
    }
    files = groups = count = 0
    previous = -1
    coverage = sha256()
    result = Result(output, opts.result_mib * MIB)
    with TemporaryDirectory(prefix="zd-gather-") as tmp, LocalPlanner(engine.binaries, sql) as z:
        work = Path(tmp)
        window = Window(work, opts, pool)
        z.bind(ticket["identity"], directory.meta, opts.data_mib * MIB, opts.reads)

        def tasks():
            nonlocal files, groups, count, previous
            selected = project(directory, z, scan=opts.scan, frame=opts.frame)
            for batch in chunks(selected, pool.batch_files):
                for i, obj, _, _, slots, _ in batch:
                    check(i > previous, "repeated or reversed occurrence")
                    previous = i
                    files += 1
                    groups += len(slots)
                    coverage.update(i.to_bytes(8, "little"))
                    coverage.update(bytes.fromhex(obj.sha))
                    coverage.update(sum(1 << j for j in slots).to_bytes(8, "little"))
                count += 1
                yield task(job, count, batch)
            z.finish()  # No plan seal on missing index pages or exhausted limits.

        proc, witness = engine.gather(sql, opts.groups, opts.scratch_mib, work)
        with proc:
            proc.send(witness)
            dispatch(tasks(), window, engine, store, proc, worker)
            metrics = window.close(count, files, z.gets, z.size)
            check(z.usage and (not opts.scan or files == directory.count), "plan not sealed")
            proc.send(engine.close(count))
            proc.end()
            result.receive(proc)
            stats = engine.stats(
                proc.complete("gather refused input or exhausted spill"),
                count,
                opts.groups,
                opts.scratch_mib,
            )
    return dict(
        engine=engine.name,
        image=engine.image,
        scan=opts.scan,
        pool=asdict(pool),
        key_budget=opts.groups,
        inventory=directory.count,
        files=files,
        groups=groups,
        plan_sha=coverage.hexdigest(),
        data_bytes=z.size,
        data_gets=z.gets,
        index_bytes=directory.size,
        index_gets=directory.gets,
        planner=z.usage,
        gather=proc.usage,
        stats=stats,
        answer=result.summary(),
        driver_kib=rss(),
        ns=clock() - start,
        **metrics,
    )
