"""Audit matched scheduling trials against a frozen schedule and independent source answers."""

from collections import defaultdict
from functools import cache
import gzip
import json
from math import ceil
from statistics import median

from evidence import RESULT, MIB, check, validate_row, hexword
from direct_evidence import ENGINES, PINS, inspect_nodes
from mix_design import (
    BUDGET,
    FIXED,
    ITEMS,
    LIMITS,
    LINKS,
    MIXES,
    POLICIES,
    POOL,
    TARGETS,
    calibration,
    mix,
    schedule,
)


def load_mix(path):
    with gzip.open(path, "rb") as f:
        raw = f.read(16 * MIB + 1)
    check(len(raw) <= 16 * MIB, "oversize mix evidence")
    return json.loads(raw)


@cache
def reference():
    d = json.loads((RESULT / "mix-reference.json").read_bytes())
    check(
        d["files"] == 45
        and d["duckdb"] == "2.0.1"
        and set(d["cases"]) == set(ITEMS)
        and set(d["items"]) == set(ITEMS),
        "wrong reference dataset",
    )
    check(d["snapshot"] == PINS["mirror"], "not the reviewed physical snapshot")
    for k, c in ITEMS.items():
        meta = d["items"][k]
        hexword(d["cases"][k]["sha"])
        check(
            meta["sql"] == c.sql and bool(meta["matches"]) == (k != "miss"), "wrong SQL reference"
        )
    check(sum(v["matches"] for v in d["items"].values()) == 202, "changed source rows")
    return d


def p95(values):
    check(len(values) >= 20, "too few tail observations")
    return sorted(values)[ceil(0.95 * len(values)) - 1]


def timing(items):
    ns = [r["finish_at"] - r["due_ns"] for r in items]
    targets = [r["sizing"]["deadline_ms"] * 1_000_000 for r in items]
    waiting = [r["arrival_ns"] - r["due_ns"] + r["admission_ns"] for r in items]
    return dict(
        count=len(ns),
        p50=round(median(ns) / 1e6, 2),
        p95=round(p95(ns) / 1e6, 2),
        misses=sum(x > t for x, t in zip(ns, targets, strict=True)),
        late_at_start=sum(x > t for x, t in zip(waiting, targets, strict=True)),
        queued=round(p95([r["admission_ns"] for r in items]) / 1e6, 2),
        lag=round(p95([r["arrival_ns"] - r["due_ns"] for r in items]) / 1e6, 2),
    )


def metrics(blocks):
    samples = [r for b in blocks for r in b["rows"]]
    n = len(samples)

    def avg(values):
        return round(sum(values) / n, 2)

    def part(k):
        return avg(r[k] for r in samples)

    def rpc(k):
        return avg(r["rpc"].get(k, 0) for r in samples)

    classes = {
        kind: timing([r for r in samples if r["kind"] == kind]) for kind in ("short", "long")
    }
    storage = sum(b["pool"]["bytes"] for b in blocks)
    exchange = sum(
        r["rpc"].get("request_bytes", 0) + r["rpc"].get("response_bytes", 0) for r in samples
    )
    return dict(
        queries=n,
        blocks=len(blocks),
        total=timing(samples),
        **classes,
        qps=round(n * 1e9 / sum(b["ns"] for b in blocks), 3),
        calls=part("launched"),
        worker_ms=round(rpc("worker_ns") / 1e6, 2),
        slot_wait_ms=round(part("slot_wait_ns") / 1e6, 2),
        index=part("index_bytes"),
        parquet=part("data_bytes"),
        request=rpc("request_bytes"),
        reply=rpc("response_bytes"),
        gets=sum(b["pool"]["gets"] for b in blocks),
        body_ratio=round(1 + exchange / storage, 5),
        volume=storage,
        exchange=exchange,
        busy=max(b["pool"]["peak_slots"] for b in blocks),
        wasted=sum(r["retries"] for r in samples),
        flagged=sum(r["sizing"]["unreachable_waves"] > 0 for r in samples),
    )


def validate_block(b, cell, mode, ref, coverage, fingerprints, *, requests=None):
    rep, name, policy, engine = cell
    check([b[k] for k in ("rep", "name", "policy", "engine")] == list(cell), "wrong crossing order")
    p = b["pool"]
    check(
        1 <= p["peak_queries"] <= POOL["active"]
        and 1 <= p["peak_slots"] <= 4
        and 0 < p["peak_bytes"] <= POOL["max_inflight_bytes"],
        "excess concurrency",
    )
    check(
        not any(
            p[k]
            for k in (
                "running",
                "admitted",
                "queued",
                "waiting",
                "inflight",
                "held_slots",
                "held_bytes",
            )
        ),
        "reservation left open",
    )
    check(b["ns"] == max(r["finish_at"] for r in b["rows"]), "incorrect completion time")
    tasks = reads = volume = 0
    source = mix(mode, name, rep) if requests is None else requests
    classified = []
    for r, (ms, key, deadline, kind) in zip(b["rows"], source, strict=True):
        check(
            r["query"] == key
            and r["engine"] == engine
            and r["readers"] == 4
            and r["batch"] == 2
            and r["dataset"] == "mixed"
            and r["handoff"] == "direct"
            and not r["retries"],
            "mismatched schedule",
        )
        validate_row(r, {"mixed": ref}, runtimes=("container",))
        check(r["spec_id"] not in fingerprints, "reused invocation")
        fingerprints.add(r["spec_id"])
        c = ref["items"][key]
        check((r["files"], r["groups"]) == (c["files"], c["groups"]), "wrong source coverage")
        proof = tuple(
            r[k] for k in ("plan_sha", "data_bytes", "data_gets", "index_bytes", "index_gets")
        )
        check(coverage.setdefault(key, proof) == proof, "different plan or network reads")
        check(
            r["due_ns"] == ms * 1_000_000
            and r["finish_at"] >= r["arrival_ns"] >= r["due_ns"]
            and r["finish_at"] - r["arrival_ns"] >= r["elapsed_ns"] >= r["admission_ns"] + r["ns"]
            and r["admission_ns"] > 0
            and r["slot_wait_ns"] >= 0,
            "incorrect query timer",
        )
        # Derive the class only from the precommitted arrival sequence.
        check(r.get("kind", kind) == kind, "incorrect workload class")
        classified.append(dict(r, kind=kind))
        s = r["sizing"]
        check(
            s["policy"] == ("fixed" if policy in FIXED else policy)
            and s["fixed"] == FIXED.get(policy)
            and s["deadline_ms"] == deadline
            and s["attempts"] == r["tasks"] <= LIMITS["max_calls"]
            and r["rpc"].get("peak_calls", 0) <= s["peak_readers"] <= FIXED.get(policy, 4)
            and s["peak_inflight_bound"] <= LIMITS["max_inflight_mib"] * MIB,
            "different scheduling budget",
        )
        check(
            s["queue_ms"]
            == (r["arrival_ns"] - r["due_ns"]) // 1_000_000
            + (r["admission_ns"] + 999999) // 1_000_000,
            "missing queue time",
        )
        check(
            r["reserved"] == dict(index=r["index_bytes"], data=r["data_bytes"], calls=r["tasks"]),
            "per query charge",
        )
        check(
            r["index_gets"] <= BUDGET["index_gets"]
            and r["data_gets"] <= BUDGET["reads"]
            and r["index_bytes"] <= BUDGET["index_mib"] * MIB
            and r["data_bytes"] <= BUDGET["data_mib"] * MIB,
            "transfer cap",
        )
        tasks += r["tasks"]
        reads += r["data_gets"] + r["index_gets"]
        volume += r["data_bytes"] + r["index_bytes"]
    check(
        tasks == p["calls"] <= POOL["max_calls"]
        and reads == p["gets"] <= POOL["max_gets"]
        and volume == p["bytes"] <= POOL["max_bytes"],
        "different pool spend",
    )
    return dict(b, rows=classified)


def sensitivity(cells):
    """Retrospective check for competing host work. Keep every primary sample.

    The rotation repeats every six rounds. Compare the final two with
    identical earlier requests, accounting for the longer of the two mixes.
    """
    durations = []
    for last in (18, 19):
        ratios = []
        for blocks in cells.values():
            block = blocks[last]
            previous = [blocks[i] for i in range(last % 6, last, 6)]
            keys = [r["query"] for r in block["rows"]]
            check(
                len(previous) == 3
                and all([r["query"] for r in b["rows"]] == keys for b in previous),
                "unmatched sensitivity control",
            )
            ratios.append(block["ns"] / median(b["ns"] for b in previous))
        durations.append(round(100 * (median(ratios) - 1), 1))
    earlier = {}
    for key, blocks in cells.items():
        r = metrics(blocks[:18])
        earlier[key] = dict(qps=r["qps"], short_p95=r["short"]["p95"], late=r["total"]["misses"])
    return dict(last_two_pct=durations, first18=earlier)


def verify(data, reads):
    mode = data["mode"]
    delay, rate, reps = LINKS[mode]
    inspect_nodes(data["nodes"], "mirror", delay, rate)
    peaks = data["nodes"]["peak_kib"]
    check(
        data["profiles"] == {e: calibration(reads, mode, e) for e in ENGINES}
        and data["pool"] == POOL
        and data["bounds"] == LIMITS,
        "changed schedule policy",
    )
    ref = reference()
    check(set(data["contracts"]) == set(ITEMS), "missing held out key")
    for k, spec in data["contracts"].items():
        check(
            spec
            == dict(
                snapshot=ref["snapshot"],
                sql=ITEMS[k].sql,
                codec="zlib1",
                pool=dict(readers=4, batch_files=2, attempts=3, partial_mib=1, exchange_mib=512),
                options=dict(
                    **BUDGET,
                    scan=False,
                    groups=8192,
                    scratch_mib=48,
                    index_window=4,
                    cache_pages=8,
                    workers=6,
                    frame=8,
                    stage_mib=4096,
                    data_cache_mib=0,
                    prefetch_files=False,
                ),
            ),
            "unmatched mix limits",
        )
    coverage, ids, cells = {}, set(), defaultdict(list)
    for b, cell in zip(data["blocks"], schedule(mode), strict=True):
        checked = validate_block(b, cell, mode, ref, coverage, ids)
        cells["-".join(cell[1:])].append(checked)
    check(
        len(cells) == len(ENGINES) * len(MIXES) * len(POLICIES)
        and all(len(v) == reps for v in cells.values())
        and set(coverage) == set(ITEMS),
        "missing cells",
    )
    groups = {k: metrics(v) for k, v in cells.items()}
    for name in MIXES:
        check(
            len({r["volume"] for k, r in groups.items() if k.startswith(name + "-")}) == 1,
            "unequal storage traffic",
        )
    # Report real transfer sizes to explain why file count alone can
    # misclassify a query. Neither key identities nor future work go to
    # the scheduler.
    shape = []
    for key, (_, body, gets, index, pages) in coverage.items():
        meta = ref["items"][key]
        shape.append(
            dict(
                files=meta["files"],
                groups=meta["groups"],
                matches=meta["matches"],
                bytes=body + index,
                gets=gets + pages,
            )
        )
    return dict(
        groups=groups,
        shape=sorted(shape, key=lambda item: item["bytes"]),
        sensitivity=sensitivity(cells),
        count=len(ids),
        targets=list(TARGETS[mode]),
        peaks=peaks,
        reps=reps,
        storage=sum(g["volume"] for g in groups.values()),
        gets=sum(b["pool"]["gets"] for b in data["blocks"]),
        exchange=sum(g["exchange"] for g in groups.values()),
    )
