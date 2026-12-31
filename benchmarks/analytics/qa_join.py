"""One local scan stream across two immutable pins. No row values or SQL parsed here."""

from __future__ import annotations

import struct
from collections import Counter
from time import monotonic, monotonic_ns

from qa_index import Catalog, Selector, projected_tasks, spans
from qa_native import Stream, bind, remaining, verify
from qa_wire import PROBE, frame, join_header, routing
from qa_worker import read_groups
from r2_pages import MIB, check, digest, integer


def join(
    root,
    store,
    pin,
    lookup_pin,
    sql,
    budget,
    *,
    lookup_mib=64,
    folder=None,
    no_index=False,
):
    """The build fits once or fails. Both inputs share one read allowance and deadline."""
    start = monotonic_ns()
    grant = budget.reserve(1)
    deadline = monotonic() + budget.seconds
    check(
        store.mode == "disk" and type(no_index) is bool,
        "local join needs immutable objects",
    )
    capacity = integer(lookup_mib, 1, 64) * MIB
    image = verify(root)
    probe = Catalog(
        store, pin, byte_limit=budget.index_mib * MIB, get_limit=budget.index_gets
    )
    check(probe.calls and probe.left, "no index budget for lookup pin")
    build = Catalog(store, lookup_pin, byte_limit=probe.left, get_limit=probe.calls)
    header = join_header(probe.definition, build.definition, probe.field)
    plan = bind(root, header, sql, deadline)
    ids, keys = routing(plan)
    split, left, right = struct.unpack_from("<QII", plan, 8112)
    n = len(probe.definition[1])
    check(
        split in (n, n + 256) and left in ids and right in ids and left <= n < right,
        "expected a two-table equijoin",
    )
    bind_ns = monotonic_ns() - start
    total = Counter()

    def pump(directory, offset, columns, postings):
        # All reads for a task are reserved before the first range is opened.
        before = monotonic_ns()
        stats = Counter()

        def fetch(obj, a, b, _):
            remaining(deadline)
            return store.span(obj, a, b, "data")

        fields = [i - offset for i in columns]
        for task in projected_tasks(directory, selector, fields, postings, stats):
            remaining(deadline)
            reads = spans(task, fields)
            amount = sum(b - a for _, a, b in reads)
            check(
                total["data_bytes"] + amount <= budget.data_mib * MIB
                and total["data_gets"] + len(reads) <= budget.data_gets,
                "join data read budget",
            )
            stats.update(tasks=1, data_bytes=amount, data_gets=len(reads))
            total.update(data_bytes=amount, data_gets=len(reads))
            # Parquet ordinals are local to a table. Native ids are global.
            for _, rows, chunks in read_groups(task, columns, reads, fetch):
                scan.send(frame(rows, chunks))
        return dict(
            stats,
            columns=fields,
            index_gets=directory.gets,
            index_bytes=directory.size,
            source_rows=directory.meta["rows"],
            source_bytes=directory.meta["size"],
            source_groups=directory.meta["groups"],
            source=directory.meta["source"],
            feed_ns=monotonic_ns() - before,
        )

    with (
        Selector(root, deadline) as selector,
        Stream(
            root,
            plan,
            1,
            capacity=budget.groups,
            scratch=grant["worker_scratch"],
            output=budget.partial_mib * MIB,
            folder=folder,
            deadline=deadline,
            lookup=capacity,
        ) as scan,
    ):
        lookup = pump(build, n, [i for i in ids if i > n], [])
        # Give the probe only what remains after both roots and the entire build.
        probe.left, probe.calls = build.left, build.calls
        scan.send(PROBE)
        primary = pump(probe, 0, [i for i in ids if i <= n], [] if no_index else keys)
        partial = scan.finish()
    with Stream(
        root,
        plan,
        2,
        capacity=budget.groups,
        scratch=grant["merge_scratch"],
        output=budget.output_mib * MIB,
        folder=folder,
        deadline=deadline,
    ) as merger:
        merger.partial(partial)
        data = merger.finish()
    remaining(deadline)
    return data, dict(
        total,
        elapsed_ns=monotonic_ns() - start,
        bind_ns=bind_ns,
        plan=digest(plan),
        image=image,
        index_gets=build.gets + probe.gets,
        index_bytes=build.size + probe.size,
        key_count=len(keys),
        pruned=bool(keys and not no_index),
        probe=primary,
        build=lookup,
        lookup_capacity=capacity,
        lookup_heads=4 * MIB,
        reservation=grant,
        partial_bytes=len(partial),
        worker_spill=scan.spill,
        merge_spill=merger.spill,
        output_bytes=len(data),
        answer=digest(data),
    )
