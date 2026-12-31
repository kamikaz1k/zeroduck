"""S14 direct, indexed reads. No bucket writes, no full scans or hosted compute."""

import argparse
import gzip
from pathlib import Path

from cases import CASES
from design import comparison
from direct_fixture import inputs
from direct_lab import deployment
from direct_evidence import MODES, schedule, verify
from query_job import definition
from r2_pages import check, encode
from trials import summarize


def experiment(mode, out):
    check(not out.exists(), "choose a new receipt")
    target, delay, rate, _ = MODES[mode]
    pin, reference = inputs(target == "r2")
    archive = dict(mode=mode, shared={}, rows=[])
    with deployment(target, delay_ms=delay, mib_s=rate) as (call, nodes):
        archive["nodes"] = nodes
        for rep, key, count, engines in schedule(mode):
            case = CASES[key]
            for engine in engines:
                spec = definition(
                    pin,
                    case.sql,
                    readers=count,
                    batch=2,
                    index_window=4,
                    codec="zlib1",
                    case=case if engine == "duckdb" else None,
                )
                spec["options"].update(data_mib=128, reads=64, index_gets=32, index_mib=2)
                common = comparison(spec)
                record = archive["shared"].setdefault(f"{key}/{count}", common)
                check(record == common, "unmatched trial profile")
                r = call(dict(spec=spec, schedule=dict(fixed=count, max_calls=20)))
                check(
                    r["answer"] == reference[key]["answer"]
                    and r["inventory"] == 45
                    and not r["scan"],
                    "mismatched independent oracle",
                )
                row = summarize("container", "cell", key, spec, r, r["rpc"])
                row["rep"] = rep
                if rep:
                    archive["rows"].append(row)
            if key == "selective" and rep:
                print(
                    mode,
                    rep,
                    count,
                    [(x["engine"], round(x["ns"] / 1e6)) for x in archive["rows"][-2:]],
                    flush=True,
                )
    staging = out.with_suffix(".unverified.gz")
    with staging.open("xb") as f:
        f.write(gzip.compress(encode(archive), mtime=0))
    summary = verify(archive)
    staging.rename(out)
    print(
        "Matched",
        len(archive["rows"]),
        "answers",
        [row["ms"] for row in summary["selective"]],
        flush=True,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=list(MODES))
    p.add_argument("out", type=Path)
    opts = p.parse_args()
    experiment(opts.mode, opts.out)
