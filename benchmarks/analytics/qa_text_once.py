"""Local direct SQL trial. Capture the full CLI answer before checking it."""

import csv
import io
import json
import subprocess
import sys
from pathlib import Path
from time import monotonic_ns

from qa_join_once import cpu, limits, read
from r2_pages import check, digest, encode


def witness(rows):
    return [(int(row[-1]), digest(encode(list(map(str, row))))) for row in rows]


def check_rows(rows, case):
    # Verify every rank and the complete key/value, allowing ties at the cut.
    allowed = {tuple(map(str, row)) for row in case["allowed"]}
    result = [tuple(row) for row in rows]
    check(
        len(set(result)) == len(result) and all(row in allowed for row in result),
        "invalid top group or count",
    )
    check([int(row[-1]) for row in result] == case["ranks"], "wrong rank")


def command(engine, sql, paths):
    if engine != "duckdb":
        return ["./qa-" + engine, "--sql", sql, "", "", *paths]
    files = ",".join("'" + p + "'" for p in paths)
    ddl = (
        "SET threads=1; SET memory_limit='512MiB'; SET max_temp_directory_size='0B'; "
        "SET autoinstall_known_extensions=false; "
        f"CREATE VIEW t AS SELECT * FROM read_parquet([{files}]); "
    )
    return [
        "./duckdb",
        "-batch",
        "-bail",
        "-noheader",
        "-csv",
        ":memory:",
        "-c",
        ddl + sql,
    ]


def trial(engine, paths, case):
    argv = command(engine, case["sql"], paths)
    guard = limits()
    before = cpu()
    start = monotonic_ns()
    p = subprocess.run(argv, capture_output=True, check=False, timeout=45)
    elapsed = monotonic_ns() - start
    used = cpu() - before
    check(limits() == guard, "changed resource limit")
    check(p.returncode == 0, f"{engine} exited {p.returncode} {p.stderr[:200]}")
    rows = list(csv.reader(io.StringIO(p.stdout.decode(), newline="")))
    check_rows(rows, case)
    return {
        "engine": engine,
        "wall_ns": elapsed,
        "cpu_us": used,
        "answer": witness(rows),
        "peak": int(read("memory.peak")),
    }


def main():
    fixture = json.loads(Path("strings.json").read_bytes())
    files = {name: digest(Path(name).read_bytes()) for name in fixture["files"]}
    readers = {p.name[3:]: digest(p.read_bytes()) for p in Path(".").glob("qa-*")}
    readers["duckdb"] = digest(Path("duckdb").read_bytes())
    version = subprocess.check_output(
        ["./duckdb", "-version"], text=True, timeout=5
    ).strip()
    print(
        json.dumps(
            {"limits": limits(), "files": files, "readers": readers, "version": version}
        ),
        flush=True,
    )
    for msg in sys.stdin:
        codec, key, engines = json.loads(msg)
        paths = sorted(p for p in files if p.startswith(codec + "-"))
        case = fixture["cases"][key]
        rows = [trial(reader, paths, case) for reader in engines]
        print(
            json.dumps(
                {"key": key, "codec": codec, "trials": rows, "limits": limits()}
            ),
            flush=True,
        )


if __name__ == "__main__":
    main()
