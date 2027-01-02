"""Matched A07 receipts. No launcher, persistent service or warmed query cache."""

import json
import math
import shutil
import statistics
import sys
from pathlib import Path

import adaptive
import external_guest as pressure
from audit import ADAPTIVE, IMAGES
from cases import cases, command, digest, duck_args, file_hash, require, validate
from collect import KEYS, WORK, one, read_env, set_pages
from external_cases import canonical


def emit(**kw):
    print(json.dumps(kw, separators=(",", ":")), flush=True)


def input_set(lane):
    if lane == "archive":
        return [c for c in adaptive.inputs("archive", True) if c["suite"] != "probe"]
    if lane == "capacity":
        return [c for c in pressure.inputs() if c.get("timed")]
    return [next(cases(WORK))]


def start(c, name):
    cmd = command(WORK, c, name if name in IMAGES else "zero", 1)
    if name not in IMAGES:
        cmd[0] = WORK / name
    path = Path(c["paths"][0])
    code, data = set_pages(Path(cmd[0]), True), set_pages(path, True)
    out, err = WORK / "out", WORK / "err"
    values = one([WORK / "measure", "1", path, out, err, *cmd])
    s = dict(zip(KEYS, map(int, values.split()), strict=True))
    require(s["exit"] == 0 and 0 < s["open_ns"] < s["wall_ns"], (name, s))
    sha, n = validate(c, out.read_bytes(), name)
    return dict(
        sha=sha,
        rows=n,
        ns=s["wall_ns"],
        open=s["open_ns"],
        us=s["cpu_us"],
        rss=s["maxrss_kib"],
        outblocks=s["outblocks"],
        inblocks=s["inblocks"],
        code=code,
        data=data,
    )


def stress(a, env, images):
    # One physical capacity trial per engine. Keep the 68M rows in the
    # Linux guest only and remove them with the rest of the run directory.
    require(not a.only and a.cycles == 1 and shutil.disk_usage(WORK).free > 8 << 30, "stress headroom")
    text = a.lane == "labels"
    n = 160_001 if text else 68_000_123
    repeat = 81 if text else 250_003
    payload = []
    shuffled = a.lane == "permuted"
    # Permute only the large file. The repeated prefix and the signed key
    # multiset stay identical. Only physical order and compression change.
    multiplier = 42_424_243
    require(math.gcd(multiplier, n) == 1, "permutation")
    for part, count in enumerate([n, repeat]):
        index = (f"(i*{multiplier}%{n})" if shuffled and not part else "i") + f"-{n // 2}"
        path = f"distinct-{part}.parquet"
        expr = "lpad(i::VARCHAR,8,'0')||repeat('z',6136)" if text else f"({index}) * 1000000007"
        rg = 2048 if text else 65536
        statement = (
            f"COPY (SELECT {expr} AS k FROM range({count}) r(i)) "
            f"TO '{path}' (FORMAT parquet, COMPRESSION snappy, ROW_GROUP_SIZE {rg})"
        )
        one(duck_args(WORK, 1) + ["-c", statement])
        payload.append(dict(path=path, rows=count, bytes=Path(path).stat().st_size, sha=file_hash(path)))
    # The multiplier is nonzero, signed products cannot overflow and the
    # second file repeats a subset of the first. The answer follows directly.
    key = "wide-160k" if text else ("permuted-68m" if shuffled else "distinct-68m")
    c = dict(
        key=key,
        order=None,
        sql="SELECT count(DISTINCT k) FROM t;",
        paths=[p["path"] for p in payload],
        **canonical([(n,)]),
    )
    scratch = "2048" if text else "1280"
    limits = {"adaptive": scratch, "external": scratch, "bounded": scratch + ",0/1048576"}
    emit(start=vars(a), engines=images, environment=env, cpus=4, files=payload, case=c, limits=limits)
    values = {}
    for name in pressure.ENGINES:
        r = pressure.run(c, name, budget=limits.get(name))
        if name == "adaptive":
            require(r == dict(exit=2, error=""), r)
        else:
            require("sha" in r or (name in IMAGES and r.get("exit")), (name, r))
        values[name] = r
        print(name, r, file=sys.stderr, flush=True)
    require(read_env() == env and images == {k: file_hash(WORK / k) for k in images}, "engine drift")
    emit(values=values, end=1)


def benchmark(a, env):
    images = {"adaptive": ADAPTIVE, "external": file_hash(WORK / "external")}
    if a.lane in ("stress", "permuted", "labels"):
        return stress(a, env, images)
    if a.lane == "capacity":
        engines = pressure.ENGINES

        def run(c, name):
            r = pressure.run(c, name)
            if pressure.denied(c, name):
                require(r == dict(exit=2, error=""), (c["key"], r))
                return None
            return r
    elif a.lane == "archive":
        engines = (*images, *IMAGES)

        def run(c, name):
            return adaptive.run(c, name, 4)
    else:
        engines = (*images, *IMAGES)
        run = start
    suite = input_set(a.lane)
    if a.only:
        suite = [c for c in suite if c["key"] in a.only]
        require(len(suite) == len(set(a.only)), "unknown case")
    require(suite and a.cycles >= 0, "no cases")
    emit(start=vars(a), engines=images, environment=env, cpus=1 if a.lane == "startup" else 4)
    accepted = {}
    for c in suite:
        pre = {name: run(c, name) for name in engines}
        n = pre["external"]["rows"]
        require(all(r is None or (r["sha"], r["rows"]) == (c["sha"], n) for r in pre.values()), pre)
        c["rows"] = n
        paths = c["paths"] + ([c["dimension"]] if c.get("dimension") else [])
        approved = {k: "match" if v else "refused" for k, v in pre.items()}
        accepted[c["key"]] = [k for k, v in pre.items() if v]
        emit(
            check=c["key"],
            sha=c["sha"],
            rows=n,
            files=len(paths),
            bytes=sum(Path(p).stat().st_size for p in paths),
            sql=digest(c["sql"].replace(str(WORK), "local").encode()),
            engines=approved,
        )
    for i, c in enumerate(suite):
        k = c["key"]
        tested = accepted[k]
        times = {name: [] for name in tested}
        for num, order in enumerate(adaptive.orders(tested, a.cycles, 54870 + i)):
            r = {name: run(c, name) for name in order}
            for name, t in r.items():
                require((t["sha"], t["rows"]) == (c["sha"], c["rows"]), (k, name, t))
                times[name].append(t["ns"])
            emit(key=k, trial=num, values=r)
        if a.cycles:
            print(
                k,
                {name: round(statistics.median(t) / 1e6, 3) for name, t in times.items()},
                file=sys.stderr,
                flush=True,
            )
    require(read_env() == env and images == {k: file_hash(WORK / k) for k in images}, "engine drift")
    emit(end=len(suite))
