"""Fresh-process controls for the default SQL strategies and capacity fallbacks."""
import argparse
import itertools
import json
import os
from pathlib import Path
import random
import shutil
import statistics
import sys

from audit import ADAPTIVE, IMAGES, SPARSE
from cases import cases, command, digest, file_hash, relation, require, validate

ARCHIVE = {"groups": ("adgroups", "adcount"), "joins": ("join-nation10", "join-supplier10",
           "join-random-groups", "join-taxi-groups", "join-miss-groups")}
CONTROL = {"groups": ("stride-1/10","stride-4294967296/10","rank-131071-null/10",
                      "rank-131072/all","merge/17","worker/10","restart/all","signed-mix/10"),
           "joins": ("build-cap/groups", "build-next/groups", "output-next/groups-3",
                     "records-next/groups", "many-labels/groups")}
PINS = dict(baseline=SPARSE, adaptive=ADAPTIVE,
            general="fd1385052813c0066dd16ce2341513a19b4adb4eea31a7d6803ec51988c65751",
            shared="00b006c4e20940ea16599b4640c4d754afb69296cfe2412afe421a391239294c")
TWINS = {"baseline2":"baseline", "adaptive2":"adaptive"}


def inputs(lane, archive):
    import adaptive_guest as guest
    from collect import WORK
    from inventory import manifests
    os.chdir(WORK)
    if lane == "spacing":
        from controls import SPACING, cases as spacing
        for lock in (SPACING, SPACING.with_name("offsets.json")):
            for c in spacing(True,lock):
                yield dict(c,base=WORK)
        return
    if lane in CONTROL:
        data = {c["key"]:c for c in guest.load(lane)}
        chosen = list(CONTROL[lane])
        if lane == "groups":
            local = guest.load("locality")
            chosen.extend(c["key"] for c in local)
            data.update({c["key"]:c for c in local})
        for k in chosen:
            c = data[k]
            q = c["sql"].replace("FROM t ", "FROM "+relation(c["paths"])+" ")
            if "dim" in c:
                q = q.replace("JOIN d ", "JOIN "+relation([c["dim"]])+" ")
                c.update(suite="join", dimension=c["dim"], template=c["sql"])
            else:
                c.update(suite="single")
            yield dict(c,sql=q,base=WORK,old_limit=c.get("old_limit", c["groups"]>guest.GROUPS))
    if not archive:
        return
    os.chdir("/store/parquet")
    refs = manifests()
    refs[WORK/"orders.parquet"]="8c5d711d84ac1c189b69d0101a494d5a324fa38e1b81ed927798f4897e232d7e"
    source = cases(WORK)
    if lane == "groups":
        source = itertools.islice(source,19)
    keyed = {c["key"]:c for c in source}
    checked = set()
    for key in ARCHIVE.get(lane, keyed):
        c = keyed[key]
        for name in c["paths"]+([c["dimension"]] if c.get("dimension") else []):
            path = Path(name).resolve()
            if path not in checked:
                require(file_hash(path)==refs[path], name)
                checked.add(path)
        yield dict(c,base=Path.cwd())


def orders(engines, count, seed):
    # Each engine is first and last equally often. Mirror order within cycles.
    rng = random.Random(seed)
    seq = list(engines)
    for _ in range(count):
        rng.shuffle(seq)
        batch = []
        for i in range(len(seq)):
            t = seq[i:]+seq[:i]
            batch.extend((t,t[::-1]))
        rng.shuffle(batch)
        yield from batch


def run(c, name, cpus):
    from collect import WORK, KEYS, one
    os.chdir(c["base"])
    cmd = command(WORK,c,name if name in IMAGES else "zero",cpus)
    if name not in IMAGES:
        cmd[0] = WORK/name
    out, err = WORK/"out", WORK/"err"
    stats = one([WORK/"measure",str(cpus),"-",out,err,*cmd])
    s = dict(zip(KEYS,map(int,stats.split()),strict=True))
    if c.get("old_limit") and name=="baseline":
        require(s["exit"]==2 and out.stat().st_size==0, (name,c["key"],"old capacity guard"))
        return None
    require(s["exit"]==0, (name,c["key"],s["exit"],err.read_bytes()[:200]))
    sha,n = validate(c,out.read_bytes(),name)
    require(n==c.get("rows",n), (name,c["key"],n))
    return dict(sha=sha,rows=n,ns=s["wall_ns"],us=s["cpu_us"],rss=s["maxrss_kib"],
                outblocks=s["outblocks"],inblocks=s["inblocks"])


def startup():
    import collect
    root = collect.WORK
    policy = collect.read_env()
    require(policy["stamp"]==dict(IMAGES,zero=ADAPTIVE) and policy["memory"]==5<<30, "startup environment")
    def meta(p):
        return dict(bytes=p.stat().st_size,sha=file_hash(p))
    # Use exactly the ordinary cold-start harness and verify the private
    # binaries, support files, input and page residency during replay.
    print(json.dumps(dict(images={e:meta(p) for e,p in collect.binaries(root).items()},
                          support={p:meta(root/p) for p in ("zeroduck","table","engine/repl.sh")},
                          files={"fixtures/orders.parquet":meta(root/"orders.parquet")})),flush=True)
    collect.run(argparse.Namespace(mode="startup",cpus=1,rounds=24,only=None))


def main():
    from collect import WORK, read_env
    p = argparse.ArgumentParser()
    p.add_argument("lane",choices=["groups","joins","spacing","archive","startup"])
    p.add_argument("--cycles",type=int,default=1)
    p.add_argument("--cpus",type=int,choices=(1,4,8),default=4)
    p.add_argument("--synthetic",action="store_true")
    p.add_argument("--only",nargs="+",help="repeat a named subset, preserving case order")
    p.add_argument("--twins",action="store_true",help="also time two byte-identical copies as noise controls")
    a = p.parse_args()
    if a.lane=="startup":
        require(len(sys.argv)==2, "startup uses one CPU and 24 paired trials")
        return startup()
    require(__debug__ and a.cycles>=0 and (a.lane!="archive" or not a.synthetic),"invalid run")
    images = ["baseline","adaptive"]
    if a.twins:
        require(a.lane == "archive", "copies are for repeat measurements")
        for dest, src in TWINS.items():
            shutil.copy(WORK/src,WORK/dest)
        images.extend(TWINS)
    if a.lane != "archive":
        images.append("general")
    if a.lane in ("joins", "spacing"):
        images.append("shared")
    engines = images+list(IMAGES)
    versions = {n:file_hash(WORK/n) for n in images}
    env = read_env()
    require(versions=={name:PINS[TWINS.get(name,name)] for name in images} and env["stamp"]==dict(IMAGES,zero=ADAPTIVE)
            and env["memory"]==5*(1<<30) and env["arch"]=="aarch64", "environment")
    suite = list(inputs(a.lane, not a.synthetic))
    if a.only:
        suite = [c for c in suite if c["key"] in a.only]
        require(len(suite)==len(set(a.only))==len(a.only), "unknown or repeated case")
    require(suite and len(suite)==len({c["key"] for c in suite}), "empty or repeated case")
    def emit(**values):
        print(json.dumps(values,separators=(",",":")),flush=True)
    emit(start={k:v for k,v in vars(a).items() if k!="twins" or v},engines=versions,environment=env)
    for c in suite:
        pre = {name:run(c,name,a.cpus) for name in engines}
        rows = pre["adaptive"]["rows"]
        require(all(r is None or r["rows"]==rows for r in pre.values()), "preflight")
        c["rows"]=rows
        paths=c["paths"]+([c["dimension"]] if c.get("dimension") else [])
        emit(check=c["key"],sha=c["sha"],rows=rows,files=len(paths),
             bytes=sum(Path(n).stat().st_size for n in paths),
             sql=digest(c["sql"].replace(str(WORK),"local").encode()),
             engines={k:"match" if v else "refused" for k,v in pre.items()})
    for i,c in enumerate(suite):
        key=c["key"]
        tested=engines[1:] if c.get("old_limit") else engines
        times={e:[] for e in tested}
        seed=(12983 if a.twins else 9771)+i
        for num,order in enumerate(orders(tested,a.cycles,seed)):
            values={n:run(c,n,a.cpus) for n in order}
            for n,r in values.items():
                times[n].append(r["ns"])
            emit(key=key,trial=num,values=values)
        if a.cycles:
            med={k:round(statistics.median(v)/1e6,3) for k,v in times.items()}
            print(key,med,file=sys.stderr,flush=True)
    require(read_env()==env and versions=={n:file_hash(WORK/n) for n in images},"engine drift")
    emit(end=len(suite))


if __name__=="__main__":
    main()
