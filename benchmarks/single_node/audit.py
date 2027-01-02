"""Verify saved single-node receipts before calculating or publishing timings."""
from collections import Counter, defaultdict
import itertools
import json
import math
from pathlib import Path
import re

from cases import BASE, EN, additional, cases, digest, file_hash, require
from decode import checked_rows

ROOT = BASE.parent
OUTPUT = BASE/"results/single_node"
NAMES = {"zero":"ZeroDuck", "launcher":"./zeroduck", "duck":"DuckDB", "ice":"Iceblood"}
IMAGES = {
    "duck":"d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627",
    "ice":"da7b198951eeff262fa027b39280d5ef0a50ca22ca75789640141595cd6619b2",
}
TEXT = "50a899f2cd4547e80e772ba1a09252e87fcc7a542f97b655343fc5e73194d107"
SPARSE = "8460d4c30c236026f0ac73054a0a710a4114b0c060e8211e0fd17a782e05433a"
ADAPTIVE = "fdac4e0234db9c62eb8eb0dc9c1b48379294d3432042ce4ed621029b25fe3a64"
EXTERNAL = "9fca85b469c3834cd8fc11126fb9b7696af482d505fe024ae1104a8e673604ab"
NATIVE = "b2da5f8c38758ee228bc7b39def54b927c0379f5113c1242af385a99fd23241f"
TEXT_SCRIPTS = {
    "zeroduck": (11924,"a88cbfd787e04219bc276d935987c871e819f82cccd47d308dce91791be70047"),
    "table": (4861,"93546c62fee670388b8606a8f6b1b4d1f0a5b6dbbf4cedce2ab3d52389c829fc"),
    "engine/repl.sh": (2415,"01bc50e5166dd4d3b0c4be3bcef3fa007b5276808b3a6b47cb2a177789ac8d49"),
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
HOSTED = {name.replace("8","4"): (mode,min(4,cpu),n,suites)
          for name,(mode,cpu,n,suites) in LANES.items()}
PROFILES = {1: LANES, 2: HOSTED}
SQL_FILES = ("sql/cases.tsv", "results/sql/archive.tsv", "sql/joins/cases.tsv",
             "sql/joins/answers.txt", "sql/other.tsv")
SOURCES = ("cases.py","collect.py","inventory.py","measure.c","resident.py")


def source_ids(schema=1):
    ids = {**{name:file_hash(BASE/name) for name in SQL_FILES},
           **{name:file_hash(BASE/"single_node"/name) for name in SOURCES}}
    if schema == 2:
        for name in ("setup.sh","inputs.sh","measure.sh","requirements.txt"):
            ids["hosted/"+name] = file_hash(BASE/"hosted"/name)
    return ids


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


def check_inventory(inv, latest, cores=8):
    policy = inv["policy"]
    require(policy["os"] == "Linux" and policy["arch"] == "aarch64"
            and policy["memory"] == 5 * 2**30 and policy["cpu_max"] == [str(cores*100000),"100000"],
            "wrong machine budget")
    require(set(inv["images"]) == set(EN), "missing engine")
    for e,r in inv["images"].items():
        require(0 < r["executable"] <= r["load"] <= r["bytes"] and
                0 < r["stripped"] <= r["bytes"] and 0 < r["gzip"] <= r["bytes"],
                f"{e} invalid ELF sizes")
        require(policy["stamp"][e] == r["sha"] and sha(r["sha"]), "executable changed")
        if latest and e in IMAGES:
            require(r["sha"] == IMAGES[e], f"{e} release pin")
    scripts = {"engine/repl.sh"} if policy["stamp"]["zero"] == NATIVE else {"zeroduck","table","engine/repl.sh"}
    require(set(inv["support"]) == scripts, "unexpected support files")
    if latest:
        for path, info in inv["support"].items():
            expected_script = (TEXT_SCRIPTS[path] if policy["stamp"]["zero"]==TEXT else
                               ((ROOT/path).stat().st_size, file_hash(ROOT/path)))
            require((info["bytes"], info["sha"])==expected_script, f"launcher drift {path}")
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
    manifest = [Path("/tmp",p) if p.startswith("holdout/") else Path(p) for p in refs]
    suite = [*cases(Path("fixtures"), manifest), *additional()]
    require([c["key"] for c in suite] == list(inv["cases"]), "changed query order")
    for original in suite:
        name = original["key"]
        c = inv["cases"][name]
        paths = [*original["paths"]]
        if "dimension" in original:
            paths.append(original["dimension"])
        require(c["sql"] == digest(original["sql"].encode()), f"changed SQL {name}")
        require(c["inputs"] == [p.removeprefix("/store/parquet/").removeprefix("/tmp/")
                                for p in paths], f"changed ordered inputs {name}")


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


def check_lane(stem, raw, inv, profile=LANES):
    mode,cpu,reps,suites = profile[stem]
    legacy = inv["policy"]["stamp"]["zero"] not in (EXTERNAL, NATIVE)
    engines = list(EN) + (["launcher"] if legacy and mode in ("startup","entry") else [])
    require(len(raw)>=3 and raw[0].get("event")=="begin" and raw[-1].get("event")=="end",
            "partial measurement")
    four = mode=="resident" and profile is HOSTED
    rows = list(checked_rows(raw, 4 if four else 2)) if mode=="resident" else raw
    head,tail = rows[0],rows[-1]
    require(head["event"] == "begin" and tail["event"] == "end" and
            head["start"] <= tail["end"], "partial measurement")
    require(head["policy"] == inv["policy"] and head["cpus"] == cpu and head["engines"] == engines
            and head["rounds"] == reps and head["mode"] == mode, "run policy")
    keys = [k for k,c in inv["cases"].items() if c["suite"] in suites]
    require(len(keys) == head["count"], "case count")
    bands = ("fresh","cold") if mode=="startup" else ("resident",) if mode=="resident" else ("fresh",)
    if four:
        bands = (1,2,3,4)
    actual = {}
    grouped = defaultdict(list)
    current = None
    pending = []
    positions = {}
    for r in rows[1:-1]:
        k = r["key"]
        c = inv["cases"][k]
        require(r["sha"] == c["answer"] and r["rows"] > 0, f"{k} wrong result")
        if r["event"] == "checked":
            require(not pending, "interrupted session")
            require(k not in actual and r["suite"] == c["suite"], "duplicate or wrong preflight")
            current = k
            actual[k] = r["rows"]
            positions[k] = {b:[{} for _ in range(reps)] for b in bands}
            continue
        require(r["event"] == "sample" and k == current and r["rows"] == actual[k], "unverified sample")
        b,i,j,e = r["mode"],r["repeat"],r["seat"],r["engine"]
        if four:
            require(b == "resident", "invalid session mode")
            b = r["request"]
            if not pending:
                pending = [(e,i,j,t) for t in bands]
            require(pending.pop(0)==(e,i,j,b), "broken request sequence")
        require(b in bands and e in engines and 0 <= i < reps and 0 <= j < len(engines)
                and j not in positions[k][b][i], "duplicate or invalid sample")
        positions[k][b][i][j] = e
        require(type(r["wall_ns"]) is int and r["wall_ns"] > 0, "invalid time")
        if mode != "resident":
            require(r["exit"] == 0 and r["maxrss_kib"] > 0 and r["cpu_us"] > 0, "failed execution")
            if mode == "startup":
                check_cache(r,inv)
                require(0 < r["open_ns"] < r["wall_ns"], "invalid startup time")
            else:
                require(r["open_ns"] == 0 and not r["resident"], "unexpected page probe")
        grouped[k,b,e].append(r)
    require(not pending and list(actual) == keys, "wrong cases or order")
    for k in keys:
        for b in bands:
            trials = positions[k][b]
            require(all(len(t)==len(engines) for t in trials), "incomplete measurements")
            check_order(trials, engines, mode=="entry")
            require(trials == positions[k][bands[0]], "unpaired startup trials")
    return grouped


def stems(schema, image):
    # Only archived profiles recorded the shell in startup and a separate query lane.
    return [s for s in PROFILES[schema] if image not in (EXTERNAL, NATIVE) or not s.startswith("entry")]


def pack(directory, schema=1):
    inv = json.loads((directory/"inventory.json").read_bytes())
    result = dict(schema=schema, sources=source_ids(schema), inventory=inv,
                  trials={stem:list(map(json.loads,(directory/(stem+".jsonl")).read_bytes().splitlines()))
                          for stem in stems(schema, inv["policy"]["stamp"]["zero"])})
    if schema==2:
        result["host"] = json.loads((directory/"host.json").read_bytes())
    return result


def check_host(host):
    require(set(host)=={"run","attempt","commit","model","image","label","allowed","swap","runner"}
            and host["label"]=="ubuntu-24.04-arm" and host["runner"]=="github-hosted"
            and host["allowed"]==list(range(4)) and host["swap"]==0, "unexpected runner or limits")
    require(all(type(host[k]) is int and host[k]>0 for k in ("run","attempt"))
            and re.fullmatch("[0-9a-f]{40}",host["commit"])
            and re.fullmatch(r"[\w .()+/@-]{1,120}",host["model"])
            and re.fullmatch(r"[0-9.]+",host["image"]), "invalid VM metadata")


def verify(bundle, latest=False):
    schema = bundle["schema"]
    image = bundle["inventory"]["policy"]["stamp"]["zero"]
    require(schema in PROFILES and set(bundle["trials"]) == set(stems(schema, image)), "incomplete recording")
    if schema==2:
        check_host(bundle["host"])
    if latest:
        require(bundle["sources"] == source_ids(schema), "benchmark inputs changed since measurement")
        require(image == NATIVE, "current reader pin")
    inv = bundle["inventory"]
    check_inventory(inv, latest, 4 if schema==2 else 8)
    intervals = []
    out = {}
    for stem in stems(schema, image):
        raw = bundle["trials"][stem]
        grouped = check_lane(stem,raw,inv,PROFILES[schema])
        if stem=="open4":
            for request in range(1,5):
                name = stem if request==2 else f"request{request}"
                out[name] = {k:v for k,v in grouped.items() if k[1]==request}
        else:
            out[stem] = grouped
        intervals.append((raw[0]["start"],raw[-1]["end"]))
    intervals.sort()
    require(all(a[1] <= b[0] for a,b in zip(intervals,intervals[1:])), "overlapping benchmarks")
    return out
