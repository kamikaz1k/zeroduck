"""Audit SQL text, result digests, binaries, schedules, list order and host traces."""
from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from statistics import geometric_mean, median
import csv
import io
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "benchmarks"))
sys.path.insert(1, str(ROOT / "benchmarks/vm"))
from vm.goal_report import EXPANDED, SUITE, audit_crossover
from vm.host_memory import files as snapshots, parse
from vm.paired_lists import ALTERNATE, alternate_oracle

OUT = ROOT / "benchmarks/results/sql"
V47 = "28edb8cf1e3c066f330be43dc1406c947771fa963993c51f03be1386b039bf0e"
DUCK = "d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627"
TIMER = "925ead931c4c2dab5dec8f7093ce171223e6786fb0d9a1eceba0ecd06d3b9bf0"
FIRST = "afda653081bd1f6ccd255b71677832b65500273c5aae20026c32bff1148779fa"
NEXT = "088d099335b7fbbe34ed5d54bc68cce8d8c8738fde5f2b971040cf6449a97966"
BASE = "2e5cc10b1b93ce0128150211915899ee422c79d7d60ae229726c373a34cf454f"
WORKERS = "02bc850daa299ee8928a3e300c170f37cf1f6d69bb65812598aa9ae8bf778b3d"
RELEASE = "4de0bc974a0ce1ee0512e68441bd04331fee748b6222476e6bde294371e7d8ca"
ACROSS = "7bb03dad158b29038287f3fed369b7cc6d24bb2f908bb5b7c67d4c60f90288f1"
SCALAR = "b242146c7c19582e72580122096a7d9924c353d5d456c8e083f9be7a5dc8dac3"
COUNTS = "739281163a9c32b2d56e5fb5b0f94cf9ed883d46ac6caf0fd8b25fa905e4c19f"
# Distinct executable identities. The first two have the same length.
BOUNDED = "8cd67b20ac38fdcf9e8f57ccb9611c93e155dc25eee928ce92425f2808a38921"
BUFFERED = "b6b6f4f7a2abbc151942f8616f14164e37f998ee26e4cf3eb56487b6093ef9e6"
DECODER = "6ec822a8dc02c9e0d25372bb0cd9adddc7843d1c9f8d92327cfef570bce9af1b"
SHARED = "16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63"
CASES = ROOT/"benchmarks/sql/cases.tsv"
OTHER = ROOT/"benchmarks/sql/other.tsv"
LABELS = {**EXPANDED,**ALTERNATE}
DIRECT = ("10", "01")
CROSS = ("120", "201", "012", "021", "210", "102")
AGGREGATE = ("0123", "1032", "2301", "3210", "0312", "1203", "2130", "3021",
             "0231", "1320", "2013", "3102", "0321", "1230", "2103", "3012",
             "0213", "1302", "2031", "3120", "0132", "1023", "2310", "3201")
DIAGNOSTIC = ("0123", "1032", "3201", "2310", "2130", "1203",
              "0321", "3012", "3102", "1320", "2031", "0213")


def contents(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def digest(s):
    return sha256(s.encode()).hexdigest()


def manifest():
    answers = {row["case"]:row["answer_sha256"] for row in contents(ROOT/"publication/queries.csv")}
    assert list(answers) == list(EXPANDED) and len(answers) == 18
    queries = defaultdict(dict)
    original = {}
    for line in CASES.read_text().splitlines():
        name, expected, q = line.split("\t")
        assert answers[name] == expected and q.endswith(";")
        assert name not in original and q.count(" FROM t")==1
        original[name] = q
        queries[name]["bound"] = digest(q)
    assert list(original) == list(answers)
    inputs = {}
    for p in (OUT.parent/"vm/files.sha256",OUT.parent/"arm-scan/apple-holdout.sha256"):
        for line in p.read_text().splitlines():
            checksum, path = line.split()
            if path.startswith(("taxi/", "hits/", "/tmp/holdout/")):
                assert path not in inputs and re.fullmatch("[0-9a-f]{64}",checksum)
                inputs[path] = checksum
    checked = (OUT/"inputs.log").read_text().splitlines()
    assert len(checked)==len(inputs)==140 and set(checked)=={s+": OK" for s in inputs}
    seen = set()
    for line in (OUT/"archive.tsv").read_text().splitlines():
        name,q,paths = line.split("\t")
        assert name in original and "archive" not in queries[name]
        files = paths.split(" ")
        assert q.startswith("SELECT ") and q.endswith(";") and len(files)==len(set(files))
        args="["+",".join("'"+f+"'" for f in files)+"]"
        assert q.count(args)==1 and q.count("read_parquet(")==1
        p = [f.removeprefix("/store/parquet/") for f in files]
        seen.update(p)
        assert set(p)=={s for s in inputs if Path(s).parent==Path(p[0]).parent}
        queries[name]["archive"]=digest(q)
        queries[name]["paths"]=digest(original[name].replace(" FROM t"," FROM read_parquet("+args+")",1))
    assert set(inputs)==seen and all(len(q)==3 for q in queries.values())
    return answers,queries


def other_manifest():
    reference=OUT.parent/"goal/alternate47.log"
    answers=alternate_oracle(reference)
    assert list(answers)==list(ALTERNATE)
    files=[f"/store/parquet/hits/{i}.parquet" for i in range(92,100)]
    inputs={line.split()[1]:line.split()[0] for line in (OUT.parent/"vm/files.sha256").read_text().splitlines()}
    assert reference.read_text().splitlines()[2:10]==[
        inputs[f.removeprefix("/store/parquet/")]+"  "+f for f in files]
    relation="read_parquet(["+",".join("'"+f+"'" for f in files)+"])"
    queries={}
    for line in OTHER.read_text().splitlines():
        label,expected,q=line.split("\t")
        assert label not in queries and expected==answers[label] and q.endswith(";")
        assert q.count(" FROM t")==1
        queries[label]=dict(other=digest(q.replace(" FROM t"," FROM "+relation)))
    assert list(queries)==list(answers)
    return answers,queries


@dataclass(frozen=True)
class Pair:
    run: str
    direction: str
    case: str
    trial: int
    order: str
    sql: int
    duck: int
    v47: int=0
    inclusive: int=0
    base: int=0
    across: int=0
    scalar: int=0
    decoder: int=0


def pressure(stem):
    path=stem.with_name(stem.name+"-host.csv")
    samples=contents(path)
    assert samples[0]["point"]=="start" and samples[-1]["point"]=="finish"
    assert set(x["point"] for x in samples[1:-1]) <= {"active"}
    assert len({x["cpus"] for x in samples})==1 and int(samples[0]["cpus"])>0
    if OUT in path.parents:
        assert samples[0]["cpus"]=="10"
    # UTC is truncated to seconds. A finish 0.32 s after the last poll
    # legitimately shares its timestamp. Enforce order on monotonic time.
    wall=[datetime.fromisoformat(x["utc"]) for x in samples]
    elapsed=[float(x["elapsed_s"]) for x in samples]
    assert elapsed[0]==0 and all(x<y for x,y in zip(elapsed,elapsed[1:]))
    assert all(x.tzinfo==timezone.utc for x in wall) and wall==sorted(wall)
    assert all(abs((when-wall[0]).total_seconds()-t)<=1.01 for when,t in zip(wall,elapsed))
    assert len({x["order"] for x in samples})==1
    loads=[float(x["load_1m"]) for x in samples]
    (page,before),(page2,after)=[parse(p.read_text()) for p in snapshots(path)]
    assert page==page2 and all(after[k]>=v for k,v in before.items())
    mb=lambda k: round((after[k]-before[k])*page/(1<<20),1)
    label=stem.relative_to(OUT).as_posix() if OUT in stem.parents else stem.name
    return dict(run=label, start=samples[0]["utc"], finish=samples[-1]["utc"],
                samples=len(loads), low=min(loads), high=max(loads), median=median(loads),
                swap_in_mib=mb("Swapins"), swap_out_mib=mb("Swapouts"))


def read(stem,source,design,direction,rounds,sha,answers,hashes):
    log=stem.with_suffix(".log").read_text().splitlines()
    rows=contents(stem.with_suffix(".csv"))
    plan={"cross":CROSS, "cross-lists":CROSS, "neutral":DIAGNOSTIC}.get(design,DIRECT)
    engines=("sql","duck","v47","inclusive")[:len(plan[0])]
    if design in ("change","counts","reached","join-control","join-baseline","compact-control"):
        plan=CROSS
        engines=("sql","duck","base")
        reference=BASE if design=="change" else RELEASE
        if design=="compact-control":
            assert source in ("archive","other")
            reference=BUFFERED
        elif design=="join-baseline":
            assert source in ("archive","other") and sha==BUFFERED
            reference=BOUNDED
        elif design=="join-control":
            assert source=="archive"
        elif design!="change":
            assert source=="archive" and sha==COUNTS
        assert log[5].split()[0]==reference and log[5].endswith("/base")
        del log[5]
    if design in ("aggregate","carry"):
        assert source=="archive" and sha==RELEASE
        plan=AGGREGATE if design=="aggregate" else DIAGNOSTIC
        engines=("sql","duck","across","scalar")
        assert log[5].split()[0]==ACROSS and log[5].endswith("/across")
        assert log[6].split()[0]==SCALAR and log[6].endswith("/scalar")
        del log[5:7]
    labels=list(answers) if design!="neutral" else ["report-Q9-100"]
    if direction == "reverse":
        labels.reverse()
    if design=="aggregate":
        # All permutations, with pairwise balance inside a round only.
        assert sorted(plan)==["".join(order) for order in permutations("0123")]
    elif len(engines)>2:
        audit_crossover(list(plan))
    assert rounds%len(plan)==0
    assert log[0]==f"SQL {source} {design} {direction} {rounds} | {' '.join(engines)} | {' '.join(plan)}"
    assert log[1].split()[0]==sha and log[1].endswith("/sql")
    assert log[2].split()[0]==V47 and log[2].endswith("/v47")
    assert log[3]==DUCK+"  ./duckdb"
    workload=OTHER if source=="other" else CASES
    assert log[4]==sha256(workload.read_bytes()).hexdigest()+"  /scripts/sql/"+workload.name
    assert log[5]=="v2.0.1 (Cyanoptera) 8d78114e90" and log[6]=="CLOCK_MONOTONIC "+TIMER
    checks=[]
    for case in labels:
        checks.extend([f"text {case} {hashes[case][source]}  -",f"answer {case} {answers[case]}"])
    assert log[7:-1]==checks and log[-1]==f"verified {len(labels)} statements",stem
    return schedule(rows,labels,plan,engines,direction,rounds,design,stem)


def schedule(rows,labels,plan,engines,direction,rounds,design,stem,initial=None):
    """Check query and engine order, including warmups, before pairing results."""
    assert list(rows[0])==["case","round","position","engine","us"]
    pairs=defaultdict(dict)
    order_key={}
    seats=[]
    warmup=initial or "".join(str(i) for i in range(len(engines)))
    for trial in range(rounds+1):
        order=warmup if trial==0 else plan[(trial-1)%len(plan)]
        order_key[trial]=" ".join(engines[int(i)] for i in order)
        seats.extend((trial,seat,engines[int(i)]) for seat,i in enumerate(order))
    if design in ("lists","cross-lists"):
        sequence=[(q,*s) for s in seats for q in labels]
    else:
        sequence=[(q,*s) for q in labels for s in seats]
    for row,expected in zip(rows,sequence,strict=True):
        assert None not in row and None not in row.values() and re.fullmatch("[0-9]+",row["us"])
        q,r,position,engine=expected
        assert (row["case"],int(row["round"]),int(row["position"]),row["engine"])==expected,(stem,row,expected)
        us=int(row["us"])
        assert us>0
        if r:
            pairs[q,r][engine]=us
    assert len(pairs)==rounds*len(labels) and all(len(p)==len(engines) for p in pairs.values())
    return [Pair(stem.name,direction,q,r,order_key[r],**p) for (q,r),p in pairs.items()]


def summarize(pairs, field="sql", reference="duck", labels=LABELS):
    a=lambda row:getattr(row,field)
    b=lambda row:getattr(row,reference)
    grouped=defaultdict(list)
    for p in pairs:
        grouped[p.case].append(p)
    queries={}
    for name in labels:
        if name not in grouped:
            continue
        cases=grouped[name]
        z=median(a(p) for p in cases)
        d=median(b(p) for p in cases)
        ratios=[b(p)/a(p) for p in cases]
        queries[name]=dict(label=labels[name], pairs=len(cases), z=z/1000, d=d/1000,
                           r=median(ratios), wins=sum(r>1 for r in ratios), delta=(d-z)/1000)
    assert queries.keys()==grouped.keys() and queries
    z=sum(p["z"] for p in queries.values())
    d=sum(p["d"] for p in queries.values())
    stats=dict(pairs=len(pairs), wins=sum(p["wins"] for p in queries.values()),
               count=len(queries), faster=sum(p["r"]>1 for p in queries.values()),
               double=sum(p["r"]>=2 for p in queries.values()),
               summed=d/z, geometric=geometric_mean(p["r"] for p in queries.values()),
               raw=sum(b(p) for p in pairs)/sum(a(p) for p in pairs),z=z,d=d)
    if len(queries)>1:
        for p in queries.values():
            p.update(without=(d-p["d"])/(z-p["z"]),share=p["delta"]/(d-z) if d!=z else 0)
    return stats, queries


def pass_totals(pairs,labels=EXPANDED,field="sql",reference="duck"):
    by_round=defaultdict(list)
    for p in pairs:
        by_round[p.run,p.trial].append(p)
    totals=[]
    for (run,r),rows in by_round.items():
        assert len(rows)==len(labels) and {p.case for p in rows}==set(labels)
        assert len({p.order for p in rows})==1 and len({p.direction for p in rows})==1
        ms=lambda field:sum(getattr(p,field) for p in rows)/1000
        totals.append(dict(run=run,trial=r,order=rows[0].order,direction=rows[0].direction,
                           z=ms(field),d=ms(reference),r=ms(reference)/ms(field)))
    return dict(passes=len(totals),median=median(p["r"] for p in totals),
                summed=sum(p["d"] for p in totals)/sum(p["z"] for p in totals),
                double=sum(p["r"]>=2 for p in totals), wins=sum(p["r"]>1 for p in totals),
                z=median(p["z"] for p in totals),d=median(p["d"] for p in totals),rows=totals)


def stats(pairs,field="sql",reference="duck"):
    return summarize(pairs,field,reference)[0]


def list_sensitivity(pairs):
    """Subtract measured calls only. This cannot predict a change in page residency."""
    records=[]
    values=pass_totals(pairs)
    for row in values["rows"]:
        group={p.case:p for p in pairs if (p.run,p.trial)==(row["run"],row["trial"])}
        assert set(group)==set(EXPANDED)
        def ms(field, exclude):
            return sum(getattr(x,field) for k,x in group.items() if k not in exclude)/1000
        url=group["google100"]
        out=dict(**row,query21_sql=url.sql/1000,query21_duck=url.duck/1000)
        for name,keys in (("no21",("google100",)),("no21_14",("google100","report-Q14-100"))):
            z,d=ms("sql",keys),ms("duck",keys)
            out.update({name+"_sql":z,name+"_duck":d,name+"_ratio":d/z})
        records.append(out)
    return records


def predecessor_controls(pairs, lists):
    """Preserve the actual six-order schedule, including the last warmup."""
    # Every block (one query or the complete list) has the same warmup
    # order, SQL then DuckDB then v47. The schedule never repeats an
    # engine at a round boundary. Each directed transition occurs 3 times.
    names=("sql","duck","v47")
    previous=names[-1]
    provenance={}
    for trial,order in enumerate(CROSS,1):
        for i in order:
            engine=names[int(i)]
            provenance[trial,engine]=previous
            previous=engine
    for engine in names:
        assert sorted(provenance[r,engine] for r in range(1,7))==sorted(
            next_name for next_name in names if next_name!=engine for _ in range(3))
    rows=[]
    for a,b in (("v47","v47"),("duck","sql"),("v47","sql"),("duck","v47")):
        trials=[r for r in range(1,7) if (provenance[r,"sql"],provenance[r,"duck"])==(a,b)]
        selected=[p for p in pairs if p.trial in trials]
        totals=pass_totals([p for p in lists if p.trial in trials])
        s=stats(selected)
        assert totals["passes"]==2*len(trials) and len(selected)==18*totals["passes"]
        rows.append(dict(before_sql=a,before_duck=b,rounds=" ".join(map(str,trials)),
                         pairs=len(selected),summed=s["summed"],geometric=s["geometric"],
                         raw=s["raw"],passes=totals["passes"],median_list=totals["median"],
                         all_lists=totals["summed"]))
    assert sum(row["pairs"] for row in rows)==len(pairs)
    return rows


def detailed(pairs):
    summary,queries=summarize(pairs)
    filters={
        "sql first":lambda p:p.order.index("sql")<p.order.index("duck"),
        "duck first":lambda p:p.order.index("duck")<p.order.index("sql"),
        "forward":lambda p:p.direction=="forward",
        "reverse":lambda p:p.direction=="reverse",
        "original 14":lambda p:p.case in SUITE,
        "without Q21":lambda p:p.case!="google100",
        "without Q21 and Q14":lambda p:p.case not in ("google100","report-Q14-100"),
    }
    cuts={label:stats([p for p in pairs if test(p)]) for label,test in filters.items()}
    runs={s:stats([p for p in pairs if p.run==s]) for s in dict.fromkeys(p.run for p in pairs)}
    return dict(summary=summary,queries=queries,cuts=cuts,runs=runs)


def csv_text(rows):
    rows=list(rows)
    f=io.StringIO(newline="")
    writer=csv.DictWriter(f,rows[0],lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in row.items()})
    return f.getvalue()


def measured_pairs(pairs):
    for p in pairs:
        # Exclude columns reserved for engines absent from a two-way run.
        yield dict(run=p.run, direction=p.direction, case=p.case, trial=p.trial,
                   order=p.order, sql=p.sql, duck=p.duck)


def release_proofs():
    image=b"".join(bytes.fromhex(" ".join(line.partition(";")[0] for line in
                    (ROOT/"engine/sql"/name).read_text().splitlines()))
                    for name in ("reader.hex","frontend.hex"))
    proof=json.loads((OUT/"release-proofs.json").read_text())
    assert proof["sha256"]==RELEASE==sha256(image).hexdigest()
    locations={"neutral_x4":[1977,1980],"neutral_x2":[1995,1998],"ascii_class":[352,366],
               "token_step":[464,469],"worker_gate":[2001,2006],"relocate":[1985,1987],
               "distinct_step":[2024,2033]}
    assert proof["zerolang"]=="0.17.0" and len(proof["proofs"])==len(locations)
    assert {r["name"]:r["pc"] for r in proof["proofs"]}==locations
    assert set(proof["emulation"])==set(locations)
    checks=fixtures=words=executions=0
    for r in proof["proofs"]:
        a,b=r["pc"]
        code=image[48816+a*4:48816+b*4]
        assert len(code)==(b-a)*4>0 and "sha256:"+sha256(code).hexdigest()==r["code_sha256"]
        assert r["verdict"]=="PROVED" and r["secondary"] and r["conditions"]>=2
        assert r["second_solver_agreed"]==r["conditions"] and not r["second_solver_ineligible"]
        emu=proof["emulation"][r["name"]]
        assert emu["executions"]==emu["cases"]==r["cases"] and not emu["writes"]
        assert emu["steps"]>=emu["cases"] and emu["exits"]==[
            "ret" if r["name"] in ("ascii_class","token_step") else str(b)]
        executions+=emu["executions"]
        checks+=r["conditions"]
        fixtures+=r["cases"]
        words+=b-a
    negative=proof["missing_all_defined_premise"]
    assert len(negative)==2 and all(r["verdict"]=="REFUTED" for r in negative)
    assert {r["name"]:r["code_sha256"] for r in negative}=={
        r["name"]:r["code_sha256"] for r in proof["proofs"] if r["name"].startswith("neutral_")}
    assert not proof["elf"]["ok"] and proof["elf"]["hardening"]["nx_stack"]
    assert proof["elf"]["code"]=="elf-inline-data" and proof["elf"]["offset"]==976
    return dict(proved=len(proof["proofs"]),checks=checks,fixtures=fixtures,executions=executions,
                words=words,elf=proof["elf"]["code"])


def audit(root=OUT, *, publish=False):
    # Don't write a single derived table until every campaign checks out.
    tables={}
    def csv_file(path, rows):
        assert path not in tables
        tables[path]=csv_text(rows)
    answers,hashes=manifest()
    assert json.loads((OUT/"proofs.json").read_text())["sha256"]==BASE
    traces=[]
    def batch(folder,stem,source,design,rounds,sha=BASE,direction=None,trace=True):
        pairs=[]
        for d in ([direction] if direction else ["forward","reverse"]):
            base=root/folder/(stem if direction else f"{stem}-{d}")
            spec=other_manifest() if source=="other" else (answers,hashes)
            part=read(base,source,design,d,rounds,sha,*spec)
            if trace:
                traces.append(pressure(base))
            pairs.extend(part)
        return pairs
    for source,direction,sha in [("bound","forward",FIRST),("archive","forward",NEXT),("paths","reverse",NEXT)]:
        batch("bringup",source+"-check",source,"check",0,sha,direction=direction,trace=False)
    first=batch("bringup","bound-cross","bound","cross",6,FIRST,trace=False)
    neutral=batch("bringup","neutral","paths","neutral",12,NEXT,direction="forward")
    cross=batch("crossover","archive-cross","archive","cross",6)
    data=dict(image=RELEASE,duckdb=DUCK,version="2.0.1",timer=TIMER,files=140,
              first=detailed(first),cross=detailed(cross),pressure=traces,
              first_v47=stats(first,"v47"),cross_v47=stats(cross,"v47"),
              cross_sql_vs_v47=stats(cross,"sql","v47"),
              neutral={f:median(getattr(p,f) for p in neutral)/1000 for f in ("duck","sql","v47","inclusive")})
    data["neutral"]["inclusive_over_defined"]=median(p.inclusive/p.v47 for p in neutral)
    _,controls = summarize(cross,"v47")
    for k,v in controls.items():
        data["cross"]["queries"][k]["v47"]=v["z"]
        data["cross"]["queries"][k]["sql_over_v47"]=median(p.sql/p.v47 for p in cross if p.case==k)
    cpu=defaultdict(list)
    shard_log=(root/"bringup/one-shard.log").read_text().splitlines()
    assert [line.split()[0] for line in shard_log]==[V47,BASE]
    for row in contents(root/"bringup/one-shard.csv"):
        if int(row["round"]):
            cpu[row["engine"]].append((float(row["user"])+float(row["system"]))*1000)
    assert set(cpu)=={"v47-defined","v47-all","sql-defined","sql-all"} and all(len(v)==24 for v in cpu.values())
    data["cpu"]={e:median(v) for e,v in cpu.items()}
    proof=json.loads((OUT/"worker-proofs.json").read_text())
    assert proof["sha256"]==WORKERS and len(proof["proofs"])==6
    assert all(x["verdict"]=="PROVED" for x in proof["proofs"])
    change=batch("change","archive-change","archive","change",6,WORKERS)
    changed=detailed(change)
    baseline,old=summarize(change,"base")
    speedup,ratios=summarize(change,"sql","base")
    for name,q in changed["queries"].items():
        q.update(base=old[name]["z"],gain=ratios[name]["r"],improved=ratios[name]["wins"])
    data.update(change=changed,prior=baseline,gain=speedup,previous=BASE,
                worker_image=WORKERS,proof=release_proofs())
    control=[]
    for i in (1,2,3):
        control+=batch("direct",f"archive-pairs-{i}","archive","pairs",8)
    control_lists=batch("direct","archive-lists","archive","lists",6)
    data.update(baseline=detailed(control),baseline_lists=pass_totals(control_lists))
    csv_file(root/"change.csv",[dict(case=k,**v) for k,v in changed["queries"].items()])
    csv_file(root/"baseline.csv",[dict(case=k,**v) for k,v in data["baseline"]["queries"].items()])
    csv_file(root/"baseline-lists.csv",data["baseline_lists"]["rows"])
    folder="workers"
    direct=[]
    campaigns=[]
    for i in (1,2,3):
        stem=f"archive-pairs-{i}"
        part=batch(folder,stem,"archive","pairs",8,data["image"])
        assert len(part)==288
        direct+=part
        campaigns.append(stats(part))
    data.update(direct=detailed(direct),campaigns=campaigns)
    series={}
    for p in direct:
        if p.run not in series:
            series[p.run]=summarize([x for x in direct if x.run==p.run])[1]
    data["series"]={case:[row[case]["r"] for row in series.values()] for case in EXPANDED}
    for name,q,files in (line.split("\t") for line in (OUT/"archive.tsv").read_text().splitlines()):
        data["direct"]["queries"][name].update(
            statement=re.sub(r"\[.*?\]", "[…]", q), files=len(files.split()))
    assert len(direct)==864
    whole=batch(folder,"archive-lists","archive","lists",6,data["image"])
    data["lists"]=pass_totals(whole)
    assert data["lists"]["passes"]==12
    sensitivity=list_sensitivity(whole)
    for source in ("bound","paths"):
        part=batch(source,source+"-pairs",source,"pairs",6,data["image"])
        data[source]=detailed(part)
    compared=batch("release-cross","archive-cross","archive","cross",6,RELEASE)
    sql=detailed(compared)
    cli,old=summarize(compared,"v47")
    relative,paired=summarize(compared,"sql","v47")
    for label,row in sql["queries"].items():
        row.update(positional=old[label]["z"],positional_speedup=old[label]["r"],
                   positional_over_sql=paired[label]["r"],faster_than_positional=paired[label]["wins"])
    data.update(release_cross=sql,positional=cli,relative=relative)
    passes=batch("release-cross","archive-cross-lists","archive","cross-lists",6,RELEASE)
    sensitivity.extend(list_sensitivity(passes))
    data.update(release_lists=pass_totals(passes),positional_lists=pass_totals(passes,field="v47"),
                relative_lists=pass_totals(passes,reference="v47"))
    data["predecessors"]=predecessor_controls(compared,passes)
    csv_file(root/"predecessors.csv",data["predecessors"])
    csv_file(root/"release-cross.csv",[dict(case=k,**v) for k,v in sql["queries"].items()])
    summary=[]
    for a,b in zip(data["release_lists"]["rows"],data["positional_lists"]["rows"],strict=True):
        assert (a["run"],a["trial"],a["d"])==(b["run"],b["trial"],b["d"])
        summary.append(dict(**a,v47=b["z"],duck_over_v47=b["r"],v47_over_sql=b["z"]/a["z"]))
    csv_file(root/"release-lists.csv",summary)
    extra=batch("other","other-pairs","other","pairs",8,RELEASE)
    extra_lists=batch("other","other-lists","other","lists",8,RELEASE)
    s,queries=summarize(extra)
    assert len(queries)==14 and len(extra)==224
    data["other"]=dict(summary=s,queries=queries,lists=pass_totals(extra_lists,ALTERNATE))
    csv_file(root/"other.csv",[dict(case=k,**v) for k,v in queries.items()])
    csv_file(root/"other-pairs.csv",measured_pairs(extra))
    csv_file(root/"other-lists.csv",data["other"]["lists"]["rows"])
    csv_file(root/"list-sensitivity.csv",sensitivity)
    csv_file(root/"pairs.csv",measured_pairs(direct))
    csv_file(root/"queries.csv",[dict(case=case,**v,sha256=answers[case]) for case,v in data["direct"]["queries"].items()])
    csv_file(root/"lists.csv",data["lists"]["rows"])
    csv_file(root/"pressure.csv",traces)
    for path,text in tables.items():
        if publish:
            path.write_text(text)
        else:
            assert path.read_text()==text, f"Regenerate {path.name} with --rebuild"
    return data


def snapshot():
    """Only embed fully audited SQL campaigns and controls."""
    full=json.loads((OUT/"summary.json").read_text())
    assert full==audit(), "Regenerate the SQL report"
    return full


def fresh(path):
    """Audit a new run of run.sh main without overwriting published results."""
    path=path.resolve()
    assert path.is_dir() and OUT not in (path,*path.parents), "Use a new local run directory"
    answers,hashes=manifest()
    entries=(path/"inputs.log").read_text().splitlines()
    assert len(entries)==140 and set(entries)==set((OUT/"inputs.log").read_text().splitlines())
    checks=release_proofs()
    pairs=[]
    lists=[]
    traces=[]
    campaigns=[]
    for i in range(1,5):
        design,rounds=("pairs",8) if i<=3 else ("lists",6)
        tag=f"archive-pairs-{i}" if i<=3 else "archive-lists"
        rows=[]
        for direction in ("forward","reverse"):
            stem=path/f"{tag}-{direction}"
            rows+=read(stem,"archive",design,direction,rounds,RELEASE,answers,hashes)
            traces.append(pressure(stem))
        if i<=3:
            campaigns.append(stats(rows))
            pairs.extend(rows)
        else:
            lists=rows
    result=dict(image=RELEASE,proof=checks,version="2.0.1",campaigns=campaigns,direct=detailed(pairs),
                lists=pass_totals(lists),pressure=traces)
    assert len(pairs)==864 and len(lists)==216
    return result


def main():
    ap=ArgumentParser(description=__doc__)
    mode=ap.add_mutually_exclusive_group()
    mode.add_argument("--run",type=Path,help="Audit a fresh run.sh main directory and save its own summary")
    mode.add_argument("--check",action="store_true",help="Recalculate all saved evidence without writing (default)")
    mode.add_argument("--rebuild",action="store_true",help="Rebuild the full release and all its controls")
    opts=ap.parse_args()
    if opts.run:
        data=fresh(opts.run)
    elif opts.rebuild:
        data=audit(publish=True)
    else:
        data=snapshot()
    for key in ("first","cross","baseline","change","direct","bound","paths","other","release_cross"):
        if key in data:
            s=data[key]["summary"]
            print(f"{key:9} {s['pairs']:3} pairs   summed {s['summed']:.4f}×   geometric {s['geometric']:.4f}×   "
                  f"raw {s['raw']:.4f}×   {s['wins']} wins")
    for i,s in enumerate(data.get("campaigns",[]),1):
        print(f"campaign {i} summed {s['summed']:.4f}×, geometric {s['geometric']:.4f}×")
    if "lists" in data:
        s=data["lists"]
        print(f"lists     {s['passes']} rounds   median {s['median']:.4f}×   total {s['summed']:.4f}×")
        if opts.rebuild or opts.run:
            path=(opts.run or OUT)/"summary.json"
            path.write_text(json.dumps(data,indent=2)+"\n")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable Python assertions")
    main()
