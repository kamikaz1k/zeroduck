"""Private, network-disabled local timing process. Neither engine persists between trials."""

import json
import os
import subprocess
import sys
from pathlib import Path
from time import monotonic_ns

from qa_native import verify
from qa_oracle import compare, duck, parse
from r2_pages import MIB, check, digest, encode, hexword

ROOT = Path("/bench")
CG = Path("/sys/fs/cgroup")


def read(name):
    return (CG / name).read_text().strip()


def cpu():
    return int(
        dict(line.split() for line in read("cpu.stat").splitlines())["usage_usec"]
    )


def limits():
    guard = {key: read(key) for key in ("cpu.max", "memory.max", "memory.swap.max")}
    guard["affinity"] = sorted(os.sched_getaffinity(0))
    # Docker's Linux VM can expose dormant kernel tunnel devices even
    # under --network none. Require only loopback UP and no external I/O.
    guard["network"] = sorted(
        p.name
        for p in Path("/sys/class/net").iterdir()
        if (p / "flags").is_file() and int((p / "flags").read_text(), 0) & 1
    )
    traffic = 0
    for line in Path("/proc/net/dev").read_text().splitlines()[2:]:
        interface, counters = line.split(":", 1)
        if interface.strip() != "lo":
            fields = counters.split()
            traffic += int(fields[0]) + int(fields[8])
    guard["network_bytes"] = traffic
    guard["readonly"] = bool(os.statvfs(ROOT).f_flag & os.ST_RDONLY)
    check(
        guard["affinity"] == [0]
        and guard["cpu.max"] == "100000 100000"
        and guard["memory.max"] == str(512 * MIB)
        and guard["memory.swap.max"] == "0"
        and guard["network"] == ["lo"]
        and guard["network_bytes"] == 0
        and guard["readonly"],
        f"resource mismatch {guard}",
    )
    return guard


def trial(fixture, name, engine, limit, *, native=None):
    case = fixture["oracle"][name]
    sql = case["sql"]
    tables = ["lineitem"] if name in ("q1", "q6") else ["lineitem", "orders"]
    grouped = list(fixture["tables"]) == ["t"]
    if grouped:
        tables = ["t"]
    if engine == "zero" or native:
        folder = Path(native or ".")
        args = [
            sys.executable,
            "-B",
            "-S",
            str(folder / "qa_cli.py"),
            "--stats",
            "--native-dir",
            str(folder),
            "--objects",
            "objects",
            "--pin",
            tables[0] + ".json",
            "--workers",
            "1",
            "--memory-mib",
            "512",
            "--scratch-mib",
            "0",
            "--seconds",
            "60",
            "-q",
            sql,
        ]
        if len(tables) == 2:
            args += ["--lookup-pin", "orders.json", "--lookup-mib", str(limit)]
        if grouped:
            args += ["--groups", "32768"]
    else:
        check(engine == "duckdb" and limit == 64, "unexpected reference case")
        ddl = (
            "SET threads=1; SET memory_limit='512MiB'; SET max_temp_directory_size='0B'; "
            "SET autoinstall_known_extensions=false; "
        )
        for table in tables:
            parts = ",".join(
                "'objects/" + hexword(k) + "'" for k in fixture["tables"][table]
            )
            ddl += f"CREATE VIEW {table} AS SELECT * FROM read_parquet([{parts}]); "
        args = [
            "./duckdb",
            "-batch",
            "-bail",
            "-noheader",
            "-csv",
            "-nullvalue",
            "__NULL__",
            ":memory:",
            "-c",
            ddl + sql,
        ]
    guard = limits()
    start_cpu = cpu()
    start = monotonic_ns()
    job = subprocess.run(args, capture_output=True, timeout=65, check=False)
    elapsed = monotonic_ns() - start
    usec = cpu() - start_cpu
    check(limits() == guard, "resource or network change within query")
    if limit in (32, 36):
        check(
            job.returncode == 2
            and not job.stdout
            and b"capacity exceeded" in job.stderr,
            f"invalid cap control {job.returncode} {job.stderr[:100]}",
        )
        return {"limit": limit, "rc": job.returncode, "output": len(job.stdout)}
    check(
        job.returncode == 0,
        f"{name} {engine} failed {job.returncode} {job.stderr[:340]}",
    )
    result = (duck if engine == "duckdb" else parse)(job.stdout, case["types"])
    compare(result, case)
    return {
        "engine": engine,
        "case": name,
        "answer": result,
        "wall_ns": elapsed,
        "cpu_us": usec,
        "stats": None if engine == "duckdb" else json.loads(job.stderr),
        "statement": digest(sql.encode()),
        "output": digest(job.stdout),
        "limits": guard,
        "peak_so_far": int(read("memory.peak")),
    }


def main():
    check(__debug__, "assertions required")
    db = subprocess.check_output(["./duckdb", "-version"], text=True, timeout=5)
    path = ROOT / "fixture.json"
    fixture = json.loads(path.read_bytes())
    check(fixture["version"] in db, "wrong comparison binary")
    for group in fixture["tables"].values():
        for sha in group:
            check(
                digest((ROOT / "objects" / hexword(sha)).read_bytes()) == sha,
                "bad input",
            )
    print(
        encode(
            {
                "fixture": digest(path.read_bytes()),
                "image": verify(ROOT),
                "duckdb": db.strip(),
                "duck_sha": digest((ROOT / "duckdb").read_bytes()),
                "limits": limits(),
            }
        ).decode(),
        flush=True,
    )
    for raw in sys.stdin:
        print(encode(trial(fixture, *json.loads(raw))).decode(), flush=True)


if __name__ == "__main__":
    main()
