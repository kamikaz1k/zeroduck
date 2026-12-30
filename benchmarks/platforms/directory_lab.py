"""Indexed reach with the original million-entry template layout. No full scans."""

import argparse
import json

from fixtures_lab import directory
from lab import LAB
from native_lab import coordinator
from r2_pages import check, encode
from trials import scenario


def schedule():
    for i, name in enumerate(("missing", "one", "last", "local2048", "scatter2048")):
        for width in (None,) if i < 3 else (1, 4, None):
            for engine in ("zero", "duckdb") if (width == 4) ^ bool(i % 2) else ("duckdb", "zero"):
                yield [name, width, engine]


def run(width=2048):
    directory(width)
    data = "directory" if width == 2048 else f"directory-{width}"
    profiles = json.loads((LAB / "profiles.json").read_bytes())
    path = LAB / ("scale.jsonl" if width == 2048 else f"scale-{width}.jsonl")
    previous = [json.loads(s) for s in path.read_bytes().splitlines()] if path.exists() else []
    with coordinator(16) as query:
        ordered = [
            cell
            for cell in schedule()
            if width == 2048
            or cell[1] in (4, None)
            and ((cell[0] in ("local2048", "scatter2048")) == (cell[1] == 4))
        ]
        for pos, cell in enumerate(ordered):
            if pos < len(previous):
                check(previous[pos]["cell"] == cell, "changed file-count schedule")
                continue
            name, cap, engine = cell
            spec, answer = scenario(data, name, engine, 16, batch=8)
            # Use the same calibrated warm profile. No knowledge of a
            # query's total hit count, distribution or previous timing.
            opts = {
                "fixed": cap,
                "max_calls": 1024,
                "max_inflight_mib": 64,
                "worker_budget_ms": 1800000,
            }
            row = query("lambda", data, name, spec, answer, profile=profiles[engine], schedule=opts)
            check(row["tasks"] in (0, 1, 256) and row["peak_tasks"] <= 16, "unbounded window")
            with path.open("ab") as f:
                f.write(encode({"cell": cell, "row": row}) + b"\n")
            print(
                name,
                engine,
                cap,
                round(row["ns"] / 1e6),
                "ms",
                row["index_gets"],
                "pages",
                row["data_gets"],
                "ranges",
                row["sizing"]["waves"],
                "waves",
                flush=True,
            )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--width", type=int, choices=(2048, 512, 128), default=2048)
    run(p.parse_args().width)
