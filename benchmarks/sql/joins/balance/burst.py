"""Two independent clients sharing the guest CPU budget."""
from collections import Counter
from statistics import median, quantiles
from pathlib import Path

HERE=Path(__file__).resolve().parent
OBSERVER="3c334b176731458208bc1481fadeb8a2cf3c8b628a42a092879629184529ac01"
CASES=("taxi-multi","lineitem-groups","clickbench","supplier10")
POOLS=("shared8","shared4","split4")


def parse_batch(rows):
    assert len(rows)==2
    begin=[int(r["start_ns"]) for r in rows]
    end=[int(r["finish_ns"]) for r in rows]
    calls=[int(r[k]) for r in rows for k in ("q1_ns","q2_ns")]
    cpu=[int(r[k]) for r in rows for k in ("cpu1_ns","cpu2_ns")]
    assert all(t>0 for t in calls+cpu) and min(begin)>=0
    for i in range(2):
        assert sum(calls[2*i:2*i+2])<=end[i]-begin[i]
    wall=max(end)-min(begin)
    assert 0<sum(cpu)<=8*wall+2000000
    return dict(ms=wall/1e6,cpu=sum(cpu)/1e6,busy=sum(cpu)/wall,
                start_gap=abs(begin[0]-begin[1])/1e6,
                finish_gap=abs(end[0]-end[1])/1e6,
                finish_fraction=abs(end[0]-end[1])/wall,
                overlap=max(0,min(end)-max(begin))/wall,
                calls=[t/1e6 for t in calls])


def stats(samples):
    durations=[v["ms"] for v in samples]
    calls=[t for v in samples for t in v["calls"]]
    return dict(ms=median(durations),cpu=median(v["cpu"] for v in samples),
                busy=sum(v["cpu"] for v in samples)/sum(durations),
                first_gap=median(v["start_gap"] for v in samples),
                max_first_gap=max(v["start_gap"] for v in samples),
                last_gap=median(v["finish_gap"] for v in samples),
                finish_fraction=median(v["finish_fraction"] for v in samples),
                overlap=median(v["overlap"] for v in samples),
                min_overlap=min(v["overlap"] for v in samples),
                p50=median(calls),p90=quantiles(calls,n=10,method="inclusive")[8])


def audit(r, folder=None):
    folder=folder or r.OUT/"burst"
    names=tuple(r.ENGINES)
    cases=[q for q in r.cases("plain") if q[0] in CASES]
    assert tuple(n for n,*_ in cases)==CASES
    batches={}
    positions=Counter()
    neighbors=Counter()
    hosts=[]
    for direction in r.study.DIRECTIONS:
        reverse=direction=="reverse"
        ref=cases[::-1] if reverse else cases
        stem=folder/direction
        h=r.B.pressure(stem)
        hosts.append({k:h[k] for k in ("start","finish","median","swap_in_mib","swap_out_mib")})
        assert all(row["order"]=="balance-burst-"+direction and row["cpus"]=="10"
                   for row in r.B.contents(folder/f"{direction}-host.csv"))
        log=stem.with_suffix(".log").read_text().splitlines()
        header=[f"balance burst shared8,shared4,split4 6 {direction}","v2.0.1 (Cyanoptera) 8d78114e90",
                r.B.DUCK,OBSERVER,r.sha(HERE/"measure.c"),r.sha(HERE/"burst.c"),
                r.sha(HERE.parent/"cases.tsv"),r.sha(r.OUT/"holdout.tsv"),r.sha(r.OUT/"fixtures.sha256"),
                r.sha(r.OUT/"inputs.log"),r.sha(r.OUT/"readers.txt"),r.sha(r.OUT/"scale-readers.txt")]
        assert log==header+[f"verified {n} {nfiles} {r.B.digest(q)} {answer}" for n,nfiles,q,answer in ref]+["complete 4"]
        rows=iter(r.B.contents(stem.with_suffix(".csv")))
        for key,*_ in ref:
            for i in range(7):
                indexes=r.scale_order(i,reverse)
                for seat,index in enumerate(indexes):
                    pool,e=POOLS[index//4],names[index%4]
                    sample=[next(rows),next(rows)]
                    for lane,row in enumerate(sample):
                        assert None not in row
                        assert (row["case"],int(row["round"]),int(row["seat"]),row["engine"],
                                row["pool"],int(row["lane"]))==(key,i,seat,e,pool,lane)
                    metrics=parse_batch(sample)
                    if i:
                        positions[key,seat,index]+=1
                        if seat:
                            neighbors[key,indexes[seat-1],index]+=1
                        batches[direction,i,key,pool,e]=metrics
        assert next(rows,None) is None
    assert len(positions)==4*12*12 and set(positions.values())=={1}
    assert len(neighbors)==4*12*11 and set(neighbors.values())=={1}
    assert len(batches)==4*12*12
    points=[(d,i,n) for d in r.study.DIRECTIONS for i in range(1,7) for n in CASES]
    results={}
    for p in POOLS:
        results[p]={}
        for e in names:
            def panel(key=None):
                subset=[(d,i,n) for d,i,n in points if key is None or n==key]
                result=stats([batches[d,i,n,p,e] for d,i,n in subset])
                def total(field,direction=None):
                    return sum(median(batches[d,i,n,p,e][field] for d,i,k in subset
                                      if k==n and (not direction or d==direction))
                               for n in (CASES if key is None else (key,)))
                result["sum_ms"]=total("ms")
                result["sum_cpu"]=total("cpu")
                result["orders"]=[total("ms",d) for d in r.study.DIRECTIONS]
                result["qps"]=4000*(4 if key is None else 1)/result["sum_ms"]
                return result
            results[p][e]={"all":panel(),**{n:panel(n) for n in CASES}}
    return dict(timed=4*len(batches),hosts=hosts,metrics=results)


def table(data):
    rows=["| Four queries, two clients | Both use 8 | Both use 4 | Separate sets of 4 | Change, separate vs 8 |",
          "|---|---:|---:|---:|---:|"]
    for name,label in (("duck","DuckDB"),("files","Current"),("files-codec","Decoder only"),
                       ("buffered-policy","Candidate")):
        a,b,c=[data["burst"]["metrics"][p][name]["all"]["qps"] for p in POOLS]
        rows.append(f"| {label} | {a:.2f} | {b:.2f} | {c:.2f} | {c/a-1:+.1%} |")
    return "\n".join(rows)
