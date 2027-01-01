"""Verify saved single-node receipts before calculating or publishing timings."""
from collections import Counter, defaultdict
import itertools
import json
import math
import re

from cases import BASE, EN, additional, digest, file_hash, require
from decode import checked_rows

ROOT = BASE.parent
OUTPUT = BASE/"results/single_node"
NAMES = {"zero":"ZeroDuck", "launcher":"./zeroduck", "duck":"DuckDB", "ice":"Iceblood"}
IMAGES = {
    "duck":"d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627",
    "ice":"da7b198951eeff262fa027b39280d5ef0a50ca22ca75789640141595cd6619b2",
}
BOTH = ("single", "join")
# Raw file stem, recording mode, CPUs, repetitions, case suites.
LANES = {
    "start72": ("startup", 1, 72, ("probe",)),
    "all8": ("queries", 8, 12, BOTH),
    "all1": ("queries", 1, 6, BOTH),
    "open8": ("resident", 8, 6, ("probe", *BOTH)),
    "entry8": ("entry", 8, 8, BOTH),
    "extra8": ("extra", 8, 6, ("extra",)),
}
SQL_FILES = ("sql/cases.tsv", "results/sql/archive.tsv", "sql/joins/cases.tsv",
             "sql/joins/answers.txt", "sql/other.tsv")
SOURCES = ("cases.py","collect.py","entrypoint.py","inventory.py","measure.c","resident.py")


def source_ids():
    return {**{name:file_hash(BASE/name) for name in SQL_FILES},
            **{name:file_hash(BASE/"single_node"/name) for name in SOURCES}}


def sha(s):
    return bool(re.fullmatch("[0-9a-f]{64}",s))


def expected():
    result = {"startup":("probe", digest(b"3,100\n"))}
    for line in (BASE/"sql/cases.tsv").read_text().splitlines():
        key, value, _ = line.split("\t")
        result[key] = ("single",value)
    for line in (BASE/"sql/joins/answers.txt").read_text().splitlines():
        key,value = line.split()
        result["join-"+key] = ("join",value)
    for c in additional():
        result[c["key"]] = ("extra",c["sha"])
    return result


def known_files():
    refs = {"fixtures/orders.parquet":file_hash(ROOT/"examples/orders.parquet")}
    for name,prefix in (("vm/files.sha256",""), ("arm-scan/apple-holdout.sha256",""),
                        ("sql-joins/timings/fixtures.sha256","fixtures/joins/")):
        for line in (BASE/"results"/name).read_text().splitlines():
            checksum, path = line.split()
            refs[prefix+path.removeprefix("/tmp/")] = checksum
    return refs


def check_inventory(inv, latest):
    policy = inv["policy"]
    require(policy["os"] == "Linux" and policy["arch"] == "aarch64"
            and policy["memory"] == 5 * 2**30 and policy["cpu_max"] == ["800000","100000"],
            "wrong machine budget")
    require(set(inv["images"]) == set(EN), "missing engine")
    for e,r in inv["images"].items():
        require(0 < r["executable"] <= r["load"] <= r["bytes"] and
                0 < r["stripped"] <= r["bytes"] and 0 < r["gzip"] <= r["bytes"],
                f"{e} invalid ELF sizes")
        require(policy["stamp"][e] == r["sha"] and sha(r["sha"]), "executable changed")
        if latest and e in IMAGES:
            require(r["sha"] == IMAGES[e], f"{e} release pin")
    require(set(inv["support"]) == {"zeroduck","table","engine/repl.sh"}, "launcher components")
    if latest:
        for path, info in inv["support"].items():
            require(file_hash(ROOT/path) == info["sha"] and (ROOT/path).stat().st_size == info["bytes"],
                    f"launcher drift {path}")
    files = inv["files"]
    refs = known_files()
    for p,r in files.items():
        require(r["sha"] == refs[p] and r["bytes"] > 0, f"input mismatch {p}")
    require(set(files) == {p for c in inv["cases"].values() for p in c["inputs"]}, "extra file")
    want = expected()
    require(set(want) == set(inv["cases"]), "suite membership")
    for k,c in inv["cases"].items():
        require(want[k] == (c["suite"],c["answer"]) and sha(c["sql"]), f"SQL or answer {k}")
        paths = c["inputs"]
        require(paths and len(set(paths)) == len(paths) and
                c["bytes"] == sum(files[p]["bytes"] for p in paths), f"file list {k}")
    for line in (BASE/"results/sql/archive.tsv").read_text().splitlines():
        name,sql,paths = line.split("\t")
        c = inv["cases"][name]
        require(c["sql"] == digest(sql.encode()) and
                c["inputs"] == [p.removeprefix("/store/parquet/").removeprefix("/tmp/")
                                for p in paths.split()], f"changed SQL {name}")
    for c in additional():
        require(inv["cases"][c["key"]]["sql"] == digest(c["sql"].encode()), "extra SQL")


def check_cache(r, inv):
    size = inv["policy"]["page"]
    engine = r["engine"]
    files = {"code":inv["images"]["zero" if engine=="launcher" else engine]["bytes"],
             "data":inv["files"]["fixtures/orders.parquet"]["bytes"]}
    if engine == "launcher":
        files.update({k:v["bytes"] for k,v in inv["support"].items()})
    require(set(files) == set(r["resident"]), "incomplete residency receipt")
    for k,n in files.items():
        total,present,retries = r["resident"][k]
        require(total == math.ceil(n/size) and present == (0 if r["mode"]=="cold" else total)
                and 0 <= retries < 100, "unverified cache state")


def check_order(trials, engines, entry):
    orders = [tuple(seats[i] for i in range(len(engines))) for seats in trials]
    require(all(set(order)==set(engines) for order in orders), "missing or duplicate engine")
    if entry:
        for start in range(0,len(orders),4):
            square = orders[start:start+4]
            require(all(set(col)==set(engines) for col in zip(*square)), "unbalanced positions")
            pairs = Counter(pair for row in square for pair in zip(row,row[1:]))
            require(pairs == Counter(itertools.permutations(engines,2)), "unbalanced neighbours")
    else:
        n = math.factorial(len(engines))
        for start in range(0,len(orders),n):
            require(len(set(orders[start:start+n])) == n, "incomplete order rotation")


def check_lane(stem, raw, inv):
    mode,cpu,reps,suites = LANES[stem]
    engines = list(EN) + (["launcher"] if mode in ("startup","entry") else [])
    rows = list(checked_rows(raw)) if mode=="resident" else raw
    head,tail = rows[0],rows[-1]
    require(head["event"] == "begin" and tail["event"] == "end" and
            head["start"] <= tail["end"], "partial measurement")
    require(head["policy"] == inv["policy"] and head["cpus"] == cpu and head["engines"] == engines
            and head["rounds"] == reps and head["mode"] == mode, "run policy")
    keys = [k for k,c in inv["cases"].items() if c["suite"] in suites]
    require(len(keys) == head["count"], "case count")
    bands = ("fresh","cold") if mode=="startup" else ("resident",) if mode=="resident" else ("fresh",)
    actual = {}
    grouped = defaultdict(list)
    current = None
    positions = {}
    for r in rows[1:-1]:
        k = r["key"]
        c = inv["cases"][k]
        require(r["sha"] == c["answer"] and r["rows"] > 0, f"{k} wrong result")
        if r["event"] == "checked":
            require(k not in actual and r["suite"] == c["suite"], "duplicate or wrong preflight")
            current = k
            actual[k] = r["rows"]
            positions[k] = {b:[{} for _ in range(reps)] for b in bands}
            continue
        require(r["event"] == "sample" and k == current and r["rows"] == actual[k], "unverified sample")
        b,i,j,e = r["mode"],r["repeat"],r["seat"],r["engine"]
        require(b in bands and e in engines and 0 <= i < reps and 0 <= j < len(engines)
                and j not in positions[k][b][i], "duplicate or invalid sample")
        positions[k][b][i][j] = e
        require(r["wall_ns"] > 0, "invalid time")
        if mode != "resident":
            require(r["exit"] == 0 and r["maxrss_kib"] > 0 and r["cpu_us"] > 0, "failed execution")
            if mode == "startup":
                check_cache(r,inv)
                require(0 < r["open_ns"] < r["wall_ns"], "invalid startup time")
            else:
                require(r["open_ns"] == 0 and not r["resident"], "unexpected page probe")
        grouped[k,b,e].append(r)
    require(list(actual) == keys, "wrong cases or order")
    for k in keys:
        for b in bands:
            trials = positions[k][b]
            require(all(len(t)==len(engines) for t in trials), "incomplete measurements")
            check_order(trials, engines, mode=="entry")
            require(trials == positions[k][bands[0]], "unpaired startup trials")
    return grouped


def pack(directory):
    return dict(schema=1, sources=source_ids(), inventory=json.loads((directory/"inventory.json").read_bytes()),
                trials={stem:list(map(json.loads,(directory/(stem+".jsonl")).read_bytes().splitlines()))
                        for stem in LANES})


def verify(bundle, latest=False):
    require(bundle["schema"] == 1 and set(bundle["trials"]) == set(LANES), "incomplete recording")
    if latest:
        require(bundle["sources"] == source_ids(), "benchmark inputs changed since measurement")
    inv = bundle["inventory"]
    check_inventory(inv, latest)
    intervals = []
    out = {}
    for stem in LANES:
        raw = bundle["trials"][stem]
        out[stem] = check_lane(stem,raw,inv)
        intervals.append((raw[0]["start"],raw[-1]["end"]))
    intervals.sort()
    require(all(a[1] <= b[0] for a,b in zip(intervals,intervals[1:])), "overlapping benchmarks")
    return out
