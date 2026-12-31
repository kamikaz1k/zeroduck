"""Bound the peer manifest, not the query length.

Each sorted run is a native grouped-count body. Together they cover a
gap-free prefix in disjoint intervals [first, through] on one side of this session, before ranking
or joining. Only the exact acknowledged result can replace that interval.
"""

from io import BytesIO
from contextlib import ExitStack
from peer_spill import LocalRun, run_limit, scratch_mib

from r2_pages import check, digest, encode, hexword, integer
from relation_ops import ORDERED_SHA, UNIQUE, Shape, duck_owner, ordered
from route_wire import (
    MAX_OWNER,
    MAX_PIECES,
    MAX_RUNS,
    MAX_WINDOW,
    seal,
    validate_piece,
    validate_sizes,
)
from runtime import Result
from scatter_limits import MAX_ATTEMPTS

PREFIX = {
    "first",
    "through",
    "owner",
    "side",
    "source",
    "request",
    "size",
    "sha",
    "wire",
    "hash",
}


def validate_prefix(p, owner, side, *, request=None, cap=MAX_OWNER):
    check(type(p) is dict and set(p) == PREFIX, "bad prefix fields")
    check(
        integer(p["owner"], 0, 3) == owner and integer(p["side"], 0, 1) == side,
        "misdirected prefix",
    )
    integer(p["source"], 0, 3)
    integer(p["first"], 1, integer(p["through"], 1))
    hexword(p["request"])
    if request is not None:
        check(p["request"] == request, "stale prefix")
    validate_sizes(p, cap)
    return p


def split(q):
    """Validate each physical input independently, including empty partitions."""
    plan = q["plan"]
    cap = run_limit(plan)
    relation = "relation" in plan
    owner = integer(q["owner"], 0, plan["fan"] - 1)
    integer(q["attempt"], 1, MAX_ATTEMPTS)
    parts = q["parts"]
    tasks = integer(q["tasks"])
    check(type(parts) is list and len(parts) <= MAX_PIECES, "manifest limit")
    if relation:
        shape = Shape.decode(plan)
        counts = q["counts"]
        check(
            type(counts) is list
            and len(counts) == len(shape.sources)
            and sum(integer(n) for n in counts) == tasks,
            "incomplete input partitions",
        )
    else:
        check("counts" not in q, "unexpected second stream")
        counts = [tasks]
    pos = 0
    unique = set()
    sides = []
    prefix_bytes = 0
    for side, count in enumerate(counts):
        start = pos
        through = 0
        prev = 64
        while through < count and pos < len(parts) and "through" in parts[pos]:
            p = validate_prefix(parts[pos], owner, side, cap=cap)
            if "disk" in plan:
                check(
                    p["size"] == p["wire"] and p["sha"] == p["hash"],
                    "disk run encoding",
                )
            check(
                p["first"] == through + 1 and p["source"] == owner, "noncontiguous run"
            )
            through = integer(p["through"], p["first"], count)
            level = (through - p["first"] + 1).bit_length()
            check(level < prev, "unmerged run levels")
            prev = level
            prefix_bytes += p["size"]
            pos += 1
        check(count - through <= len(parts) - pos, "incomplete prefix coverage")
        for n in range(through + 1, count + 1):
            p = validate_piece(parts[pos], owner, n, side if relation else None)
            check(p["task"] not in unique, "duplicate source task")
            unique.add(p["task"])
            pos += 1
        sides.append(parts[start:pos])
    check(pos == len(parts) and len(unique) <= MAX_WINDOW, "unexpected partition")
    check(prefix_bytes <= cap, "combined prefix budget")
    check(sum(p["size"] for p in parts) <= plan["budget"], "owner budget")
    return sides


def start(p):
    return p["first"] if "through" in p else p["number"]


def stop(p):
    return p["through"] if "through" in p else p["number"]


def runs(entries, compact=False):
    """Split a side into untouched runs and one adjacent suffix to combine.

    The sizes of older runs strictly decrease by binary order of magnitude.
    If the newest range catches up with the preceding one, merge both.
    For equal batches this is a binary counter. For uneven batches only
    compare range lengths, without inspecting any row or key. Zero-width
    tasks still count as covered. Input validation must precede this step.
    """
    i = next((j for j, p in enumerate(entries) if "through" not in p), len(entries))
    if i == len(entries) and (not compact or len(entries) < 2):
        return entries, []
    if compact:
        return [], entries
    end = stop(entries[-1])
    while i:
        older = entries[i - 1]
        prev = (stop(older) - start(older) + 1).bit_length()
        if prev > (end - start(entries[i]) + 1).bit_length():
            break
        i -= 1
    return entries[:i], entries[i:]


def layout(parts, q):
    # If duplicates across runs are consuming space, collapse them before
    # the hard raw byte limit. Rebuilding all runs is also the A/B control.
    all_runs = q.get("merge_all", False)
    check(type(all_runs) is bool, "merge mode")
    pressure = (
        sum(p["size"] for side in parts for p in side)
        > run_limit(q.get("plan", {})) // 2
    )
    return [runs(side, all_runs or pressure) for side in parts]


def active(parts, q=None):
    return [p for _, merge in layout(parts, q or {}) for p in merge]


def verify_fold(q, meta, scope, transfers):
    """Only the exact outgoing request may advance a validated run prefix."""
    check(
        meta["scope"] == scope
        and meta["request"] == digest(encode(q))
        and meta["transfers"] == transfers,
        "wrong round receipt",
    )
    rows = meta["prefixes"]
    check(
        type(rows) is list
        and len(rows) <= MAX_RUNS
        and all(type(p) is dict and "through" in p for p in rows),
        "run count",
    )
    cap = run_limit(q["plan"])
    sides = split(q)
    # Revalidate coverage independently of the request. In particular a
    # missing run cannot change the start of its successor.
    after = split(dict(q, parts=rows))
    for side, ((keep, merge), out) in enumerate(
        zip(layout(sides, q), after, strict=True)
    ):
        check(
            len(out) == len(keep) + bool(merge)
            and encode(out[: len(keep)]) == encode(keep),
            "altered retained run",
        )
        if merge:
            p = validate_prefix(
                out[-1], q["owner"], side, request=meta["request"], cap=cap
            )
            check(
                p["source"] == q["slot"]
                and p["first"] == start(merge[0])
                and p["through"] == stop(merge[-1]),
                "wrong folded range",
            )
            if q["plan"]["engine"] == "zero":
                check(p["size"] >= 48 and (p["size"] - 48) % 16 == 0, "prefix size")
    check(sum(p["wire"] for p in rows) <= cap + 131072, "wire run memory")
    check(integer(meta["consumed"]) == len(q["parts"]), "unconsumed input")
    return rows


def fold(q, engine, sides, fetch, work, guard):
    """Run an uncapped GROUP BY in the selected engine. Never rank a prefix."""
    plan, owner = q["plan"], q["owner"]
    request = digest(encode(q))
    keys = Shape.decode(plan).sources if "relation" in plan else [plan["case"][0]]
    groups, scratch = plan["groups"], scratch_mib(plan)
    cap = run_limit(plan)
    external = "disk" in plan
    rows, saved = [], []
    spool = 0
    metrics = dict(
        runs=0,
        written=0,
        read=0,
        peak_scratch=0,
        peak_keys=0,
        passes=0,
        user_us=0,
        system_us=0,
        rss_kib=0,
    )
    metrics.update(combined=0, carried=0)
    with ExitStack() as rollback:
        for i, (key, (keep, entries)) in enumerate(
            zip(keys, layout(sides, q), strict=True)
        ):
            guard()
            rows.extend(keep)
            spool += sum(p["size"] for p in keep)
            metrics["carried"] += len(keep)
            if not entries:
                continue
            metrics["combined"] += sum(p["size"] for p in entries)
            # Each native step owns a separate scratch directory. The output
            # is a reusable partial, never a count of distinct counts.
            from tempfile import TemporaryDirectory
            from pathlib import Path

            if external:
                dest = LocalRun(work, cap - spool)
                rollback.callback(dest.close)
            else:
                dest = BytesIO()
            with TemporaryDirectory(dir=work) as root:
                if engine.name == "zero":
                    from native import image_sha

                    check(
                        image_sha(engine.binaries / "ordered") == ORDERED_SHA,
                        "ordered binary",
                    )
                    stats, _, usage = ordered(
                        engine.binaries,
                        Path(root),
                        engine,
                        key,
                        fetch(entries),
                        len(entries),
                        groups,
                        scratch,
                        guard,
                        dest,
                        cap=cap - spool,
                        disk_limit=cap if external else None,
                    )
                else:
                    stats, usage = duck_owner(
                        engine,
                        Shape(UNIQUE, key, 0, 0),
                        [entries],
                        fetch,
                        scratch,
                        guard,
                        Result(dest, max(1, cap - spool)),
                        Path(root),
                        disk_limit=cap if external else None,
                    )
            check(stats["consumed"] == len(entries) and usage["rc"] == 0, "short fold")
            for k in metrics:
                value = stats.get(k, usage.get(k, 0))
                if k in ("peak_scratch", "peak_keys", "passes", "rss_kib"):
                    metrics[k] = max(metrics[k], value)
                else:
                    metrics[k] += value
            spool += dest.tell()
            check(spool <= cap, "combined folded inputs")
            if external:
                part, wire = dest.seal(), dest
            else:
                part, wire = seal(dest.getvalue(), plan["codec"])
            part.update(
                owner=owner,
                source=q["slot"],
                request=request,
                side=i,
                first=start(entries[0]),
                through=stop(entries[-1]),
            )
            rows.append(part)
            saved.append((part, wire))
            del dest
        check(spool <= cap, "combined folded inputs")
        guard()
        rollback.pop_all()
        return rows, saved, metrics
