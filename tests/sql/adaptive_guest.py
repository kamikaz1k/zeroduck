"""Run the native capacity checks on one CPU set in the Linux guest."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import sys

ROOT = Path.cwd()
GROUPS = 131072
SIZES = {"groups":59,"joins":92,"locality":6,"transforms":184}


def relation(paths):
    assert paths and not any("'" in p for p in paths)
    return "read_parquet([" + ",".join("'" + p + "'" for p in paths) + "])"


def command(case, name, cpus, budget=""):
    paths = case["paths"]
    sql = case["sql"]
    dimension = case.get("dim", "")
    if name not in ("duck", "ice"):
        return [ROOT/name, "--sql", sql, budget, dimension, *paths]
    if dimension:
        sql = sql.replace("FROM t JOIN", "FROM t t JOIN").replace("JOIN d ON", "JOIN d d ON")
        sql = sql.replace("JOIN d ", "JOIN " + relation([dimension]) + " ")
    sql = sql.replace("FROM t ", "FROM "+relation(paths)+" ")
    if name == "duck":
        config = f"SET threads={cpus}; SET memory_limit='3GiB'; SET temp_directory='{ROOT}/tmp'; SET max_temp_directory_size='2GiB';"
        return [ROOT/"duckdb", "-batch", "-bail", "-csv", "-noheader", "-nullvalue", "NULL",
                "-no-init", "-cmd", config, "-c", sql]
    return [ROOT/"iceblood", "--no-init", "--workers", str(cpus), "--memory", "3072",
            "--temp", ROOT/"tmp", "--mode", "csv", sql]


def check(case, name, status, out, err, reject=False):
    if name == "ice" and not status:
        header, newline, out = out.partition(b"\n")
        assert header and newline, "missing Iceblood CSV header"
    if reject:
        assert status == 2 and not out, (status, out[:150], err[:150])
        return
    assert status == 0, (status, out[:150], err[:300])
    if case.get("order"):
        pairs = []
        for row in out.splitlines(keepends=True):
            k,n = row.split(b",")
            pairs.append((-int(n), k == b"NULL", 0 if k == b"NULL" else int(k), row))
        if case["order"] == "ties":
            assert all(a[0] <= b[0] for a,b in zip(pairs,pairs[1:]))
        out = b"".join(p[3] for p in sorted(pairs))
    assert out.count(b"\n") == case["rows"] and hashlib.sha256(out).hexdigest() == case["sha"], (
        out.count(b"\n"), case["rows"], out[:150], out[-100:], err[:100])


def run(case, name, cpus, budget="", reject=False):
    if name == "stream":
        paths = case["paths"]
        payload = ("\n".join([str(len(paths)),*paths])+"\n").encode()
        args = [ROOT/name,"--sql",case["sql"],str(GROUPS),budget or "256",ROOT/"tmp"]
        p = subprocess.run(args, input=payload, capture_output=True, timeout=30)
    else:
        p = subprocess.run(command(case, name, cpus, budget), capture_output=True, timeout=30)
    check(case, name, p.returncode, p.stdout, p.stderr, reject)


def load(suite):
    os.chdir(ROOT)
    if suite=="transforms":
        t = ROOT/"transform"
        os.chdir(t)
        doc = json.loads(Path("transforms.json").read_text())
        for name, digest in doc["files"].items():
            assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest
        assert len({c["key"] for c in doc["cases"]}) == len(doc["cases"]) == SIZES[suite]
        return [dict(c, dim=c["dimension"],sql=c["template"], groups=c["rows"] if "group" in c["key"] else 0,
                     selected=131073 if c["key"].startswith("limit-") else 0) for c in doc["cases"]]
    doc = json.loads(Path(suite+".json").read_text())
    assert len({c["key"] for c in doc["cases"]}) == len(doc["cases"]) == SIZES[suite]
    for name, digest in doc["files"].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest
    return doc["cases"]


def limits(cases, name, cpus):
    # Fail before the first output byte even if a batch or a file has
    # already finished. A local file list and a direct query use the
    # same sorted-run writer. Replays apply only to the direct query.
    tests = 0
    def expect(key, budget, reject=True, broken=None):
        nonlocal tests
        c = cases[key]
        if broken is not None:
            c = dict(c,paths=[*c["paths"],broken])
        try:
            run(c,name,cpus,budget,reject)
        except AssertionError as exc:
            raise AssertionError((key,name,budget,reject,broken,exc)) from exc
        tests += 1
    if name in ("adaptive","general","stream"):
        expect("worker/10","1")
        expect("worker/10","3")
        expect("worker/10","16",False)
        expect("worker/10","32",broken="bad.parquet")
        expect("rank-131072-null/all","0",False)
    if name in ("adaptive","general"):
        for value in ("-1","0.5","1x","8796093022208","9223372036854775808",
                      ",1","1,","2,-1","1,1,1","0,18446744073709551616"):
            expect("runs-7/all",value)
        expect("runs-7/all","8796093022207,0",False)
        expect("restart/3","256,0")
        expect("restart/3","256,1",False)
        expect("restart/3","256,1",broken="bad.parquet")
    if name in ("adaptive","general","shared"):
        expect("output-next/groups-3","1")
        expect("output-next/groups-3","12")
        expect("output-next/groups-3","32,2",False)
        expect("build-next/groups","0,0")
        expect("build-next/groups","0,1")
        expect("build-next/groups","0,2",False)
        expect("build-next/groups","32,2",broken="bad.parquet")
        expect("keys-repeat/groups","0,0",False)
        expect("records-next/groups","0,1")
        expect("records-next/groups","0,2",False)
    if name.startswith("tiny"):
        # First 32 rows fit. A second wide attempt fails. Only the
        # uncommitted part is retried, and that failed attempt is charged.
        expect("fit-7/groups","0,0",False)
        expect("fit-8/groups","0,1")
        expect("fit-8/groups","0,2",False)
        expect("shrink/groups","16,9")
        expect("shrink/groups","16,10",False)
        expect("key-first/groups","16,11")
        expect("key-first/groups","16,12",False)
    return tests


def suite_tests(suite, images, cpus):
    cases = load(suite)
    results = {}
    for name in images:
        ok = refused = unsupported = 0
        for c in cases:
            tiny = name.startswith("tiny")
            if tiny and max(c["groups"], c.get("selected",0)) > 1024:
                continue
            try:
                if name=="stream" and "/inline-" in c["key"]:
                    # The file-list reader exclusively binds t.
                    run(c,name,cpus,reject=True)
                    unsupported += 1
                    continue
                run(c,name,cpus)
                ok += 1
                if name not in ("duck","ice") and suite != "transforms":
                    overflow = c["groups"] > (7 if tiny else GROUPS)
                    run(c,name,cpus,"0",overflow)
                    refused += int(overflow)
            except (AssertionError,subprocess.TimeoutExpired) as exc:
                raise AssertionError((suite,name,c["key"],exc)) from exc
        assert ok and (name.startswith("tiny") or ok+unsupported==SIZES[suite])
        results[name] = dict(matched=ok,zero_scratch_refusals=refused,unsupported=unsupported)
    return results


def cli(cases):
    # Exercise actual argv transport through the public CLI. A late
    # refusal must still return 2 with no CSV prefix.
    n = 0
    for key, scratch, replays, ok in [
            ("rank-131072-null/10",0,0,True),("restart/3",16,0,False),
            ("restart/3",16,1,True),("worker/10",1,1,False),
            ("build-next/groups",0,1,False),("build-next/groups",0,2,True),
            ("output-next/groups-3",0,2,False),("output-next/groups-3",32,2,True)]:
        q = cases[key]
        args = [ROOT/"zeroduck","-q",q["sql"],"--scratch-mib",str(scratch),"--max-replays",str(replays)]
        if q.get("dim"):
            args.extend(("--dimension",q["dim"]))
        p = subprocess.run([*args,"--",*q["paths"]],capture_output=True,timeout=30)
        check(q,"adaptive",p.returncode,p.stdout,p.stderr,not ok)
        n += 1
    for key in ("restart/3","output-next/groups-3"):
        q = cases[key]
        args = [ROOT/"zeroduck"]
        if q.get("dim"):
            args.extend(("--dimension",q["dim"]))
        p = subprocess.run([*args,*q["paths"]],input=(q["sql"]+"\n.quit\n").encode(),
                           capture_output=True,timeout=30)
        check(q,"adaptive",p.returncode,p.stdout,p.stderr)
        n += 1
    return n


def whole(cpus):
    # The launcher stages the already-audited controls as separate files.
    from audit import ADAPTIVE, IMAGES
    from cases import file_hash
    from collect import CAP
    mem = int((CAP/"memory.max").read_text())
    assert mem == 5*(1<<30)
    refs = ["duck"]
    if (ROOT/"iceblood").exists():
        refs.append("ice")
    else:
        print("Iceblood unmeasured, pinned archive unavailable offline.",file=sys.stderr)
    for key,path in (("duck","duckdb"),("ice","iceblood")):
        if key in refs:
            assert file_hash(ROOT/path)==IMAGES[key]
    assert file_hash(ROOT/"adaptive")==ADAPTIVE
    assert file_hash(ROOT/"stream")=="c89e1968a6212250c6bc318fa65f87fb22bdaeffcf0b0c1dc909fd59b4c33f33"
    groups = ["adaptive","general","tiny","tiny-general"]
    joins = [*groups,"shared","tiny-shared"]
    # Each manifest includes the input hashes, SQL bindings, ordered paths,
    # cardinalities and oracle answers. Pin coverage, not just the case count.
    manifests = {p:file_hash(ROOT/p) for p in ("groups.json","joins.json","transform/transforms.json")}
    images = {e:file_hash(ROOT/e) for e in [*joins,"stream"]}
    print(json.dumps(dict(reader=ADAPTIVE,cpus=cpus,memory=mem,references=refs,
                          manifests=manifests,images=images)),flush=True)
    for name,images in (("groups",[*groups,"stream"]),("joins",joins),("transforms",joins)):
        result = suite_tests(name,[*images,*refs],cpus)
        print(json.dumps(dict(suite=name,answers=result)),flush=True)
    cases = {c["key"]:c for suite in ("groups","joins") for c in load(suite)}
    (ROOT/"bad.parquet").write_bytes(b"PAR1\0PAR1")
    guards = {image:limits(cases,image,cpus) for image in [*joins,"stream"]}
    guards["cli"] = cli(cases)
    print(json.dumps(dict(guards=guards)),flush=True)


def main():
    if not __debug__:
        raise RuntimeError("The capacity tests require Python assertions")
    ap = argparse.ArgumentParser()
    ap.add_argument("suite", choices=["groups", "joins", "transforms", "all"])
    ap.add_argument("--cpus", type=int, default=4)
    ap.add_argument("--images", nargs="+", default=["adaptive", "general", "tiny", "tiny-general", "duck", "ice"])
    args = ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.sched_setaffinity(0, range(args.cpus))
    assert os.sched_getaffinity(0) == set(range(args.cpus))
    if args.suite=="all":
        whole(args.cpus)
    else:
        print(json.dumps(suite_tests(args.suite,args.images,args.cpus)),flush=True)


if __name__ == "__main__":
    main()
