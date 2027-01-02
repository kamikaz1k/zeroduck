"""One local scan stream across two immutable pins. No row values or SQL parsed here."""

from __future__ import annotations

import struct
from collections import Counter
from time import monotonic, monotonic_ns

from qa_index import Catalog, Selector, projected_tasks, spans, stream_single
from qa_native import LookupFull, Stream, bind, remaining, verify
from qa_wire import NAME_BYTES, frame, join_header, pooled_bytes, routing
from qa_worker import read_groups, send_single
from r2_pages import MIB, check, digest, integer


def join(
    root,
    store,
    pin,
    lookup_pin,
    sql,
    budget,
    *,
    lookup_mib=None,
    folder=None,
    no_index=False,
    result=None,
):
    """Try one build. Only a pre-probe overflow can split a build range.

    All attempts share the original read allowances, one scan slot, one
    merger and one deadline. Explicit single-build caps remain hard limits.
    """
    start = monotonic_ns()
    grant = budget.reserve(1, local=True)
    deadline = monotonic() + budget.seconds
    check(
        store.mode == "disk" and type(no_index) is bool,
        "local join needs immutable objects",
    )
    capacity = integer(64 if lookup_mib is None else lookup_mib, 1, 64) * MIB
    image = verify(root)
    probe = Catalog(
        store, pin, byte_limit=budget.index_mib * MIB, get_limit=budget.index_gets
    )
    check(probe.calls and probe.left, "no index budget for lookup pin")
    build = Catalog(store, lookup_pin, byte_limit=probe.left, get_limit=probe.calls)

    def activate(directory):
        directory.left = budget.index_mib * MIB - build.size - probe.size
        directory.calls = budget.index_gets - build.gets - probe.gets

    compact = (probe.width + build.width > 62 or probe.header is None or build.header is None
               or pooled_bytes(probe.header) + pooled_bytes(build.header) > NAME_BYTES)
    for directory in (probe, build):
        activate(directory)
        directory.project(root, sql, deadline, compact=compact)
    header = join_header(probe.definition, build.definition, probe.field)
    plan = bind(root, header, sql, deadline)
    ids, keys = routing(plan)
    split, left, right = struct.unpack_from("<QII", plan, 8112)
    n = len(probe.definition[1])
    check(
        split in (n, n + (1 << 16)) and left in ids and right in ids and left <= n < right,
        "expected a two-table equijoin",
    )
    bind_ns = monotonic_ns() - start
    total = Counter()

    def pump(directory, offset, columns, postings, reads_so_far, subset=None):
        # All reads for a task are reserved before the first range is opened.
        activate(directory)
        before = monotonic_ns()
        stats = Counter()

        def fetch(obj, a, b, _):
            remaining(deadline)
            reads_so_far.update(data_bytes=b - a, data_gets=1)
            total.update(data_bytes=b - a, data_gets=1)
            return store.span(obj, a, b, "data")

        fields = [i - offset for i in columns]
        cursor = selected = 0
        for task in projected_tasks(directory, selector, fields, postings, stats):
            remaining(deadline)
            windows = {}
            if subset is not None:
                lo, hi = subset
                parts = []
                for j, chunks in task[4]:
                    rows = task[3][j]
                    a, b = max(lo - cursor, 0), min(hi - cursor, rows)
                    if a < b:
                        parts.append((j, chunks))
                        selected += b - a
                        if a or b < rows:
                            windows[j] = (a, b)
                    cursor += rows
                if not parts:
                    continue
                task = [*task[:4], parts]
            reads = spans(task, fields, directory.definition[1])
            amount = sum(b - a for _, a, b in reads)
            check(
                total["data_bytes"] + amount <= budget.data_mib * MIB
                and total["data_gets"] + len(reads) <= budget.data_gets,
                "join data read budget",
            )
            reads_so_far.update(tasks=1)
            # Parquet ordinals are local to a table. Native ids are global.
            if stream_single(task):
                check(not windows, "partial window of a single row")
                send_single(scan, task, columns, reads, fetch, lambda: remaining(deadline))
            else:
                for j, rows, chunks in read_groups(task, columns, reads, fetch):
                    scan.send(frame(rows, chunks, window=windows.get(j)))
            if subset is not None and cursor >= subset[1]:
                break
        if subset is not None:
            check(selected == subset[1] - subset[0], "incomplete build window")
        reads_so_far.update(feed_ns=monotonic_ns() - before)
        return stats

    def describe(directory, fields, reads):
        return dict(
            reads,
            columns=[directory.mapping[i - 1] for i in fields],
            index_gets=directory.gets,
            index_bytes=directory.size,
            source_rows=directory.meta["rows"],
            source_bytes=directory.meta["size"],
            source_groups=directory.meta["groups"],
            source=directory.meta["source"],
        )

    frames = peak = 0

    def handoff(data):
        nonlocal frames, peak
        merger.partial(data)
        frames += 1
        peak = max(peak, len(data))

    builds, probes = Counter(), Counter()
    left_fields, right_fields = [i for i in ids if i <= n], [i for i in ids if i > n]
    pending = [(0, build.meta["rows"])]
    covered = passes = retried = spill = labels = produced = 0
    with (
        Selector(root, deadline) as selector,
        Stream(
            root, plan, 2, capacity=budget.groups, scratch=grant["merge_scratch"],
            output=budget.output_limit(grant, result), folder=folder, deadline=deadline, result=result,
        ) as merger,
    ):
        while pending:
            lo, hi = pending.pop()
            check(lo == covered, "overlapping or skipped join partition")
            before = frames
            try:
                with Stream(
                    root, plan, 1, capacity=budget.groups, scratch=grant["worker_scratch"],
                    output=budget.partial_mib * MIB if budget.partial_mib is not None else 1 << 60,
                    emit=handoff, folder=folder, deadline=deadline, lookup=capacity,
                ) as scan:
                    pump(build, n, right_fields, [], builds, (lo, hi))
                    scan.begin_probe()
                    stats = pump(probe, 0, left_fields, [] if no_index else keys, probes)
                    scan.finish()
            except LookupFull:
                if lookup_mib is not None or hi - lo == 1 or frames != before:
                    raise
                # Split physical rows, never hash values. Even one enormous
                # duplicate key can be divided without dropping a match.
                mid = (lo + hi) // 2
                pending.extend([(mid, hi), (lo, mid)])
                retried += 1
                continue
            covered = hi
            passes += 1
            spill += scan.spill
            labels += scan.label_spill
            produced += scan.produced
            probes.update(stats)
        check(covered == build.meta["rows"], "incomplete join build")
        builds.update(rows=covered, groups=build.meta["groups"], files=build.files)
        data = merger.finish()
    remaining(deadline)
    receipt = dict(
        total,
        elapsed_ns=monotonic_ns() - start,
        bind_ns=bind_ns,
        plan=digest(plan),
        image=image,
        index_gets=build.gets + probe.gets,
        index_bytes=build.size + probe.size,
        key_count=len(keys),
        pruned=bool(keys and not no_index and not probe.scan_all),
        index_fallback=probe.meta.get("scan_all"),
        probe=describe(probe, left_fields, probes),
        build=describe(build, [i - n for i in right_fields], builds),
        lookup_passes=passes,
        lookup_retries=retried,
        lookup_capacity=capacity,
        lookup_heads=4 * MIB,
        group_slots=merger.capacity,
        reservation=grant,
        partial_bytes=produced,
        partial_frames=frames,
        peak_frame=peak,
        worker_spill=spill,
        worker_label_spill=labels,
        merge_spill=merger.spill,
        merge_label_spill=merger.label_spill,
        rank_spill=merger.rank_spill,
        output_bytes=len(data),
        answer=digest(data),
    )
    if result is not None:
        receipt.update(result.seal(merger.spill))
    return data, receipt
