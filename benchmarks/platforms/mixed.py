"""Overlapping queries with identical SQL and four shared slots on both engines."""

import argparse
import json

from design import MIXES, limits, mixed_design
from evidence import validate_mix
from lab import LAB
from native_lab import coordinator
from r2_pages import check, encode
from trials import scenario, summarize


def experiment(driver, profiles, cell):
    _, runtime, engine, name, modes = cell
    jobs = MIXES[name]
    specifications = [scenario(data, query, engine, 4, batch=4) for data, query, _ in jobs]
    outcomes = []
    for mode in modes:
        request = {
            "runtime": runtime,
            "limits": limits(mode),
            "profile": profiles[engine],
            "mix": [],
        }
        for (spec, _), (_, _, deadline) in zip(specifications, jobs, strict=True):
            request["mix"].append(
                {
                    "spec": spec,
                    "schedule": {
                        "deadline_ms": deadline,
                        "fixed": None if mode == "auto" else 4,
                        "max_calls": 32,
                        "max_inflight_mib": 4,
                        "worker_budget_ms": 60000,
                    },
                }
            )
        result = driver.mix(request)
        rows = result.pop("rows")
        parsed = []
        for row, (spec, answer), (data, query, _) in zip(rows, specifications, jobs, strict=True):
            check(not row["scan"] and row["answer"] == answer, "concurrent result mismatch")
            main = summarize(runtime, data, query, spec, row, row["rpc"])
            parsed.append(
                dict(
                    main,
                    **{
                        k: row[k]
                        for k in [
                            "elapsed_ns",
                            "admission_ns",
                            "arrival_ns",
                            "slot_wait_ns",
                            "reserved",
                        ]
                    },
                )
            )
        outcomes.append(dict(result, rows=parsed))
    block = {"cell": cell, "outcomes": outcomes}
    validate_mix(block, cell)
    return block


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args()
    path = LAB / "mixed.jsonl"
    profiles = json.loads((LAB / "profiles.json").read_bytes())
    completed = (
        []
        if args.smoke or not path.exists()
        else [json.loads(s) for s in path.read_bytes().splitlines()]
    )
    with coordinator(4) as driver:
        for runtime in ("lambda", "pod"):
            for engine in ("zero", "duckdb"):
                spec, answer = scenario("holdout", "wide", engine, 4, batch=4)
                driver(runtime, "holdout", "wide", spec, answer)
        for i, cell in enumerate(mixed_design()):
            if i < len(completed):
                validate_mix(completed[i], cell)
                continue
            if args.smoke and i == 8:
                break
            result = experiment(driver, profiles, cell)
            if not args.smoke:
                with path.open("ab") as f:
                    f.write(encode(result) + b"\n")
            print(
                i + 1,
                *cell[1:4],
                {
                    mode: round(obs["elapsed_ns"] / 1e6)
                    for mode, obs in zip(cell[-1], result["outcomes"], strict=True)
                },
                flush=True,
            )
