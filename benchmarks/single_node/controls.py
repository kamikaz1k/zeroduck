"""Run or replay the preregistered controls without selecting queries by speed."""
import argparse
import gzip
import json
import os
from pathlib import Path
from statistics import median
import subprocess
import time

from audit import IMAGES, OUTPUT, check_host
from cases import BASE, EN, digest, file_hash, relation, require
from report import ms

LOCK = BASE/"hosted/catalog.json"
TARGET = OUTPUT.parent/"holdout"
SPACING = BASE/"hosted/spacing.json"
PIN = "50a899f2cd4547e80e772ba1a09252e87fcc7a542f97b655343fc5e73194d107"
TRIALS = 12


def cases(verify_files=False, lock=LOCK):
    doc = json.loads(lock.read_bytes())
    for expected in doc["cases"]:
        layout, name = expected["layout"], expected["name"]
        files = doc["layouts"][layout]
        inputs = list(files["facts"])
        if "dimension" in files:
            inputs.append(files["dimension"])
        if verify_files:
            for f in inputs:
                require(file_hash(Path("controls")/f["file"])==f["sha"], "fixture changed")
        paths = ["controls/"+f["file"] for f in files["facts"]]
        query = expected["query"]
        sql = query.replace("FROM t ", "FROM "+relation(paths)+" ").replace("FROM t;", "FROM "+relation(paths)+";")
        item = dict(suite="single",key=layout+"/"+name, paths=paths,sha=expected["answer"],rows=expected["rows"])
        if "dimension" in files:
            d = "controls/"+files["dimension"]["file"]
            item.update(suite="join",template=query,dimension=d)
            sql = sql.replace("JOIN d ON", "JOIN "+relation([d])+" d ON")
        require("FROM read_parquet(" in sql and "JOIN d ON" not in sql, "unbound controls")
        yield dict(item,sql=sql)


def attempt(c, engine):
    from collect import sample
    try:
        r = sample(c,engine,4,"fresh")
        require(r["rows"]==c["rows"], "row count")
        return dict(state="ok", **{k:r[k] for k in ("sha","rows","wall_ns","cpu_us","maxrss_kib")})
    except subprocess.TimeoutExpired:
        return dict(state="timeout", reason="Exceeded 150 seconds")
    except ValueError as err:
        note = str(err)[:240]
        state = "failed"
        if "result mismatch" in note or "row count" in note:
            state = "mismatch"
        elif "unsupported" in note.lower() or "not supported" in note.lower():
            state = "unsupported"
        return dict(state=state,reason=note.replace(os.environ["W"],"<stage>"))


def collect(folder,lock):
    # Only the native measurement host imports the runner.
    from collect import CAP, SEED, read_env, schedule
    host = json.loads((folder/"host.json").read_bytes())
    check_host(host)
    require(sorted(os.sched_getaffinity(0))==host["allowed"] and
            int((CAP/"memory.swap.max").read_text())==0, "job limits")
    policy = read_env()
    require(policy["stamp"]==dict(IMAGES,zero=PIN), "binary drift from frozen protocol")
    require(policy["memory"]==5*2**30 and policy["cpu_max"]==["400000","100000"],"job budget")
    selected = list(cases(True,lock))
    rows = []
    start = int(time.time())
    for i,c in enumerate(selected):
        checks = {e:attempt(c,e) for e in EN}
        samples = []
        if all(r["state"]=="ok" for r in checks.values()):
            for order in schedule(EN,TRIALS,SEED+i):
                samples.append({e:attempt(c,e) for e in order})
        rows.append(dict(key=c["key"],sql=digest(c["sql"].encode()),preflight=checks,trials=samples))
        print(c["key"], [r["state"] for r in checks.values()], flush=True)
    require(read_env()==policy, "engine changed")
    result = dict(schema=1,host=host,policy=policy,inputs=file_hash(lock),cases=rows,
                  start=start,end=int(time.time()))
    (folder/"controls.json").write_text(json.dumps(result,separators=(",",":"))+"\n")


def check_result(row,c):
    state = row["state"]
    if state!="ok":
        require(state in {"unsupported","failed","mismatch","timeout"} and 0<len(row["reason"])<=240,
                "unclassified result")
        return False
    require(row["sha"]==c["sha"] and row["rows"]==c["rows"], "wrong control answer")
    require(all(type(row[k]) is int and row[k]>0 for k in ("wall_ns","cpu_us","maxrss_kib")),"invalid metrics")
    return True


def verify(raw,lock=LOCK):
    check_host(raw["host"])
    p = raw["policy"]
    require(raw["schema"]==1 and raw["inputs"]==file_hash(lock),"wrong protocol")
    require(p["arch"]=="aarch64" and p["os"]=="Linux" and p["memory"]==5*2**30
            and p["cpu_max"]==["400000","100000"] and p["stamp"]==dict(IMAGES,zero=PIN), "budget or image drift")
    require(0<raw["start"]<=raw["end"] and len(raw["cases"])==(18 if lock==SPACING else 30),
            "incomplete panel")
    out = []
    for c,r in zip(cases(lock=lock),raw["cases"],strict=True):
        require(c["key"]==r["key"] and digest(c["sql"].encode())==r["sql"], "control query changed")
        require(list(r["preflight"])==list(EN), "missing preflight")
        ok = [check_result(x,c) for x in r["preflight"].values()]
        trials=r["trials"]
        require(len(trials)==(TRIALS if all(ok) else 0), "partial or invalid timing")
        failures = {e:x for e,x in r["preflight"].items() if x["state"]!="ok"}
        if trials:
            from audit import check_order
            require(all(set(t)==set(EN) for t in trials), "missing or extra engine")
            check_order([dict(enumerate(t)) for t in trials],EN,False)
            for t in trials:
                for e,x in t.items():
                    if not check_result(x,c):
                        failures.setdefault(e,x)
        row = dict(key=c["key"],suite=c["suite"],files=len(c["paths"]),rows=c["rows"],
                   sql=c.get("template",c["sql"].replace(relation(c["paths"]),"t")), failures=failures)
        if not failures:
            row["wall"]={e:ms(median(t[e]["wall_ns"] for t in trials)) for e in EN}
        out.append(row)
    return dict(host=raw["host"],start=raw["start"],cases=out,
                timings=sum(TRIALS*len(EN) for x in out if not x["failures"]))


def replay(lock=LOCK):
    folder=TARGET/"spacing" if lock==SPACING else TARGET
    files=sorted((folder/"recordings").glob("*.json.gz"))
    require(files, "missing controls")
    runs=[]
    for p in files:
        body=p.read_bytes()
        r=verify(json.loads(gzip.decompress(body)),lock)
        require(p.name==str(r["start"])+".json.gz", "incorrect controls filename")
        runs.append(dict(r,receipt=digest(body)))
    return runs


def main():
    p=argparse.ArgumentParser(description=__doc__)
    cmd=p.add_mutually_exclusive_group(required=True)
    cmd.add_argument("--collect",type=Path)
    cmd.add_argument("--audit",type=Path)
    cmd.add_argument("--record",type=Path)
    cmd.add_argument("--check",action="store_true")
    p.add_argument("--run",type=int)
    p.add_argument("--spacing",action="store_true",help="Separate follow-up key mappings")
    a=p.parse_args()
    lock=SPACING if a.spacing else LOCK
    target=TARGET/"spacing" if a.spacing else TARGET
    if a.collect:
        collect(a.collect,lock)
        return
    if a.check:
        runs=replay(lock)
        require(json.loads((target/"history.json").read_bytes())==runs,"stale holdout")
        row=runs[-1]
    else:
        raw = (a.record or a.audit).read_bytes()
        row=verify(json.loads(raw),lock)
        if a.record:
            require(row["host"]["run"]==a.run, "unexpected run")
            folder=target/"recordings"
            folder.mkdir(exist_ok=True,parents=True)
            with (folder/(str(row["start"])+".json.gz")).open("xb") as f:
                f.write(gzip.compress(raw,mtime=0))
            (target/"history.json").write_text(json.dumps(replay(lock),indent=2)+"\n")
    for r in row["cases"]:
        print(r["key"], r.get("wall",r["failures"]))
    print(row["timings"],"matched, verified timings")
    if any(x["state"]=="mismatch" for r in row["cases"] for x in r["failures"].values()):
        raise SystemExit("control answers disagree, examine the recording")


if __name__=="__main__":
    main()
