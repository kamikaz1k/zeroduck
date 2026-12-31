"""S17 admission follow-up. FIFO vs at most two bypasses on paired arrivals."""

import argparse
from collections import defaultdict
import gzip
from itertools import product
from pathlib import Path
from random import Random

from evidence import RESULT, check
from direct_evidence import ENGINES, host_range, inspect_nodes
from mix_design import LINKS, POOL, LIMITS, calibration, mix
from mix_evidence import load_mix, metrics, p95, reference, validate_block
from r2_pages import encode

ROUNDS = dict(local=20, shared=8)


def arrivals(mode, name, rep):
    group = list(mix(mode, "burst", rep))
    if name == "burst":
        return group
    check(name == "rotated", "unknown arrival scenario")
    # Unseen order and spacing. The mix of jobs, deadlines and limits
    # within every paired round stay unchanged.
    rand = Random(171429 + rep)
    rand.shuffle(group)
    now = 0
    timed = []
    for _, k, t, kind in group:
        timed.append((now, k, t, kind))
        now += rand.randint(1, 8)
    return timed


def layout(mode):
    rng = Random(171528)
    for rep in range(ROUNDS[mode]):
        pairs = list(product(("burst", "rotated"), ("auto", "four"), ENGINES))
        rng.shuffle(pairs)
        for name, policy, engine in pairs:
            for bound in (0, 2) if rep % 2 else (2, 0):
                yield (rep, name, policy, engine), bound


def sensitivity(fifo, priority):
    """Keep the primary result intact. Check dependence on each paired round."""

    def short_ns(block):
        return [r["finish_at"] - r["due_ns"] for r in block["rows"] if r["kind"] == "short"]

    wins = 0
    for base, alt in zip(fifo, priority, strict=True):
        check(base["rep"] == alt["rep"], "mismatched queue pair")
        wins += max(short_ns(alt)) < max(short_ns(base))
    changes = []
    for omit in range(len(fifo)):
        base_ns, alt_ns = (
            p95([t for i, b in enumerate(batch) if i != omit for t in short_ns(b)])
            for batch in (fifo, priority)
        )
        changes.append(round(100 * (alt_ns / base_ns - 1), 1))
    return dict(faster_max=wins, min_pct=min(changes), max_pct=max(changes))


def verify(data, reads):
    mode = data["mode"]
    inspect_nodes(data["nodes"], "mirror", *LINKS[mode][:2])
    prior = load_mix(RESULT / f"mix-{mode}.json.gz")
    check(
        data["profiles"] == prior["profiles"] == {e: calibration(reads, mode, e) for e in ENGINES}
        and data["pool"] == prior["pool"] == POOL
        and data["bounds"] == LIMITS,
        "different capacity",
    )
    check(
        data["contracts"] == {k: prior["contracts"][k] for k in data["contracts"]},
        "different resources or query",
    )
    coverage, seen, cells = {}, set(), defaultdict(list)
    for block, (cell, bound) in zip(data["blocks"], layout(mode), strict=True):
        rep, name, policy, engine = cell
        checked = validate_block(
            block, cell, mode, reference(), coverage, seen, requests=arrivals(mode, name, rep)
        )
        rows = block["rows"]
        check(
            block["max_bypasses"] == bound
            and all(0 <= r["overtaken"] <= bound and 0 <= r["passed"] < len(rows) for r in rows)
            and sum(r["passed"] for r in rows) == sum(r["overtaken"] for r in rows),
            "unbounded queue preference",
        )
        cells[f"{name}-{policy}-{engine}-{bound}"].append(checked)
    check(set(data["contracts"]) == set(coverage), "missing job contract")
    results = {}
    for k, blocks in cells.items():
        t = metrics(blocks)
        rows = [r for b in blocks for r in b["rows"]]
        results[k] = dict(
            t, passed=sum(r["passed"] for r in rows), maximum=max(r["overtaken"] for r in rows)
        )
        if k.endswith("-2"):
            results[k]["sensitivity"] = sensitivity(cells[k[:-1] + "0"], blocks)
    check(
        len({(r["volume"], r["calls"], r["gets"]) for r in results.values()}) == 1
        and any(r["maximum"] == 2 for r in results.values()),
        "unmatched workload",
    )
    return dict(
        groups=results,
        count=len(seen),
        reps=ROUNDS[mode],
        peaks=data["nodes"]["peak_kib"],
        host=host_range(data["blocks"]),
    )


def main(mode, out):
    from compute_results import read_results
    from direct_fixture import inputs
    from direct_lab import deployment, host_sample
    from mix_trials import once

    tmp = out.with_suffix(".unverified.gz")
    check(not out.exists() and not tmp.exists(), "new receipt required")
    delay, rate, _ = LINKS[mode]
    pin, _ = inputs(False)
    reads = read_results()
    profiles = {e: calibration(reads, mode, e) for e in ENGINES}
    data = dict(mode=mode, profiles=profiles, contracts={}, pool=POOL, bounds=LIMITS, blocks=[])
    with deployment("mirror", delay_ms=delay, mib_s=rate) as (call, nodes):
        data["nodes"] = nodes
        for e in ENGINES:
            once(
                call,
                pin,
                profiles[e],
                reference(),
                data,
                0,
                "burst",
                "auto",
                e,
                replay=arrivals(mode, "burst", 0),
            )
        for cell, bound in layout(mode):
            rep, name, policy, e = cell
            background = host_sample()
            block = once(
                call,
                pin,
                profiles[e],
                reference(),
                data,
                *cell,
                replay=arrivals(mode, name, rep),
                max_bypasses=bound,
            )
            block["max_bypasses"] = bound
            block["host"] = background
            data["blocks"].append(block)
            print(
                rep + 1,
                name,
                policy,
                e,
                bound,
                sum(r["passed"] for r in block["rows"]),
                round(block["ns"] / 1e6),
                flush=True,
            )
    with tmp.open("xb") as f:
        f.write(gzip.compress(encode(data), mtime=0))
    result = verify(data, reads)
    print(result["count"], "answers checked")
    tmp.rename(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=ROUNDS)
    p.add_argument("out", type=Path)
    opts = p.parse_args()
    main(opts.mode, opts.out)
