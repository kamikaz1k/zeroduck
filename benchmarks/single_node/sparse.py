"""One preflight per engine. Only time fully matched cases, rechecking each answer."""
from collections import Counter
from pathlib import Path
import json
import os
import random
import subprocess
import sys

from audit import IMAGES, SPARSE
from cases import cases, command, file_hash, relation, require, validate
from collect import CAP, ENV, KEYS, SEED, WORK, event, one
from controls import PIN, SPACING, cases as spacing

NEW = WORK/".build/zeroduck-sparse"
CPUS = 4
ROUNDS = {"check":0, "time":12, "repeat":32}


def balanced(rounds, seed):
    """Rotate the four native images with equally frequent adjacent pairs."""
    require(rounds > 0 and rounds % 4 == 0, "use complete squares")
    rng = random.Random(seed)
    engines = ["zero", "duck", "ice", "new"]
    for _ in range(rounds // 4):
        rng.shuffle(engines)
        order = [[engines[(k+j)%4] for j in (0,1,3,2)] for k in range(4)]
        rng.shuffle(order)
        yield from order


def check_entrypoints():
    """Run the public launchers against the same packed readers as the checks below."""
    query = ("SELECT d.segment_id, count(*), sum(f.amount) FROM t f JOIN d "
             "USING(customer_id) GROUP BY 1 ORDER BY 1")
    for reader in ("external", "sparse", "text"):
        env = dict(ENV, ZERODUCK_SQL_READER=reader)
        for args, stdin in ((["-q", query], ""), ([], query+";\n.quit\n")):
            cmd = [WORK/"zeroduck", "--dimension", "examples/customer_segments.parquet",
                   *args, "examples/orders.parquet"]
            run = subprocess.run(cmd, cwd=WORK, env=env, input=stdin, text=True,
                                 capture_output=True, timeout=30)
            require(run.returncode == 0 and run.stdout == "10,2,100\n20,2,219\n30,1,NULL\n",
                    (reader, args, run))
    print("Verified the SQL CLI and prompt with external, sparse and text.", file=sys.stderr)


def transforms():
    os.chdir(WORK/"transform")
    doc = json.loads(Path("transforms.json").read_bytes())
    for name, sha in doc["files"].items():
        require(file_hash(name)==sha, "transformed input changed")
    for c in doc["cases"]:
        q = c["template"].replace("FROM t ", "FROM "+relation(c["paths"])+" ")
        q = q.replace("JOIN d ", "JOIN "+relation([c["dimension"]])+" ")
        yield dict(c,sql=q,suite="join")


def run(c, engine):
    cmd = command(WORK,c,"zero" if engine=="new" else engine,CPUS)
    if engine in ("zero","new"):
        cmd[0] = str(NEW if engine=="new" else WORK/".build/zeroduck-text")
    out, err = WORK/"out", WORK/"err"
    raw = one([WORK/"measure",str(CPUS),"-",out,err,*cmd])
    stats = dict(zip(KEYS,map(int,raw.split()),strict=True))
    if c.get("limit") and engine in ("zero","new"):
        require(stats["exit"]==2 and out.stat().st_size==0, (engine,c["key"],"expected clean refusal"))
        return dict(sha="refused")
    require(stats["exit"]==0, (engine, c["key"],stats["exit"],err.read_bytes()[:240]))
    sha, rows = validate(c,out.read_bytes(),engine)
    require(rows == c.get("rows",rows), "row count changed")
    return dict(sha=sha,rows=rows,wall=stats["wall_ns"],cpu=stats["cpu_us"],rss=stats["maxrss_kib"])


def timed(repeat):
    # The selected single-table executable bytes are identical. Time
    # all 18 existing joins and the frozen remappings in their entirety.
    for lock, category in ((SPACING,"spacing"),(WORK/"controls/offsets.json","translated")):
        for c in spacing(True,lock):
            if repeat and not c["key"].startswith(("dense-","span131072-","negative-","positive-")):
                continue
            yield dict(c,category=category)
    if repeat:
        return
    os.chdir("/store/parquet")
    from inventory import manifests
    refs, seen = manifests(), set()
    for c in cases(WORK):
        if c["suite"] == "join":
            for name in [*c["paths"],c["dimension"]]:
                p = Path(name).resolve()
                if p not in seen:
                    require(file_hash(p)==refs[p], f"changed input {name}")
                    seen.add(p)
            yield dict(c,category="archive")


def main(mode):
    rounds = ROUNDS[mode]
    images = dict(zero=WORK/".build/zeroduck-text",new=NEW,duck=WORK/"duckdb",ice=WORK/"iceblood")
    if mode=="check" and not images["ice"].exists():
        del images["ice"]
    expected = dict(IMAGES,zero=PIN,new=SPARSE)
    stamps = {k:file_hash(p) for k,p in images.items()}
    require(all(v==expected[k] for k,v in stamps.items()),"changed engine")
    mem = int((CAP/"memory.max").read_text())
    require(mem==5*2**30, "memory budget")
    event("begin",mode=mode,engines=stamps,cpus=CPUS,memory=mem,
          rounds=rounds,arch=os.uname().machine)
    if mode == "check":
        check_entrypoints()
    errors = []
    counts = Counter()
    for i,c in enumerate(transforms() if mode=="check" else timed(mode=="repeat")):
        checks = {}
        for engine in images:
            try:
                trial = run(c,engine)
                checks[engine] = trial["sha"]
            except ValueError as exc:
                if len(errors) < 8:
                    print(c["key"], engine, str(exc)[:300], (WORK/"out").read_bytes()[:120], file=sys.stderr)
                errors.append((c["key"],engine))
        if len(checks)!=len(images):
            continue
        counts[c.get("category","limit" if "limit" in c else "transforms")] += 1
        if mode=="check":
            continue
        trials = []
        for engines in balanced(rounds,SEED+i):
            trials.append({e:run(c,e) for e in engines})
        event("checked",category=c["category"],key=c["key"],sha=c["sha"],checks=checks,trials=trials)
        print(c["key"],"OK",file=sys.stderr,flush=True)
    event("end",passed=counts,failed=len(errors))
    require(not errors, (len(errors),errors[:5]))
    want = {"check":{"transforms":180,"limit":4}, "time":{"spacing":18,"translated":4,"archive":18},
            "repeat":{"spacing":4,"translated":4}}
    require(counts==want[mode],"incomplete run")


if __name__=="__main__":
    main(sys.argv[1])
