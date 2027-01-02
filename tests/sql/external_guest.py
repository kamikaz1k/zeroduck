"""Validate native bounded and in-memory SQL under the same Linux resource limits."""

import argparse
import csv
import io
import json
import subprocess
import sys

from audit import ADAPTIVE, IMAGES, NATIVE
from cases import command, file_hash, relation, require
from collect import KEYS, WORK, one, read_env
from external_cases import canonical

ENGINES = ("adaptive", "external", "bounded", "duck", "ice")


def inputs():
    manifest = json.loads((WORK / "external.json").read_text())
    for name, source in manifest["files"].items():
        require(file_hash(WORK / name) == source["sha"], name)
    yield from manifest["cases"]


def run(c, name, cpus=4, budget=None):
    ref = name in IMAGES
    sql = c["sql"].replace("FROM t", "FROM " + relation(c["paths"]))
    case = dict(c, sql=sql if ref else c["sql"], suite="single")
    cmd = command(WORK, case, name if ref else "zero", cpus)
    if not ref:
        cmd[0] = WORK / ("external" if name == "bounded" else name)
        if budget is None:
            budget = (
                ("256,0/1048576" if c.get("timed") or c["key"] == "union-all" else "256,0/17")
                if name == "bounded"
                else ""
            )
        cmd[3] = budget
    out, err = WORK / "out", WORK / "err"
    stats = one([WORK / "measure", str(cpus), "-", out, err, *cmd])
    s = dict(zip(KEYS, map(int, stats.split()), strict=True))
    data = out.read_bytes()
    if s["exit"]:
        require(not data, (name, c["key"], "partial answer", data[:100]))
        return dict(exit=s["exit"], error=err.read_text(errors="replace")[:180])
    rows = list(csv.reader(io.StringIO(data.decode("utf-8"), newline=""), strict=True))
    if name == "ice":
        require(len(rows) > 0, "missing header")
        rows = rows[1:]
    if c["order"]:

        def key(row):
            if c["order"] == "int":
                return -int(row[-1]), row[0] == "NULL", int(row[0]) if row[0] != "NULL" else 0
            return -int(row[-1])

        require(sorted(rows, key=key) == rows, (name, c["key"], "order", rows[:5]))
    result = canonical(rows)
    require(result == dict(sha=c["sha"], rows=c["rows"]), (name, c["key"], result, rows[:3], rows[-2:]))
    return dict(
        **result,
        ns=s["wall_ns"],
        us=s["cpu_us"],
        rss=s["maxrss_kib"],
        outblocks=s["outblocks"],
        inblocks=s["inblocks"],
    )


CONTROLS = {
    "bytes": ["bytes", "by-byte", "by-byte-freq", "by-filter-freq", "composite"],
    "pairs": ["by-int", "by-byte", "composite"],
    "canonical": ["by-int"],
    "union": ["by-int"],
    "rank": ["by-byte-freq", "by-many", "by-many-freq"],
}


def denied(c, name):
    return (c.get("old_limit") and name == "adaptive") or (
        (c.get("width_limit") or c.get("plan_limit")) and name not in IMAGES
    )


def expect(c, name, budget=None, reject=False):
    try:
        result = run(c, name, budget=budget)
        if reject:
            require(result == dict(exit=2, error=""), ("unexpected acceptance or exit", result))
        else:
            require("sha" in result, ("not an answer", result))
    except Exception as error:
        raise ValueError((name, c["key"], budget, reject, error)) from error


def check_cli(cases):
    """Each case must pass the public ELF and the archived shell control."""
    require(file_hash(WORK / "native") == NATIVE, "different standalone executable")
    tested = 0
    for key, options, ok in [
        ("integers", ["--spill-rows", "1"], True),
        ("by-byte", ["--scratch-mib", "64", "--spill-rows", "257"], True),
        ("producer", ["--max-replays", "0", "--scratch-mib", "32", "--spill-rows", "1048576"], True),
        ("producer", ["--max-replays", "0"], False),
        ("producer", ["--max-replays", "1", "--scratch-mib", "32"], True),
        ("producer", ["--scratch-mib", "0"], False),
        ("bytes", ["--spill-rows", "1", "--scratch-mib", "0"], False),
        ("by-byte", ["--spill-rows", "0"], False),
        ("bytes", ["--spill-rows", "1", "--dimension", "orders.parquet"], False),
        ("by-byte", ["--spill-rows", "1048577"], False),
        ("by-int", ["--spill-rows", "2", "--spill-rows", "2"], False),
        ("bytes", ["--spill-rows", "1", "--files-from", "-"], False),
    ]:
        c = cases[key]
        for entry in ("native", "zeroduck"):
            p = subprocess.run(
                [WORK / entry, *options, "-q", c["sql"], "--", *c["paths"]],
                capture_output=True,
                check=False,
                timeout=30,
                stdin=subprocess.DEVNULL,
            )
            if ok:
                require(p.returncode == 0 and not p.stderr, (entry, key, options, p.returncode, p.stderr))
                rows = csv.reader(io.StringIO(p.stdout.decode(), newline=""), strict=True)
                require(canonical(rows) == dict(rows=c["rows"], sha=c["sha"]), (entry, key, options))
            else:
                require(p.returncode == 2 and not p.stdout, (entry, key, options, p.returncode, p.stdout[:100]))
        tested += 1
    print(f"{tested} CLI argument and policy checks passed without timing.")
    return tested


def check(only=None):
    cases = {c["key"]: c for c in inputs()}
    require(len(cases) == 61 and not (set(only or []) - cases.keys()), "case set")
    checks = denials = 0
    errors = []
    for key, c in cases.items():
        if only and key not in only:
            continue
        for name in ENGINES:
            reject = bool(denied(c, name))
            try:
                expect(c, name, reject=reject)
            except ValueError as error:
                errors.append(str(error))
                print(str(error)[:300], file=sys.stderr, flush=True)
                continue
            denials += reject
            checks += 1
        if not errors:
            print(key, "ok", flush=True)
    require(not errors, errors)
    for name, keys in CONTROLS.items():
        for key in keys:
            if only and key not in only:
                continue
            c = cases[key]
            for budget, reject in (("0", True), ("64,0", True), ("64,1", False)):
                expect(c, name, budget, reject)
                denials += reject
                checks += 1
            print(name, key, "replay and denial ok", flush=True)
    if only:
        return
    for key in ("producer", "union", "probe-4097"):
        for budget in ("0", "128,0", "128,1"):
            reject = budget != "128,1"
            expect(cases[key], "external", budget, reject)
            denials += reject
            checks += 1
    for budget in (
        "-1",
        "256/3",
        "256,/3",
        "256,0/",
        "1,0/-4",
        "0,1/1",
        "2,0/0",
        "1,0/1048577",
        "2,1/7x",
        "2,1/3/4",
        "2,1,3",
        "2,1/9223372036854775808",
    ):
        expect(cases["bytes"], "external", budget, True)
        denials += 1
        checks += 1
    for sql in (
        "SELECT count(*) FROM t;",
        "SELECT k,count(*) FROM t GROUP BY 1;",
        "SELECT sum(k) FROM t;",
    ):
        expect(dict(cases["integers"], sql=sql), "external", "16,0/1", True)
        denials += 1
        checks += 1
    for key, budget, reject in (
        ("producer", "1", True),
        ("union-all", "5,0/16384", True),
        ("label-pages", "16,0/7", True),
        ("bytes", "128,0/1", False),
        ("fit", "0", False),
        ("by-int", "0,0", False),
        ("producer", "32,0/997", False),
        ("probe-4096", "0,0", False),
    ):
        expect(cases[key], "external", budget, reject)
        denials += reject
        checks += 1
    for key in ("by-int", "by-byte", "composite", "bytes", "producer"):
        c = cases[key]
        broken = dict(c, paths=c["paths"] + ["damaged.parquet"])
        expect(broken, "external", "128,0/997", True)
        denials += 1
        checks += 1
    cli_checks = check_cli(cases)
    print(
        f"{checks} native checks including {denials} expected denials with no output. "
        "Validated exact answers against independent oracles on all three engines."
    )
    print(
        json.dumps(
            dict(
                reader=file_hash(WORK / "external"),
                cases=len(cases),
                checks=checks,
                cli_checks=cli_checks,
                denials=denials,
                manifest=file_hash(WORK / "external.json"),
                probes={name: [k for k, c in cases.items() if denied(c, name)] for name in ENGINES},
            ),
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    csv.field_size_limit(4 << 20)
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "lane", choices=["check", "capacity", "archive", "startup", "stress", "permuted", "labels"]
    )
    parser.add_argument("--only", nargs="+")
    parser.add_argument("--cycles", type=int, default=1)
    a = parser.parse_args()
    env = read_env()
    require(
        __debug__
        and env["arch"] == "aarch64"
        and env["memory"] == 5 << 30
        and env["stamp"] == dict(IMAGES, zero=file_hash(WORK / "external"))
        and file_hash(WORK / "adaptive") == ADAPTIVE,
        "benchmark environment",
    )
    if a.lane == "check":
        check(a.only)
    else:
        from external import benchmark

        benchmark(a, env)
