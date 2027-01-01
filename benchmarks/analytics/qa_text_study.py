"""Matched, interleaved ARM64 ClickBench text study. Local Linux storage only."""

import argparse
import gzip
import json
import random
import re
import select
import sys
from pathlib import Path
from statistics import median

from capacity_host import MacPacing
from exchange_wire import DUCK_SHA
from qa_join_study import ROOT, await_capacity, isolated
from qa_text_once import witness
from r2_pages import check, digest, encode, integer

HERE = Path(__file__).parent
SHARED = "16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63"


def payload(folder, readers):
    inputs = {
        "qa_text_once.py": HERE / "qa_text_once.py",
        "r2_pages.py": ROOT / "benchmarks/remote_stream/r2_pages.py",
        "duckdb": ROOT / ".build/elastic/duckdb",
        "strings.json": folder / "strings.json",
    }
    # Only the executable paths start with qa-.
    for name in ("qa_join_once", "qa_native", "qa_wire", "qa_oracle"):
        inputs[name + ".py"] = HERE / (name + ".py")
    for name, binary in readers.items():
        check(re.fullmatch("[a-z0-9_]+", name) and name != "duckdb", "reader name")
        inputs["qa-" + name] = binary
    fixture = json.loads(inputs["strings.json"].read_bytes())
    for name in fixture["files"]:
        check(re.fullmatch(r"(zstd|snappy)-[0-9]+\.parquet", name), "filename")
        inputs[name] = folder / name
    check(sum(p.stat().st_size for p in inputs.values()) < 400 << 20, "staging cap")
    return inputs, fixture


def schedule(seed, reps, engines, queries):
    rng = random.Random(seed)
    start = list(engines)
    rng.shuffle(start)
    jobs = list(queries)
    for i in range(reps + 1):
        rng.shuffle(jobs)
        offset = i % len(start)
        order = start[offset:] + start[:offset]
        if i // len(start) % 2:
            order.reverse()
        for job in jobs:
            yield i, job, order


def receive(proc):
    check(select.select([proc.stdout], [], [], 90)[0], "query timeout")
    line = proc.stdout.readline(65536)
    check(line.endswith(b"\n"), "guest stopped")
    return json.loads(line)


def study(folder, dest, readers, queries, reps, repeat=False, mirror=False):
    check(not mirror or repeat, "use --mirror with --repeat")
    check(
        __debug__ and readers and "base" not in readers,
        "supply a distinct candidate reader",
    )
    readers = {"base": ROOT / ".build/zeroduck-shared", **readers}
    inputs, fixture = payload(folder, readers)
    stamps = {name: digest(path.read_bytes()) for name, path in readers.items()}
    check(
        stamps["base"] == SHARED and len(set(stamps.values())) == len(stamps),
        "reader pins",
    )
    stamps["duckdb"] = DUCK_SHA
    check(not dest.exists() and dest.suffix == ".gz", "choose a fresh .gz destination")
    integer(reps, 2, 32)
    pace = MacPacing() if sys.platform == "darwin" else None
    await_capacity(pace)
    with isolated(inputs, "qa_text_once.py") as proc:
        guard = receive(proc)
        check(
            guard["readers"] == stamps
            and guard["files"] == {k: v["sha"] for k, v in fixture["files"].items()},
            "guest input mismatch",
        )
        # Do not put actual search terms from the data in a public receipt.
        guard.update(
            files=fixture["files"],
            split=fixture["split"],
            rows=fixture["rows"],
            writer=fixture["pyarrow"],
            oracle=fixture["duckdb"],
            queries=queries,
            reps=reps,
            seed=83916,
            repeat=repeat,
            mirror=mirror,
            answers={
                k: {
                    "sql": v["sql"],
                    "ranks": v["ranks"],
                    "allowed": witness(v["allowed"]),
                }
                for k, v in fixture["cases"].items()
            },
        )
        print(guard["version"], guard["rows"], list(stamps), flush=True)
        samples = []
        with dest.with_suffix(".partial").open("x") as log:
            print(json.dumps(guard), file=log, flush=True)
            for n, (codec, key), order in schedule(
                guard["seed"], reps, stamps, queries
            ):
                # Pace each small comparison as a single unit. The processes
                # within it run serially and inherit the same CPU and RAM.
                await_capacity(pace)
                for run in range(1 + int(repeat) + int(mirror)):
                    positions = order[::-1] if run == 2 else order
                    proc.stdin.write(encode([codec, key, positions]) + b"\n")
                    proc.stdin.flush()
                    sample = receive(proc)
                    check(
                        sample["key"] == key
                        and sample["codec"] == codec
                        and sample.pop("limits") == guard["limits"]
                        and [r["engine"] for r in sample["trials"]] == positions,
                        "mismatched trial",
                    )
                    sample.update(round=n, run=run, host=pace.last if pace else None)
                    samples.append(sample)
                    print(json.dumps(sample), file=log, flush=True)
                    print(
                        n,
                        run,
                        codec,
                        key,
                        {
                            r["engine"]: round(r["wall_ns"] / 1e6, 1)
                            for r in sample["trials"]
                        },
                        flush=True,
                    )
    with gzip.open(dest, "xb") as out:
        out.write(encode({"setup": guard, "samples": samples}))
    for codec, key in queries:
        ms = {
            e: median(
                r["wall_ns"] / 1e6
                for s in samples
                if (s["codec"], s["key"]) == (codec, key)
                and s["round"]
                and not s["run"]
                for r in s["trials"]
                if r["engine"] == e
            )
            for e in stamps
        }
        print(codec, key, {k: round(v, 2) for k, v in ms.items()})


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("folder", type=Path)
    p.add_argument("dest", type=Path)
    p.add_argument(
        "--reader", action="append", nargs=2, metavar=("NAME", "ELF"), required=True
    )
    p.add_argument("--reps", type=int, default=6)
    p.add_argument(
        "--repeat", action="store_true", help="immediate second pass in the same order"
    )
    p.add_argument(
        "--mirror",
        action="store_true",
        help="add a third pass with reversed engine order",
    )
    p.add_argument("--codec", nargs="+", choices=("zstd", "snappy"))
    p.add_argument("--queries", nargs="+")
    args = p.parse_args()
    fixture = json.loads((args.folder / "strings.json").read_bytes())
    codecs = args.codec or (
        ["snappy"] if fixture["split"] == "original" else ["zstd", "snappy"]
    )
    queries = args.queries or (
        list(fixture["cases"])
        if fixture["split"] == "original"
        else ["q21", "path", "q13", "q14", "q15", "q6", "q5"]
    )
    study(
        args.folder,
        args.dest,
        {k: Path(v) for k, v in args.reader},
        [[c, q] for c in codecs for q in queries],
        args.reps,
        args.repeat,
        args.mirror,
    )
