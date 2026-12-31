"""Plan once against a pin, dispatch to isolated guests, and merge in ZeroLang.

The default request has no durable state. A coordinator can optionally
checkpoint a prefix on its attached disk. An older, explicit experiment
also supports a bucket-backed exchange. All modes use the same planner,
worker, attempt checks and private merge.
"""

from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from copy import copy
from dataclasses import asdict
from hashlib import file_digest, sha256
from pathlib import Path
from secrets import token_hex
from shutil import disk_usage
from tempfile import TemporaryDirectory, TemporaryFile
from threading import Lock
from time import monotonic_ns as clock

from cases import Case
from coordinator import Window
from duck_control import Duck
from envelope import unpack
from exchange_wire import DUCK_SHA
from fleet import WORK, disk
from journal import MAX_WAVE, Journal, document
from native import LocalPlanner, LostWorker, Partial, Zero, counted
from query import Options, rss
from r2_pages import MIB, Directory, check, chunks, digest, encode, hexword, integer
from runtime import DB, EMPTY, SHARED, Planner, Process, Result, project, sql_text
from scatter_limits import Pool
from worker import task


def pack_selected(selected, files, stage_limit, policy, stats):
    """Group whole occurrences in order without a manifest-sized queue.

    Range bytes and GETs are scheduling targets. An indivisible occurrence
    may exceed them and travels alone. A staging limit is a hard bound.
    """
    check(type(policy) is dict and set(policy) == {"mib", "gets"}, "packing targets")
    byte_cap = integer(policy["mib"], 1, 512) * MIB
    get_cap = integer(policy["gets"], 1, 512)
    integer(files, 1, 8)
    integer(stage_limit, 1)
    batch = []
    size = gets = staged = 0
    stats.update(max_bytes=0, max_gets=0, max_files=0, singles_over_target=0)
    for item in selected:
        _, obj, _, _, _, ranges = item
        stage = integer(obj.size, 1, stage_limit)
        n = integer(len(ranges), 1, 64)
        cost = sum(integer(b - a, 1) for a, b in ranges)
        if batch and (staged + stage > stage_limit or size + cost > byte_cap or gets + n > get_cap):
            yield batch
            batch = []
            size = gets = staged = 0
        batch.append(item)
        staged += stage
        size += cost
        gets += n
        stats["singles_over_target"] += int(cost > byte_cap or n > get_cap)
        stats["max_bytes"] = max(stats["max_bytes"], size)
        stats["max_gets"] = max(stats["max_gets"], gets)
        stats["max_files"] = max(stats["max_files"], len(batch))
        if len(batch) == files or size >= byte_cap or gets >= get_cap or staged == stage_limit:
            yield batch
            batch = []
            size = gets = staged = 0
    if batch:
        yield batch


def definition(
    pin,
    sql,
    *,
    readers=2,
    batch=4,
    attempts=3,
    scan=False,
    groups=8192,
    case=None,
    codec="raw",
    index_window=1,
):
    opts = Options(
        engine="duckdb" if case else "zero",
        groups=groups,
        scratch_mib=48,
        stage_mib=4096,
        index_window=index_window,
        scan=scan,
        result_mib=64,
    )
    pool = Pool(readers=readers, batch_files=batch, attempts=attempts, partial_mib=8)
    check(case is None or (isinstance(case, Case) and case.sql == sql), "wrong DuckDB control")
    return {
        "version": "ZDE1",
        "nonce": token_hex(32),
        "pin": pin,
        "sql": sql_text(sql),
        "options": asdict(opts),
        "codec": codec,
        "pool": asdict(pool),
        "case": [case.key, case.group, case.limit] if case else None,
        "image": DUCK_SHA if case else Partial.binary_sha,
        "coordinator": Zero.coordinator_files,
    }


class Installed:
    """Reuse verified programs only inside an immutable coordinator image."""

    def __init__(self, binaries, *, controls=False):
        self.binaries = Path(binaries).resolve(strict=True)
        self.zero = Zero(self.binaries)
        self.duck = None
        if controls:
            self.duck = Duck(self.binaries, self.binaries / "duckdb", None)
            check(self.duck.image == DUCK_SHA, "wrong benchmark executable")


def program(spec, opts, native_dir=None, installed=None):
    check(
        spec["version"] == "ZDE1" and spec["coordinator"] == Zero.coordinator_files, "job version"
    )
    check(spec.get("codec", "raw") in ("raw", "zlib1"), "unknown transfer encoding")
    hexword(spec["nonce"])
    sql = sql_text(spec["sql"])
    binaries = native_dir if native_dir is not None else SHARED
    zero = installed.zero if installed else Zero(binaries)
    args = ["bash", "/scripts/elastic/merge.sh", opts.engine]
    if opts.engine == "zero":
        check(spec["case"] is None and spec["image"] == zero.image, "worker version")
        return zero, args + [sql, str(opts.groups), str(opts.scratch_mib)], counted([EMPTY])
    case = Case(*spec["case"])
    check(
        opts.engine == "duckdb" and case.sql == sql and spec["image"] == DUCK_SHA,
        "unexpected control",
    )
    if installed:
        check(installed.duck is not None, "control disabled")
        duck = copy(installed.duck)
        duck.case = case
    else:
        duck = Duck(binaries, (native_dir or WORK) / "duckdb", case)
    check(duck.image == DUCK_SHA, "wrong DuckDB image")
    if native_dir is None:
        duck.db = DB
    return duck, args + duck.gather_args(sql, opts.scratch_mib), b""


def dispatch(
    store,
    fleet,
    journal,
    engine,
    spec,
    tasks,
    window,
    proc,
    pool,
    opts,
    hook,
    timeout,
    sizing=None,
    space=disk,
):
    replay = journal.replay() if journal else iter(())
    old_count = journal.head["accepted"] if journal else 0
    via_bucket = journal is not None and journal.store is store
    width = (
        journal.width if journal else min(getattr(fleet, "capacity", MAX_WAVE), 2 * pool.readers)
    )
    pipe_bytes = 0
    meter = Lock()
    restored = 0
    longest = 0
    launches = 0
    calls_ns = 0
    deliver_ns = 0
    codec = spec.get("codec", "raw")
    bodies = sha256()

    def check_part(item):
        t, r = item
        raw = journal.store.get(journal.job, "part", hexword(r["state"]))[1]
        check(digest(raw) == r["state"], "invalid result object")
        payload = unpack(raw, r, codec)
        dest = window.path(t.number, r["attempt"])
        with dest.open("xb") as out:
            check(out.write(payload) == r["size"], "short transfer")

    def deliver(t, attempt, fault, limit):
        begin = clock()
        if via_bucket:
            store.put(journal.job, "task", t.payload)

        def reply(raw, decoded):
            nonlocal pipe_bytes
            with meter:
                pipe_bytes += len(raw)
            if journal:
                journal.store.put(journal.job, "part", raw)
            else:
                # Temporary, bounded input for the merge. No recovery log.
                with window.path(t.number, attempt).open("xb") as out:
                    check(out.write(decoded) == len(decoded), "short transfer")

        receipt = fleet.call(
            store,
            journal.job if via_bucket else None,
            t,
            attempt,
            spec["case"],
            timeout=limit,
            fault=fault,
            codec=codec,
            reply=None if via_bucket else reply,
        )
        return receipt, clock() - begin

    def reserve(batch, retry=None):
        if journal:
            return journal.reserve(batch, retry=retry)
        return [
            window.lease(t.number)[2]
            if retry is None or t.number in retry
            else window.slots[t.number].attempt
            for t in batch
        ]

    with ThreadPoolExecutor(pool.readers) as workers:
        for batch in chunks(tasks, width):
            space()
            for t in batch:
                window.issue(t)
            previous = window.accepted < old_count
            if previous:
                rec = next(replay, None)
                check(rec and len(rec) == len(batch), "short replay")
                attempts = [r["attempt"] for r in rec]
                restored += len(batch)
            else:
                check(not journal or not journal.head["closed"], "new task after publication")
                attempts = reserve(batch)
                hook("reserved", journal)
                rec = [None] * len(batch)
                while True:
                    call_start = clock()
                    pending = [i for i, r in enumerate(rec) if r is None]
                    lanes, limit = pool.readers, timeout
                    if sizing is not None:
                        lanes, limit = sizing.reserve([batch[i] for i in pending], timeout)
                        fleet.limit(lanes)
                    times = []
                    sends = {}
                    launches += len(pending)
                    retry = set()
                    while pending or sends:
                        while pending and len(sends) < lanes:
                            i = pending.pop(0)
                            t = batch[i]
                            fault = hook("issue", journal, t.number, attempts[i])
                            sends[workers.submit(deliver, t, attempts[i], fault, limit)] = i
                        done, _ = wait(sends, return_when=FIRST_COMPLETED)
                        for f in done:
                            i = sends.pop(f)
                            try:
                                rec[i], ns = f.result()
                                times.append(ns)
                                longest = max(longest, ns)
                            except LostWorker:
                                if not journal:
                                    window.path(batch[i].number, attempts[i]).unlink(
                                        missing_ok=True
                                    )
                                retry.add(batch[i].number)
                    elapsed = clock() - call_start
                    calls_ns += elapsed
                    if sizing is not None:
                        sizing.settle(times, len(retry), elapsed)
                    if not retry:
                        break
                    attempts = reserve(batch, retry=retry)
            for t, a, r in zip(batch, attempts, rec, strict=True):
                window.slots[t.number].attempt = integer(a, 1, pool.attempts)
                check(window.deliver(t.number, a, encode(r)), "stale reply")
                bodies.update(r["size"].to_bytes(8, "little") + bytes.fromhex(r["sha"]))
            hook("receipts", journal)
            if journal:
                list(workers.map(check_part, zip(batch, rec, strict=True)))
            deliver_start = clock()
            window.flush(engine, proc)
            deliver_ns += clock() - deliver_start
            if journal and not previous:
                hook("before_checkpoint", journal)
                journal.checkpoint(rec)
                hook("checkpoint", journal)
    check(next(replay, None) is None and old_count == restored, "plan omitted committed tasks")
    return {
        "restored": restored,
        "launched": launches,
        "longest_ns": longest,
        "waves_ns": calls_ns,
        "feed_ns": deliver_ns,
        "pipe_body_bytes": pipe_bytes if not via_bucket else None,
        "partial_sha": bodies.hexdigest(),
    }


def execute_query(
    store,
    fleet,
    *,
    spec=None,
    resume=None,
    checkpoint=None,
    hook=lambda *args: None,
    timeout=180,
    output=None,
    scratch=WORK,
    sizing=None,
    native_dir=None,
    installed=None,
    exchange=None,
):
    if installed is not None:
        check(native_dir is None, "choose one coordinator installation")
        native_dir = installed.binaries
    if native_dir is None:
        disk()
    else:
        native_dir = Path(native_dir).resolve(strict=True)
        check(store.ranges_only, "native coordinator requires read-only objects")
    start = clock()
    check((spec is None) != (resume is None), "start or recover one job")
    check(
        store.ranges_only == (checkpoint is not store),
        "choose a read-only binding or explicitly enable R2 checkpoints",
    )
    mode = "r2" if checkpoint is store else "disk" if checkpoint is not None else "direct"
    if resume is not None:
        check(checkpoint is not None, "direct queries are not resumable")
        job = hexword(resume)
        spec = document(checkpoint.get(job, "job")[1])
        check(digest(encode(spec)) == job, "changed definition")
    else:
        job = digest(encode(spec))
    pin, sql = spec["pin"], spec["sql"]
    check(
        pin["mode"] == store.mode
        and pin["run"] == store.run
        and (store.mode == "R2" or (store.mode == "emulator" and store.ranges_only)),
        "wrong remote snapshot",
    )
    opts = Options(**spec["options"])
    pool = Pool(**spec["pool"])
    if sizing is not None:
        # A crash-safe cost ledger would have to be part of the journal.
        # Never reset a spend cap on takeover.
        check(
            checkpoint is None and store.ranges_only and not opts.scan,
            "sizing requires direct indexed reads",
        )
        sizing.begin(start, pool.readers)
    check(
        pool.readers <= fleet.width
        and (opts.engine == "zero" or fleet.controls)
        and pool.partial_mib <= 8
        and opts.scratch_mib <= 48
        and opts.result_mib <= 64
        and opts.index_window <= 6
        and not opts.prefetch_files
        and not opts.data_cache_mib,
        "worker profile",
    )
    engine, args, witness = program(spec, opts, native_dir, installed)

    def space():
        if native_dir is None:
            disk()
        else:
            # Check the actual backing volume each wave. The planner,
            # current wave and private final answer fit together.
            room = opts.scratch_mib + opts.result_mib + 16 * pool.partial_mib + 32
            check(disk_usage(scratch).free >= room * MIB, "coordinator scratch reserve")

    space()
    journal = Journal(checkpoint, job, opts, pool) if checkpoint is not None else None
    lifetime = {}
    if spec.get("persist_index"):
        check(mode == "disk" and store.account_index is None, "need exclusive disk accounting")
    if journal:
        if resume:
            journal.take()
        else:
            journal.start(spec)
        if spec.get("persist_index"):
            store.account_index, lifetime = checkpoint.index_budget(
                job, opts.index_gets, opts.index_mib * MIB
            )
    hook("started", journal)
    begin = clock()
    directory = Directory(
        store,
        pin,
        byte_limit=opts.index_mib * MIB,
        get_limit=opts.index_gets,
        cache=opts.cache_pages,
    )
    plan_ns = clock() - begin
    template = {
        "snapshot": digest(encode(pin)),
        "query": job,
        "image": engine.image,
        "sql": sql,
        "groups": opts.groups,
        "scratch": opts.scratch_mib,
        "partial_limit": pool.partial_mib * MIB,
        "stage_limit": opts.stage_mib * MIB // pool.readers,
    }
    files = groups = total = 0
    previous = -1
    coverage = sha256()
    packing = {}
    with (
        TemporaryDirectory(dir=scratch, prefix="merge-") as tmp,
        TemporaryFile(dir=scratch) as spool,
    ):
        result = Result(spool, opts.result_mib * MIB)
        planner = Planner(sql) if native_dir is None else LocalPlanner(native_dir, sql)
        with planner as z, ThreadPoolExecutor(opts.index_window) as pages:
            window = Window(Path(tmp), opts, pool)
            z.bind(pin["identity"], directory.meta, opts.data_mib * MIB, opts.reads)

            def batches():
                # Count elapsed selection time, not the sum of overlapping
                # GET durations. Never include worker waits between yields.
                nonlocal files, groups, total, previous, plan_ns
                begin = clock()
                selected = project(
                    directory,
                    z,
                    scan=opts.scan,
                    frame=opts.frame,
                    pool=pages,
                    index_window=opts.index_window,
                )
                if "packing" in spec:
                    check(mode == "direct" and not opts.scan, "packing needs direct indexed reads")
                    groups_to_send = pack_selected(
                        selected,
                        pool.batch_files,
                        template["stage_limit"],
                        spec["packing"],
                        packing,
                    )
                else:
                    groups_to_send = chunks(selected, pool.batch_files)
                for group in groups_to_send:
                    plan_ns += clock() - begin
                    for i, obj, _, _, slots, _ in group:
                        check(i > previous, "repeated or reversed occurrence")
                        files += 1
                        groups += len(slots)
                        previous = i
                        coverage.update(i.to_bytes(8, "little"))
                        coverage.update(bytes.fromhex(obj.sha))
                        coverage.update(sum(1 << j for j in slots).to_bytes(8, "little"))
                    total += 1
                    yield task(template, total, group)
                    begin = clock()
                z.finish()
                plan_ns += clock() - begin

            if exchange is not None:
                check(
                    native_dir is not None and mode=="direct" and sizing is None
                    and not opts.scan and pool.readers==fleet.width==4
                    and getattr(fleet,"allocation",None) is None,
                    "exchange requires a dedicated fixed four-worker direct pool",
                )
                details, stats, gather_usage = exchange.run(
                    store, fleet, spec, engine, batches(), window, z.key, result,
                    Path(tmp), timeout, space,
                )
                metrics = window.close(total,files,z.gets,z.size)
                check(z.usage,"unsealed plan")
                if getattr(exchange,"parts_only",False):
                    if packing:
                        metrics["packing"] = dict(**spec["packing"], **packing)
                    # Internal map barrier for S18. The task stream is sealed.
                    # This cannot return a CSV or a public answer receipt.
                    check(output is None and not spool.tell() and stats is None and gather_usage is None,
                          "unexpected output at map barrier")
                    return dict(inventory=directory.count,index_gets=directory.gets,
                                index_bytes=directory.size,index_peak=max(1,directory.pending_peak),
                                selection_ns=plan_ns,planner=z.usage,ns=clock()-start,
                                files=files,groups=groups,plan_sha=coverage.hexdigest(),
                                data_gets=z.gets,data_bytes=z.size,**metrics,**details)
            else:
                if native_dir is None:
                    merger = Process(args)
                else:
                    merger, witness = engine.gather(sql, opts.groups, opts.scratch_mib, Path(tmp))
                with merger as proc:
                    proc.send(witness)
                    details = dispatch(
                        store,
                        fleet,
                        journal,
                        engine,
                        spec,
                        batches(),
                        window,
                        proc,
                        pool,
                        opts,
                        hook,
                        timeout,
                        sizing,
                        space,
                    )
                    if journal:
                        h = journal.head
                        window.charged_gets, window.charged_bytes = h["reads"], h["data"]
                        window.retries, window.descriptors = h["retries"], h["descriptors"]
                    metrics = window.close(total, files, z.gets, z.size)
                    check(z.usage and (not opts.scan or files == directory.count), "unsealed plan")
                    gather_start = clock()
                    proc.send(engine.close(total))
                    proc.end()
                    result.receive(proc)
                    stats = engine.stats(
                        proc.complete("merge failed"), total, opts.groups, opts.scratch_mib
                    )
                    details["finish_ns"] = clock() - gather_start
                gather_usage = proc.usage
        answer = result.summary()
        check(spool.tell() == answer["bytes"], "CSV size")
        spool.seek(0)
        check(file_digest(spool, "sha256").hexdigest() == answer["sha"], "CSV hash")
        proof = {
            "tasks": total,
            "partial_bytes": window.exchange,
            "files": files,
            "groups": groups,
            "plan_sha": coverage.hexdigest(),
            "data_gets": z.gets,
            "data_bytes": z.size,
            "answer": answer,
        }
        hook("before_close", journal)
        if journal:
            journal.finish(proof)
        hook("closed", journal)
        traffic = store.stats()
        if mode != "r2":
            check(
                set(traffic) <= {"index", "data"}
                and all(x["put"] == x["tx"] == 0 for x in traffic.values()),
                "unexpected R2 write",
            )
        if output is not None:
            spool.seek(0)
            while raw := spool.read(65536):
                check(output.write(raw) == len(raw), "short CSV output")
        done = clock()
        if sizing is not None:
            details["sizing"] = sizing.report(done - start)
        return dict(
            engine=engine.name,
            worker=engine.image,
            scan=opts.scan,
            readers=pool.readers,
            batch=pool.batch_files,
            **({"packing": dict(**spec["packing"], **packing)} if packing else {}),
            epoch=journal.head["epoch"] if journal else 0,
            handoff=mode,
            local_io=checkpoint.stats() if mode == "disk" else {},
            **(
                {"index_charged": dict(gets=lifetime["calls"], bytes=lifetime["bytes"])}
                if lifetime
                else {}
            ),
            inventory=directory.count,
            index_gets=directory.gets,
            index_bytes=directory.size,
            index_window=opts.index_window,
            index_peak=max(1, directory.pending_peak),
            selection_ns=plan_ns,
            planner=z.usage,
            gather=gather_usage,
            stats=stats,
            driver_kib=rss(),
            ns=done - start,
            traffic=traffic,
            **details,
            **metrics,
            **{k: v for k, v in proof.items() if k not in metrics},
        )


def execute_logged(store, fleet, **kwargs):
    """Explicit legacy experiment. Persists every result in object storage."""
    return execute_query(store, fleet, checkpoint=store, **kwargs)
