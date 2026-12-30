"""Compare fixed and automatic caps on identical, previously unseen assignments."""

import argparse
import json
from dataclasses import asdict

from design import ENGINES, POLICIES, design, fit
from lab import LAB
from r2_pages import check, encode
from sizing import Sizer
from trials import once, scenario


def measure(driver=None, runtime="lambda"):
    width = 4 if runtime == "pod" else 16
    policies = tuple(x for x in POLICIES if x is None or x <= width)
    blocks = [json.loads(s) for s in (LAB / "bursts.jsonl").read_bytes().splitlines()]
    profiles = {engine: fit(blocks, engine) for engine in ENGINES}
    record = LAB / "profiles.json"
    blob = encode({k: asdict(p) for k, p in profiles.items()})
    if record.exists():
        check(record.read_bytes() == blob, "changed calibration")
    else:
        record.write_bytes(blob)
    path = LAB / (
        "heldout.jsonl"
        if driver is None
        else ("pod-eval.jsonl" if runtime == "pod" else "native-eval.jsonl")
    )
    previous = [json.loads(s) for s in path.read_bytes().splitlines()] if path.exists() else []
    for pos, block in enumerate(design()):
        _rep, query, deadline, engine, order = block
        order[:] = [x for x in order if x in policies]
        if pos < len(previous):
            check(previous[pos]["block"] == block, "changed policy schedule")
            continue
        spec, answer = scenario("holdout", query, engine, width, batch=4)
        rows = []
        for cap in order:
            opts = {
                "fixed": cap,
                "deadline_ms": deadline,
                "max_calls": 32,
                "max_inflight_mib": 32,
                "worker_budget_ms": 60000,
            }
            if driver is None:
                r = once(
                    runtime, "holdout", query, spec, answer, sizing=Sizer(profiles[engine], **opts)
                )
            else:
                r = driver(
                    runtime,
                    "holdout",
                    query,
                    spec,
                    answer,
                    profile=asdict(profiles[engine]),
                    schedule=opts,
                )
            p = r["sizing"]
            # A service may route successive serial requests to different pods.
            check(
                not r["retries"]
                and r["launched"] == p["attempts"]
                and r["rpc"].get("peak_calls", 0) <= p["peak_readers"]
                and r["rpc"]["instances"] <= (width if runtime == "pod" else p["peak_readers"]),
                "uncontrolled comparison",
            )
            rows.append(r)
        check(
            len(
                {
                    (
                        r["spec_id"],
                        r["plan_sha"],
                        r["data_bytes"],
                        r["index_bytes"],
                        r["result"]["sha"],
                    )
                    for r in rows
                }
            )
            == 1,
            "different work",
        )
        if engine == "zero":
            check(len({r["partial_sha"] for r in rows}) == 1, "changed partials")
        with path.open("ab") as f:
            f.write(encode({"block": block, "rows": rows}) + b"\n")
        a = rows[order.index(None)]
        print(
            pos + 1,
            query,
            engine,
            deadline,
            "peak",
            a["sizing"]["peak_readers"],
            "ms",
            [round(rows[order.index(x)]["ns"] / 1e6) for x in policies],
            flush=True,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--native", action="store_true")
    p.add_argument("--pod", action="store_true")
    args = p.parse_args()
    if args.native:
        from native_lab import coordinator

        with coordinator(4 if args.pod else 16) as driver:
            measure(driver, "pod" if args.pod else "lambda")
    else:
        check(not args.pod, "use the native coordinator for the pod comparison")
        measure()
