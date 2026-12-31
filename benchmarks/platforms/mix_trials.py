"""Paired S17 load trials with a local fixture, no live R2 or managed runtimes."""

import argparse
import gzip
import json
from pathlib import Path

from compute_results import read_results
from design import comparison
from direct_fixture import inputs
from direct_lab import deployment
from evidence import RESULT, validate_row
from mix_design import BUDGET, FIXED, ITEMS, LIMITS, LINKS, POOL, calibration, mix, schedule
from query_job import definition
from r2_pages import check, encode
from trials import summarize


def once(call, pin, profile, refs, archive, rep, name, policy, e, *, replay=None, max_bypasses=0):
    jobs = []
    mode = archive["mode"]
    requests = list(mix(mode, name, rep)) if replay is None else list(replay)
    for at, key, deadline, _ in requests:
        c = ITEMS[key]
        spec = definition(
            pin,
            c.sql,
            readers=4,
            batch=2,
            groups=8192,
            codec="zlib1",
            index_window=4,
            case=c if e == "duckdb" else None,
        )
        spec["options"].update(BUDGET)
        spec["pool"].update(partial_mib=1)
        common = comparison(spec)
        check(common == archive["contracts"].setdefault(key, common), "changed job limits")
        jobs.append(
            dict(
                spec=spec,
                at=at,
                schedule=dict(**LIMITS, deadline_ms=deadline, fixed=FIXED.get(policy)),
            )
        )
    limits = POOL if replay is None else dict(POOL, max_bypasses=max_bypasses)
    packet = dict(
        action="mix", limits=limits, jobs=jobs, profile=profile, balance=policy == "balanced"
    )
    r = call(packet)
    block = dict(
        rep=rep, name=name, policy=policy, engine=e, pool=r["pool"], ns=r["elapsed_ns"], rows=[]
    )
    for job, (_, key, _, _), row in zip(jobs, requests, r["rows"], strict=True):
        item = summarize("container", "mixed", key, job["spec"], row, row["rpc"])
        validate_row(item, {"mixed": refs}, runtimes=("container",))
        for k in (
            "admission_ns",
            "slot_wait_ns",
            "elapsed_ns",
            "arrival_ns",
            "due_ns",
            "finish_at",
            "reserved",
        ):
            item[k] = row[k]
        if replay is not None:
            item.update(overtaken=row["overtaken"], passed=row["passed"])
        block["rows"].append(item)
    return block


def experiment(mode, out, smoke):
    temp = out.with_suffix(".unverified.gz")
    check(not temp.exists() and not out.exists(), "new receipt required")
    delay, rate, _ = LINKS[mode]
    pin, _ = inputs(False)
    refs = json.loads((RESULT / "mix-reference.json").read_bytes())
    s14 = read_results()
    profiles = {e: calibration(s14, mode, e) for e in ("zero", "duckdb")}
    archive = dict(mode=mode, profiles=profiles, contracts={}, pool=POOL, bounds=LIMITS, blocks=[])
    with deployment("mirror", delay_ms=delay, mib_s=rate) as (call, nodes):
        archive["nodes"] = nodes
        for e in ("duckdb", "zero"):
            for name in ("paced", "burst"):
                sample = once(call, pin, profiles[e], refs, archive, 1, name, "balanced", e)
                print(mode, "warm", e, name, round(sample["ns"] / 1e6), sample["pool"], flush=True)
        if smoke:
            return
        for cell in schedule(mode):
            rep, name, policy, e = cell
            block = once(call, pin, profiles[e], refs, archive, *cell)
            archive["blocks"].append(block)
            late = sum(
                r["finish_at"] - r["due_ns"] > r["sizing"]["deadline_ms"] * 1e6
                for r in block["rows"]
            )
            print(
                mode,
                rep + 1,
                name,
                policy,
                e,
                round(block["ns"] / 1e6),
                late,
                block["pool"]["calls"],
                block["pool"]["bytes"],
                flush=True,
            )
    with temp.open("xb") as f:
        f.write(gzip.compress(encode(archive), mtime=0))
    from mix_evidence import verify

    summary = verify(archive, s14)
    print("Validated", summary["count"], "answers", flush=True)
    temp.rename(out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=LINKS)
    p.add_argument("out", type=Path)
    p.add_argument("--smoke", action="store_true")
    opts = p.parse_args()
    experiment(opts.mode, opts.out, opts.smoke)
