"""Check the full result before timing direct native Linux executables."""

import argparse
import csv
import io
import json
import math
from pathlib import Path
import shutil
import statistics
import sys

import adaptive
from audit import IMAGES
from cases import cases, command, digest, duck_args, file_hash, relation, require, validate
from collect import KEYS, WORK, one, read_env, set_pages
from external_cases import canonical

PRIOR = "0acfd7401169d498a99f25736c0e9a51b1ac166823f3814bc61748f02920f4b1"
ENGINES = ("before", "zero", "duck", "ice")


def report(**kw):
    print(json.dumps(kw, separators=(",", ":")), flush=True)


def run(c, name, flags=(), reject=False, cpus=4, cold=False):
    ref = name in IMAGES
    query = c["sql"]
    if "suite" not in c and ref:
        query = query.replace("FROM t", "FROM " + relation(c["paths"]))
    case = dict(c, suite=c.get("suite", "single"), sql=query)
    cmd = command(WORK, case, name if ref else "zero", cpus)
    if not ref:
        if name != "zero":
            cmd[0] = WORK / name
        cmd[1:1] = flags
    watch = case["suite"] == "probe"
    resident = [set_pages(path, cold) for path in (cmd[0], c["paths"][0])] if watch else []
    out, err = WORK / "out", WORK / "err"
    raw = one([WORK / "measure", str(cpus), c["paths"][0] if watch else "-", out, err, *cmd])
    stats = dict(zip(KEYS, map(int, raw.split()), strict=True))
    key = name, c["key"], flags
    data = out.read_bytes()
    if reject:
        require(stats["exit"] == 2 and not data, (key, stats, data[:80]))
        return dict(refused=True)
    require(stats["exit"] == 0, (key, stats, err.read_bytes()[:240]))
    if "suite" in c:
        sha, n = validate(c, data, name)
    else:
        rows = list(csv.reader(io.StringIO(data.decode(), newline=""), strict=True))
        if name == "ice":
            require(rows, "missing Iceblood header")
            rows = rows[1:]
        if c.get("order") == "int":
            require(rows == sorted(rows, key=lambda r: (-int(r[1]), r[0] == "NULL",
                    int(r[0]) if r[0] != "NULL" else 0)), (key, rows[:5]))
        if c.get("exact"):
            require(rows == c["exact"], (key, [row[:4] for row in rows[:3]]))
        result = canonical(rows)
        sha, n = result["sha"], result["rows"]
        require((sha, n) == (c["sha"], c["rows"]), (key, result, rows[:2], c["sha"]))
    return dict(sha=sha, rows=n, ns=stats["wall_ns"], us=stats["cpu_us"], rss=stats["maxrss_kib"],
                outblocks=stats["outblocks"], inblocks=stats["inblocks"],
                **(dict(open=stats["open_ns"], pages=resident) if watch else {}))


def check(a):
    manifest = json.loads((WORK / "checks.json").read_text())
    for path, source in manifest["files"].items():
        require(source["sha"] == file_hash(WORK / path), path)
    report(files=manifest["files"], short=file_hash(WORK / "short"))
    tested = total = spilled = 0
    for c in manifest["cases"]:
        key = c["key"]
        if a.only and key not in a.only:
            continue
        detail = {}
        for name in ENGINES:
            stats = run(c, name)
            if key in ("skew", "visible-skew") and name == "zero":
                detail["metrics"] = {"local_bytes": stats["outblocks"] * 512}
                size = detail["metrics"]["local_bytes"]
                require((7 << 20 <= size <= 9 << 20) if key == "skew" else (size <= 65536),
                        ("unexpected skew strategy", key, size))
            total += 1
        # The same native code at a one-block boundary. Each worker has to
        # respect the global byte cap. The CSV also contributes to outblocks.
        blocks = {}
        for mib in (0, 1, 32):
            result = run(c, "short", ["--max-replays", "0", "--scratch-mib", str(mib)])
            physical = result["outblocks"] * 512
            blocks[mib] = physical
            require(physical <= (mib << 20) + 65536, (key, mib, physical))
            if mib == 32 and key in ("unique", "mixed-g", "mixed-w"):
                require(physical > 1 << 20, ("missed spill path", key, physical))
                spilled += 1
            if key == "skew" and mib == 32:
                require(7 << 20 <= physical <= 9 << 20, ("per-partition spill bound", physical))
                spilled += 1
            total += 1
        tested += 1
        report(key=key, sql=digest(c["sql"].encode()), sha=c["sha"], rows=c["rows"],
               paths=c["paths"], output_bytes=blocks, checked=list(ENGINES), **detail)
        print(key, "matched", file=sys.stderr, flush=True)
    if not a.only:
        require((tested, total, spilled) == (20, 140, 4), "check count")
    report(tested=tested, total=total, witnessed_spill=spilled)


def stress_cases(only):
    require(shutil.disk_usage(WORK).free > 8 << 30, "guest headroom")
    for key in ("ordered", "permuted", "groups", "repeated", "larger"):
        if only and key not in only:
            continue
        grouped = key == "groups"
        n = {"groups": 34_600_000, "repeated": 8_500_013, "larger": 100_000_019}.get(key, 68_000_123)
        require(math.gcd(42_424_243, n) == 1 or key != "permuted", "not a permutation")
        files, hashes = [], []
        for part, count in enumerate([n] if grouped or key == "repeated" else [n, 250_003]):
            index = f"i*42424243%{n}" if key == "permuted" and part == 0 else "i"
            expr = f"({index}-{n // 2}) * 1000000007 AS k"
            if grouped:
                expr += ", (i%8000)-4000 AS g"
            path = f"scan-{part}.parquet"
            one(duck_args(WORK, 1) + ["-c", f"COPY (SELECT {expr} FROM range({count}) r(i)) "
                f"TO '{path}' (FORMAT parquet, COMPRESSION snappy, ROW_GROUP_SIZE 65536)"])
            files.append(path)
            hashes.append(dict(rows=count, bytes=Path(path).stat().st_size, sha=file_hash(path)))
        # One pass includes duplicates in different files, partitions and input batches.
        paths = files * (8 if key == "repeated" else 1)
        sql = "SELECT count(DISTINCT k) FROM t"
        answer = [(n,)]
        if grouped:
            sql = "SELECT g,count(DISTINCT k) n FROM t GROUP BY 1 ORDER BY n DESC,1"
            answer = [(i - 4000, n // 8000) for i in range(8000)]
        yield dict(key=key, files=hashes, paths=paths, sql=sql, order="int" if grouped else "",
                   **canonical(answer))
        for path in files:
            Path(path).unlink()


def benchmark(a):
    cold = a.mode == "startup"
    cpus = 1 if cold else 4
    opts = ["--scratch-mib", "1280"] if a.mode == "stress" else []
    if a.mode == "stress":
        source = stress_cases(a.only)
    elif cold:
        probe = next(cases(WORK))
        require(probe["suite"] == "probe" and file_hash(WORK / "orders.parquet")
                == "8c5d711d84ac1c189b69d0101a494d5a324fa38e1b81ed927798f4897e232d7e", "startup input")
        source = [probe]
    else:
        source = (c for c in adaptive.inputs("archive", True) if c["suite"] != "probe")
    keys = set()
    for c in source:
        key = c["key"]
        if a.only and key not in a.only:
            continue
        keys.add(key)
        preflight = {name: run(c, name, opts, cpus=cpus) for name in ENGINES}
        answers = {(r["sha"], r["rows"]) for r in preflight.values()}
        require(len(answers) == 1, (key, preflight))
        sha, n = answers.pop()
        report(check=key, files=c.get("files", len(c["paths"])), sql=digest(c["sql"].replace(str(WORK), "local").encode()),
               sha=sha, rows=n, inputs=len(c["paths"]), flags=opts, cpus=cpus)
        times = {name: [] for name in ENGINES}
        for num, order in enumerate(adaptive.orders(ENGINES, a.cycles, 64311 + len(keys))):
            values = {name: run(c, name, opts, cpus=cpus, cold=cold) for name in order}
            for name, r in values.items():
                require((r["sha"], r["rows"]) == (sha, n), (key, name, r))
                times[name].append(r["ns"])
            report(key=key, trial=num, values=values)
        if a.cycles:
            print(key, {name: round(statistics.median(t)/1e6, 3) for name, t in times.items()},
                  file=sys.stderr, flush=True)
    require(keys and (not a.only or set(a.only) == keys), "unknown workload")
    report(end=len(keys))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("check", "archive", "stress", "startup", "plans", "indexed"))
    parser.add_argument("--only", nargs="+")
    parser.add_argument("--cycles", type=int, default=1)
    args = parser.parse_args()
    env = read_env()
    require(env["os"] == "Linux" and env["arch"] == "aarch64" and env["memory"] == 5 << 30, env)
    require(env["stamp"] == {**IMAGES, "zero": file_hash(WORK / "bin/zeroduck")}, "changed reference")
    require(file_hash(WORK / "before") == PRIOR and args.cycles >= 0, "control identity")
    report(start=vars(args), environment=env, before=PRIOR)
    if args.mode == "check":
        check(args)
    elif args.mode == "indexed":
        from indexed_plans import check as indexed
        indexed(args, report)
    elif args.mode == "plans":
        from plan_cases import check_plans
        check_plans(args, report)
    else:
        benchmark(args)
    require(read_env() == env, "environment drift")


if __name__ == "__main__":
    main()
