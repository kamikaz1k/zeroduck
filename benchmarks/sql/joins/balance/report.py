"""Reconcile the CPU studies. Needs the source archive and Python standard library only."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean, median, quantiles
import json
import math
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0,str(ROOT/"benchmarks"))
from sql.joins import study
from sql.joins.balance import burst, caps, layouts
from sql.joins.profile import report as previous

OUT = ROOT/"benchmarks/results/sql-join-balance"
D, F, C, T, G = "duck", "files", "files-codec", "buffered-policy", "groups-codec"
MAIN = tuple(study.LABELS)
EXTRA = ("random-key-dense","random-key-gap","supplier-total-gap","supplier-key-dense")
PLAN = {"profile-8":12, "helpers-8":12, "plain-8":8, "profile-4":8,
        "usage-8":8, "layout-8":8, "layout-4":8,"caps-8":12}
CAP_OBSERVER="24397607064c9b20b689e68750e1f2bfe085c0efd2d558abb8b712211496bc31"
ROSTER = {"caps":caps.ROSTER,"helpers":(D,"duck-0","duck-8",T),"layout":(D,C,G,T)}
ORDERS = ("0123","0231","0312","0132","0213","0321")
OBSERVER = "6d4aaadff3abf222dc4a5022c9467f71c3ca03d71ef8d5c3b885a1487e5f3d04"
B = study.base


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def identities():
    assert sha(OUT/"inputs.log")==sha(B.OUT/"inputs.log")
    assert sha(OUT/"fixtures.sha256")==sha(previous.OUT/"claims/fixtures.sha256")
    assert (OUT/"holdout.tsv").read_text()==study.holdout.manifest()
    assert (OUT/"layout.tsv").read_text()==layouts.manifest()
    facts = {row["name"]:{k:int(v) for k,v in row.items() if k!="name"}
             for row in B.contents(OUT/"layout-facts.csv")}
    assert list(facts)==layouts.BIG+layouts.SMALL
    for stem, group in (("sf10",layouts.BIG),("sf1",layouts.SMALL)):
        assert sum(facts[f]["rows"] for f in group)==(59986052 if stem=="sf10" else 6001215)
        assert all(0<facts[f]["lo"]<=facts[f]["hi"] and facts[f]["size"]>0 for f in group)
        assert all(facts[f]["groups"]==(49 if stem=="sf10" else 5) for f in group)
    assert list(layouts.answers(facts))==[tuple(l.split()) for l in (OUT/"layout-answers.txt").read_text().splitlines()]
    assert dict(layouts.answers(facts))["equal10"]==dict(l.split() for l in (HERE.parent/"answers.txt").read_text().splitlines())["supplier10"]
    readers={name:(h,int(size)) for h,name,size in (l.split() for l in (OUT/"readers.txt").read_text().splitlines())}
    assert len(readers)==16 and len(set(readers.values()))==16
    assert len((OUT/"readers.txt").read_text().splitlines())==16
    for engine in (F,C,G,T):
        assert readers[engine+"-8"]==(previous.IMAGES[engine],82576)
        for w in (4,8):
            assert readers[f"{engine}-{w}"][1]==82576 and readers[f"{engine}-{w}-time"][1]==82928
    assert readers["files-8-time"][0]==previous.IMAGES["files-time"]
    for source,w,size in (("usage",8,82640),("scale",1,82576)):
        edits=[(h,n,int(s)) for h,n,s in (l.split() for l in (OUT/f"{source}-readers.txt").read_text().splitlines())]
        assert [(n,s) for _,n,s in edits]==[(f"{engine}-{w}",size) for engine in (F,C,T)]
        assert len({h for h,_,_ in edits if len(h)==64})==3


def cases(mode):
    if mode=="layout":
        return [(k,len(parts),layouts.QUERY,h) for (k,parts),(_,h) in
                zip(layouts.LAYOUTS.items(),(line.split() for line in (OUT/"layout-answers.txt").read_text().splitlines()))]
    answers=dict(line.split() for f in ("answers.txt","holdout-answers.txt")
                 for line in (HERE.parent/f).read_text().splitlines())
    if mode=="caps":
        answers["ordered-key-dense"]=answers["random-key-dense"]
        answers["random-key-limit"]=sha(OUT/"first.csv")
        assert (OUT/"caps.tsv").read_text()==caps.manifest(OUT/"holdout.tsv")
        assert (OUT/"first.csv").read_text().startswith("0,")
        assert (OUT/"caps-reader.txt").read_text().split()[1:]==["buffered-policy-2","82576"]
        return [(n,10 if kind=="sf10" else 8,q,answers[n]) for n,kind,_,q in
                (line.split("\t") for line in (OUT/"caps.tsv").read_text().splitlines())]
    result=[]
    for f in (HERE.parent/"cases.tsv",OUT/"holdout.tsv"):
        for row in f.read_text().splitlines():
            k,fact,_,q=row.split("\t")
            if k in MAIN+EXTRA:
                n={"taxi":12,"lineitem":12,"hits":100,"sf1":10,"sf10":10}.get(fact,8)
                result.append((k,n,q,answers[k]))
    assert tuple(c[0] for c in result)==MAIN+EXTRA
    return result


def order(round_id,reverse):
    if not round_id:
        return [0,1,2,3]
    i=round_id-1
    return [(int(x)+i)%4 for x in ORDERS[(i//4+3*reverse)%6]]


def split(s):
    return list(map(int,s.split("|"))) if s else []


def parse(row,width,mode):
    e=row["engine"]
    wall,cpu,measured,parent,switches,hz,start,spread,tail=(
        int(row[field]) for field in ("wall_ns","cpu_ns","measured_ns","parent_ns",
                                      "switches","hz","first_tick","spread_tick","tail_tick"))
    tasks,wait=split(row["task_ns"]),split(row["queue_ns"])
    assert wall>0 and 0<cpu<=width*wall+1000000 and switches>=0 and None not in row
    assert all(n>=0 for n in tasks+wait) and (e.startswith("duck") or mode=="usage" or all(n>0 for n in tasks))
    data=dict(ms=wall/1e6,cpu=cpu/1e6,busy=cpu/wall)
    if e.startswith("duck"):
        helpers={D:32,"duck-8":8,"duck-0":0}[e]
        assert len(tasks)==len(wait)==width+helpers
        assert sum(tasks)==measured and parent==hz==start==spread==tail==0
        data.update(helper=sum(tasks[width:])/1e6,queue=sum(wait)/1e6,
                    normal_queue=sum(wait[:width])/1e6,leader=tasks[0]/1e6)
    elif mode in ("profile","layout"):
        assert len(tasks)==width and wait==[0]*width and parent>0
        assert sum(tasks)+parent==measured and hz>0
        assert min(start,spread,tail)>=0 and 1e9*(start+spread+tail)/hz<=wall+1000
        data.update(first=start*1000/hz,spread=spread*1000/hz,tail=tail*1000/hz,parent=parent/1e6,
                    tail_fraction=tail*1e9/(hz*wall),spread_fraction=spread*1e9/(hz*wall))
    elif mode=="usage":
        assert len(tasks)==width and sum(tasks)+parent==cpu and not wait
        assert all(v%1000==0 for v in tasks) and all(x%1000==0 for x in (cpu,parent))
        assert measured==hz==start==spread==tail==0
        data.update(residual=parent/1e6,zero_workers=tasks.count(0))
    else:
        assert not tasks and not wait and parent==measured==hz==start==spread==tail==0
    if tasks:
        workers=tasks[:width]
        avg=sum(workers)/width
        assert avg>0
        data["ranks"]=[x/avg for x in sorted(workers)]
        data.update(peak=max(workers)/avg-1,cv=math.sqrt(sum((x/avg-1)**2 for x in workers)/width),
                    busiest=max(workers)/1e6,worker=sum(workers)/1e6)
        if e.startswith("duck"):
            data["lead_first"]=int(workers[0]==max(workers))
        if e.startswith("duck") and sum(workers[1:]):
            data["other_peak"]=(width-1)*max(workers[1:])/sum(workers[1:])-1
        if measured:
            data["unaccounted"]=abs(measured-cpu)/cpu
    return data


def read_run(folder,mode,width,rounds,direction):
    reverse=direction=="reverse"
    ref=cases(mode)
    if reverse:
        ref.reverse()
    stem=folder/direction
    log=stem.with_suffix(".log").read_text().splitlines()
    header=[f"balance {mode} {width} {rounds} {direction}",
            "v2.0.1 (Cyanoptera) 8d78114e90",B.DUCK,OBSERVER,sha(HERE/"measure.c"),
            sha(HERE.parent/"cases.tsv"),sha(OUT/"holdout.tsv"),sha(OUT/"fixtures.sha256"),
            sha(OUT/"inputs.log"),sha(OUT/"readers.txt")]
    if mode=="caps":
        header=header[:3]+[CAP_OBSERVER,sha(HERE/"measure.c"),sha(HERE/"caps.c"),
                           sha(OUT/"caps.tsv"),sha(OUT/"first.csv"),sha(OUT/"fixtures.sha256"),
                           sha(OUT/"inputs.log"),sha(OUT/"readers.txt"),sha(OUT/"caps-reader.txt")]
    if mode=="usage":
        header.append(sha(OUT/"usage-readers.txt"))
    assert log==header+[f"verified {n} {nfiles} {B.digest(q)} {answer}" for n,nfiles,q,answer in ref]+[f"complete {len(ref)}"], stem
    host=B.pressure(stem)
    label=f"balance-{mode}-{width}-{direction}"
    assert all(r["order"]==label and r["cpus"]=="10" for r in B.contents(folder/f"{direction}-host.csv"))
    rows=iter(B.contents(stem.with_suffix(".csv")))
    roster=ROSTER.get(mode,(D,F,C,T))
    groups=[]
    for key,_,_,_ in ref:
        positions=Counter()
        for i in range(rounds+1):
            batch={}
            for seat,index in enumerate(order(i,reverse)):
                row=next(rows)
                engine=roster[index]
                assert (row["case"],int(row["round"]),int(row["seat"]),row["engine"])==(key,i,seat,engine)
                batch[engine]=parse(row,width,mode)
                if i:
                    positions[seat,engine]+=1
            if i:
                groups.append((key,direction,i,batch))
        assert len(positions)==16 and set(positions.values())=={rounds//4}
    assert next(rows,None) is None
    return groups,host


def metrics(batches,e,width):
    runs=[batch[e] for batch in batches]
    fields=set.intersection(*(set(row) for row in runs))
    out={field:median(row[field] for row in runs) for field in fields-{"ranks"}}
    if "ranks" in fields:
        out["ranks"]=[median(row["ranks"][i] for row in runs) for i in range(width)]
        assert math.isclose(out["ranks"][-1],1+out["peak"])
        out["weighted_peak"]=sum(row["busiest"] for row in runs)*width/sum(row["worker"] for row in runs)-1
    if "lead_first" in out:
        out["lead_busiest"]=sum(row["lead_first"] for row in runs)
    if "zero_workers" in out:
        out["zero_samples"]=sum(row["zero_workers"] for row in runs)
        out["negative"]=sum(row["residual"]<0 for row in runs)
        out["residual_min"]=min(row["residual"] for row in runs)
    if "unaccounted" in out:
        out["max_unaccounted"]=max(row["unaccounted"] for row in runs)
    out.update(mean_ms=mean(r["ms"] for r in runs),mean_cpu=mean(r["cpu"] for r in runs))
    out["pooled_busy"]=out["mean_cpu"]/out["mean_ms"]
    for field in ("busy","peak","unaccounted","ms"):
        if field in out:
            q=quantiles([row[field] for row in runs],n=4,method="inclusive")
            out[field+"_iqr"]=[q[0],q[2]]
    out["slack"]=1-out["pooled_busy"]/width
    for field in ("helper","parent","leader"):
        if field in out:
            out[field+"_share"]=mean(r[field] for r in runs)/out["mean_cpu"]
    return out


def summarize(groups,names,roster,width,rounds):
    batches=[b for case,_,_,b in groups if case in names]
    assert len(batches)==len(names)*rounds*2
    by_engine={}
    for e in roster:
        m=metrics(batches,e,width)
        for field in ("ms","cpu","queue","normal_queue","helper","worker","parent","tail","spread"):
            if field not in m:
                continue
            m["sum_"+field]=sum(median(batch[e][field] for key,_,_,batch in groups if key==name) for name in names)
        m["median_busy_ratio"]=m["sum_cpu"]/m["sum_ms"]
        m["faster"]=sum(b[e]["ms"]<b[D]["ms"] for b in batches)
        m["paired"]=median(b[D]["ms"]/b[e]["ms"] for b in batches)
        by_engine[e]=m
    for e,m in by_engine.items():
        other=by_engine[D]
        m["summed"]=other["sum_ms"]/m["sum_ms"]
        # Per-call wall >= CPU/width also holds after taking medians.
        # Use like statistics on both sides of the twofold target.
        floor=m["sum_cpu"]/width
        target=other["sum_ms"]/2
        m["ideal_ms"]=floor
        m["schedule_limit"]=max(0,1-floor/m["sum_ms"])
        m["needed"]=max(0,1-target/m["sum_ms"])
        m["cpu_needed"]=max(0,1-target/floor)
        m["work_ratio"]=other["mean_cpu"]/m["mean_cpu"]
        m["busy_ratio"]=m["pooled_busy"]/other["pooled_busy"]
        m["elapsed_ratio"]=other["mean_ms"]/m["mean_ms"]
        assert math.isclose(m["elapsed_ratio"],m["work_ratio"]*m["busy_ratio"])
    return by_engine


def comparison(groups,names,a,b):
    # Ratios above 1 favor the second engine. Preserve the same-pair baseline.
    parts=[(v[a],v[b]) for k,_,_,v in groups if k in names]
    out=dict(wins=sum(x["ms"]>y["ms"] for x,y in parts),pairs=len(parts))
    for field in ("ms","cpu"):
        out["paired_"+field]=median(x[field]/y[field] for x,y in parts)
        def total(engine, direction=None):
            return sum(median(v[engine][field] for k,d,_,v in groups if k==case and
                              (direction is None or direction==d)) for case in names)
        out[field]=total(a)/total(b)
        if field=="ms":
            out["directions"]=[total(a,d)/total(b,d) for d in study.DIRECTIONS]
    return out


def campaign(tag, folder=None):
    folder=folder or OUT/tag
    mode,w=tag.split("-")
    width,rounds=int(w),PLAN[tag]
    roster=ROSTER.get(mode,(D,F,C,T))
    groups,hosts=[],[]
    for direction in study.DIRECTIONS:
        run,host=read_run(folder,mode,width,rounds,direction)
        groups.extend(run)
        hosts.append({k:host[k] for k in ("start","finish","median","swap_in_mib","swap_out_mib")})
    labels=tuple(n for n,*_ in cases(mode))
    panels={} if mode in ("layout","caps") else {"main":MAIN,"long":MAIN[:10],"short":MAIN[10:],"extra":EXTRA,
                                    "twelve_files":MAIN[:5],"ten_files_sf10":MAIN[8:10],"burst":burst.CASES}
    stats={key:summarize(groups,ns,roster,width,rounds) for key,ns in panels.items()}
    queries={n:summarize(groups,[n],roster,width,rounds) for n in labels}
    compare={}
    pairs=([(D,e) for e in caps.ROSTER[1:]]+[(caps.ROSTER[3],e) for e in caps.ROSTER[1:3]]
           if mode=="caps" else [(D,"duck-0"),(D,"duck-8"),(D,T),("duck-0",T)] if mode=="helpers" else
           [(C,G),(C,T),(D,G)] if mode=="layout" else [(F,C),(C,T),(F,T),(D,T)])
    for a,b in pairs:
        key=f"{a}/{b}"
        compare[key]={n:comparison(groups,ns,a,b) for n,ns in panels.items()}
        compare[key].update({n:comparison(groups,[n],a,b) for n in labels})
    return dict(width=width,rounds=rounds,hosts=hosts,timed=len(groups)*len(roster),
                panels=stats,queries=queries,comparisons=compare)


def idle_estimate(width,weights):
    """List scheduling if each row group costs one unit and cores are equal."""
    load=[0]*width
    for w in weights:
        load[load.index(min(load))]+=w
    return 1-sum(load)/(width*max(load))


def prior_sweep():
    """Apply the same estimate to the earlier 32 mostly small-file queries."""
    q=previous.campaign("layout")["queries"]
    sums=defaultdict(float)
    facts=B.contents(previous.OUT/"layout/rows.csv")
    assert len(facts)==len(q)==32
    for row in facts:
        case,n=row["case"],int(row["files"])
        groups=5 if case.startswith("supplier1-") else 4
        assert int(row["groups"])==n*groups
        a,b=q[case]["old"],q[case]["z"]
        sums["files"]+=a
        sums["share"]+=b
        sums["sixteen"]+=b if n<=16 else a
        sums["weighted"]+=b if idle_estimate(8,[groups]*n)>0.20 else a
        sums["faster"]+=min(a,b)
    return dict(sums)


def policy(c):
    sizes={r["name"]:int(r["groups"]) for r in B.contents(OUT/"layout-facts.csv")}
    width=c["width"]
    rows={}
    totals=defaultdict(float)
    for key,parts in layouts.LAYOUTS.items():
        q=c["queries"][key]
        slack=idle_estimate(width,[sizes[n] for n in parts])
        # Fixed before running either layout experiment. The current cut
        # remains at sixteen for both worker counts. No retuning by width.
        choices={"files":C, "share":G, "sixteen":G if len(parts)<=16 else C,
                 "weighted":G if slack>0.20 else C,
                 "faster":min((C,G), key=lambda e:q[e]["ms"])}
        costs={name:q[e]["ms"] for name,e in choices.items()}
        for name,t in costs.items():
            totals[name]+=t
        totals["measured"]+=q[T]["ms"]
        totals["duck"]+=q[D]["ms"]
        rows[key]=dict(files=len(parts),idle=slack,choice=choices["weighted"],
                       winner=choices["faster"],estimate=costs["weighted"],
                       loss=costs["weighted"]/costs["faster"]-1)
    return dict(rows=rows,totals=dict(totals))


# One separate run interleaves all CPU budgets in the same round.
WIDTHS=(8,4,1)
SCALE_ORDER=(0,1,11,2,10,3,9,4,8,5,7,6)
SCALE_OBSERVER="c7d72588c23016634752a160e3112a567014797e51328f2e1b482097930cbab8"


def scale_order(i,reverse):
    if not i:
        return list(range(12))
    return [(x+i-1+6*reverse)%12 for x in SCALE_ORDER]


def scale(folder=None):
    folder=folder or OUT/"scale"
    groups={n:[] for n in WIDTHS}
    hosts=[]
    engines=(D,F,C,T)
    positions=Counter()
    neighbors=Counter()
    for direction in study.DIRECTIONS:
        reverse=direction=="reverse"
        ref=cases("plain")
        if reverse:
            ref.reverse()
        stem=folder/direction
        h=B.pressure(stem)
        hosts.append({k:h[k] for k in ("start","finish","median","swap_in_mib","swap_out_mib")})
        assert all(r["order"]=="balance-scale-"+direction and r["cpus"]=="10"
                   for r in B.contents(folder/f"{direction}-host.csv"))
        log=stem.with_suffix(".log").read_text().splitlines()
        header=[f"balance scale 1,4,8 6 {direction}","v2.0.1 (Cyanoptera) 8d78114e90",
                B.DUCK,SCALE_OBSERVER,sha(HERE/"measure.c"),sha(HERE/"scale.c"),
                sha(HERE.parent/"cases.tsv"),sha(OUT/"holdout.tsv"),sha(OUT/"fixtures.sha256"),
                sha(OUT/"inputs.log"),sha(OUT/"readers.txt"),sha(OUT/"scale-readers.txt")]
        assert log==header+[f"verified {n} {nfiles} {B.digest(q)} {answer}" for n,nfiles,q,answer in ref]+["complete 22"]
        rows=iter(B.contents(stem.with_suffix(".csv")))
        for key,*_ in ref:
            for i in range(7):
                batch={n:{} for n in WIDTHS}
                indexes=scale_order(i,reverse)
                for seat,index in enumerate(indexes):
                    row=next(rows)
                    width,e=WIDTHS[index//4],engines[index%4]
                    assert (row["case"],int(row["round"]),int(row["seat"]),
                            int(row["width"]),row["engine"])==(key,i,seat,width,e)
                    batch[width][e]=parse(row,width,"plain")
                    if i:
                        positions[key,seat,index]+=1
                        if seat:
                            neighbors[key,indexes[seat-1],index]+=1
                if i:
                    for width in WIDTHS:
                        groups[width].append((key,direction,i,batch[width]))
        assert next(rows,None) is None
    assert len(positions)==22*12*12 and set(positions.values())=={1}
    assert len(neighbors)==22*12*11 and set(neighbors.values())=={1}
    panels={"main":MAIN,"long":MAIN[:10],"short":MAIN[10:],"extra":EXTRA,"burst":burst.CASES}
    result={}
    for key,names in [*panels.items(),*((n,[n]) for n in MAIN+EXTRA)]:
        m={str(w):summarize(groups[w],names,engines,w,6) for w in WIDTHS}
        for width,g in groups.items():
            for e in engines:
                m[str(width)][e]["order_ms"]=[
                    sum(median(v[e]["ms"] for n,d,_,v in g if n==case and d==direction)
                        for case in names) for direction in study.DIRECTIONS]
        for a,b in ((1,4),(1,8),(4,8)):
            for e in engines:
                reference=m[str(a)][e]
                test=m[str(b)][e]
                paired=[(x[e]["ms"],y[e]["ms"],d)
                        for (n,d,i,x),(n2,d2,i2,y) in zip(groups[a],groups[b])
                        if n in names and (n,d,i)==(n2,d2,i2)]
                assert len(paired)==12*len(names)
                test[f"from_{a}"]=dict(
                    factor=reference["sum_ms"]/test["sum_ms"],
                    cpu_factor=test["sum_cpu"]/reference["sum_cpu"],
                    efficiency=(reference["sum_ms"]*a)/(test["sum_ms"]*b),
                    paired=median(x/y for x,y,_ in paired),
                    order_factors=[x/y for x,y in zip(reference["order_ms"],test["order_ms"])],
                    wins=sum(x>y for x,y,_ in paired),
                    directions=[median(x/y for x,y,z in paired if d==z) for d in study.DIRECTIONS])
        result[key]=m
    return dict(timed=sum(map(len,groups.values()))*4,hosts=hosts,metrics=result)


LABELS = {
    "long":"Ten longer joins", "main":"All 18 joins", "short":"Eight short probes",
    **study.LABELS,
    "supplier-total-gap":"100k suppliers · one key missing",
    "random-key-dense":"Random · 131,072 output groups",
    "random-key-gap":"Random · 131,071 output groups",
    "supplier-key-dense":"Suppliers · 100,000 output groups",
}
ENGINES={D:"DuckDB", F:"Current", C:"Decoder only", T:"Candidate"}


def rounded(data):
    # Keep the archive portable across Python versions and CPU architectures.
    if isinstance(data,float):
        return round(data,7)
    if isinstance(data,dict):
        return {k:rounded(v) for k,v in data.items()}
    if isinstance(data,list):
        return list(map(rounded,data))
    return data


def partials(folder=None):
    """The published count includes one reserved NULL slot on every worker."""
    folder=folder or OUT
    counts={"nation10":25, "random-groups":98,"random-key-dense":131072,
            "random-key-gap":131071, "supplier-key-dense":100000}
    readers=[s.split() for s in (OUT/"partial-readers.txt").read_text().splitlines()]
    assert [(name,int(size)) for _,name,size in readers]==[(f"{T}-{w}",82624) for w in (1,4,8)]
    labels=[c for c in cases("plain") if c[0] in counts]
    assert [n for n,*_ in labels]==list(counts)
    head=["worker lists 6", "v2.0.1 (Cyanoptera) 8d78114e90", B.DUCK,sha(OUT/"partial-readers.txt"),
          sha(HERE/"partials.hex"),sha(HERE.parent/"cases.tsv"),sha(OUT/"holdout.tsv"),
          sha(OUT/"fixtures.sha256"),sha(OUT/"inputs.log")]
    lines=(folder/"partials.log").read_text().splitlines()
    assert lines==head+[f"verified {n} {size} {B.digest(q)} {answer}" for n,size,q,answer in labels]+["complete 5"]
    rows=iter(B.contents(folder/"partials.csv"))
    results={}
    for n,target in counts.items():
        seen=defaultdict(list)
        nonnull=target-int(n=="random-groups")
        for i,order in enumerate(("148","841","481","184","814","418"),1):
            for c in order:
                width=int(c)
                row=next(rows)
                assert (row["case"],int(row["groups"]),int(row["width"]),int(row["round"]))==(n,target,width,i)
                values=[v-1 for v in split(row["slots"])]
                assert len(values)==width and all(0<=v<=nonnull for v in values)
                assert sum(values)>=nonnull
                seen[c].append(sum(values))
        results[n]={w:dict(nonnull=nonnull,records=median(samples),low=min(samples),high=max(samples),
                           copies=median(samples)/nonnull,bytes=64*median(samples))
                    for w,samples in seen.items()}
    assert next(rows,None) is None
    return dict(checked=5*6*3,queries=results)


def raw_hashes():
    # Preserve even the clock readings and warm-ups that do not affect a
    # median. Relative names make the evidence checkable in a git archive.
    names=["inputs.log","fixtures.sha256","holdout.tsv","readers.txt",
           "layout.tsv","layout-answers.txt","layout-facts.csv","usage-readers.txt",
           "scale-readers.txt","partial-readers.txt","partials.log","partials.csv",
           "caps-reader.txt","caps.tsv","first.csv"]
    for tag in (*PLAN,"layout-repeat","scale","burst"):
        for direction in study.DIRECTIONS:
            for suffix in (".csv",".log","-host.csv","-host-start.txt","-host-end.txt"):
                names.append(f"{tag}/{direction}{suffix}")
    return {n:sha(OUT/n) for n in names}


def audit():
    identities()
    results={tag:campaign(tag) for tag in PLAN}
    estimates={str(w):policy(results[f"layout-{w}"]) for w in (8,4)}
    results["layout-repeat"]=campaign("layout-8",OUT/"layout-repeat")
    estimates["repeat"]=policy(results["layout-repeat"])
    estimates["previous"]=prior_sweep()
    paired=scale()
    simultaneous=burst.audit(sys.modules[__name__])
    timed=sum(s["timed"] for s in results.values())+paired["timed"]+simultaneous["timed"]
    expected={"layout":13,"caps":7}
    assert timed==sum(8*rounds*expected.get(tag.split("-")[0],22)
                      for tag,rounds in PLAN.items())+22*12*12+4*12*12*4+13*16*4
    return rounded(dict(timed=timed,campaigns=results,estimates=estimates,scaling=paired,
                        burst=simultaneous,partials=partials(),raw_sha256=raw_hashes()))


def chart(data=None):
    if data is None:
        data=audit()
        assert data==json.loads((OUT/"summary.json").read_text())
    rows={}
    for name,label in LABELS.items():
        values={"label":label}
        for w in (8,4):
            c=data["campaigns"][f"profile-{w}"]
            m=c["queries"].get(name) or c["panels"][name]
            values[str(w)]={k:{f:p[f] for f in
                                  ("sum_ms","sum_cpu","pooled_busy","peak","ranks","work_ratio",
                                   "busy_ratio","elapsed_ratio","helper_share","sum_tail","needed",
                                   "cpu_needed","schedule_limit","other_peak","lead_busiest") if f in p}
                            for k,p in m.items()}
        if "scaling" in data:
            s=data["scaling"]["metrics"][name]
            values["scaling"]={e:[s[str(w)][e]["sum_ms"] for w in (1,4,8)] for e in ENGINES}
            values["four_to_eight"]={e:s["8"][e]["from_4"]["order_factors"] for e in (D,T)}
            values["scaling_cpu"]={e:[s[str(w)][e]["sum_cpu"] for w in (1,4,8)] for e in (D,T)}
            values["one_to_eight"]={e:s["8"][e]["from_1"]["order_factors"] for e in (D,T)}
        rows[name]=values
    # The two-client trial covers a different four-query mix. Keep it
    # separate from each single-client panel in the selector.
    clients={}
    for key in ("all",*burst.CASES):
        label="Four joins · two clients" if key=="all" else LABELS[key]
        clients[key]=dict(label=label)
        for engine in ENGINES:
            configs=[data["burst"]["metrics"][p][engine][key] for p in burst.POOLS]
            clients[key][engine]=[{k:p[k] for k in ("qps","finish_fraction","busy","orders")}
                                  for p in configs]
    return dict(labels=ENGINES,rows=rows,clients=clients,timed=data["timed"])


def table(data):
    c=data["campaigns"]["profile-8"]
    rows=["| Ten longer joins | Time ms | CPU ms | Busy CPUs | Busiest vs mean | CPU variation | Fixed-work ceiling |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    for e,name in ENGINES.items():
        m=c["panels"]["long"][e]
        rows.append(f'| {name} | {m["sum_ms"]:,.0f} | {m["sum_cpu"]:,.0f} | '
                    f'{m["pooled_busy"]:.2f} | +{m["peak"]:.1%} | {m["cv"]:.1%} | {m["slack"]:.1%} |')
    return "\n".join(rows)


def goal_table(data):
    q=data["campaigns"]["plain-8"]["queries"]
    rows=["| Join below 2× | Candidate ms | DuckDB ms | Time cut needed | Fixed-work ceiling | Minimum CPU cut |",
          "|---|---:|---:|---:|---:|---:|"]
    for name in (*MAIN,*EXTRA):
        t=q[name][T]
        if t["needed"]>0:
            rows.append(f'| {LABELS[name]} | {t["ms"]:.1f} | {q[name][D]["ms"]:.1f} | '
                        f'{t["needed"]:.1%} | {t["schedule_limit"]:.1%} | {t["cpu_needed"]:.1%} |')
    return "\n".join(rows)


def layout_table(data):
    rows=["| Layout | Files | Predicted idle, 8 | Share gain, 8 | Predicted idle, 4 | Share gain, 4 |",
          "|---|---:|---:|---:|---:|---:|"]
    for key,files in layouts.LAYOUTS.items():
        row=f"| {key} | {len(files)} |"
        for w in (8,4):
            idle=data["estimates"][str(w)]["rows"][key]["idle"]
            test=data["campaigns"][f"layout-{w}"]["comparisons"][f"{C}/{G}"][key]
            row+=f' {idle:.0%} | {1-1/test["ms"]:+.1%} |'
        rows.append(row)
    return "\n".join(rows)


def partial_table(data):
    rows=["| Grouped result | 1 worker | 4 workers | 8 workers | 8-worker record payload |",
          "|---|---:|---:|---:|---:|"]
    for key,label in (("random-groups","Random · 98 groups, one NULL"),
                      ("random-key-dense","Random · 131,072 keys"),
                      ("random-key-gap","Random · 131,071 keys"),
                      ("nation10","Supplier · 25 nations"),
                      ("supplier-key-dense","Supplier · 100,000 keys")):
        q=data["partials"]["queries"][key]
        def count(x):
            return f"{x:,.0f}" if int(x)==x else f"{x:,.1f}"
        n=q["8"]["bytes"]
        size=f"{n/(1<<20):.1f} MiB" if n>=1<<20 else f"{n/1024:.1f} KiB"
        rows.append(f'| {label} | {count(q["1"]["records"])} | {count(q["4"]["records"])} | '
                    f'{count(q["8"]["records"])} | {size} |')
    return "\n".join(rows)


def caps_table(data):
    rows=["| All eight CPUs available | DuckDB ms | 2 workers ms | 4 workers ms | 8 workers ms | 4 vs 8, time saved |",
          "|---|---:|---:|---:|---:|---:|"]
    extra={"ordered-key-dense":"Ordered · 131,072 keys","random-key-limit":"Random · 131,072 keys, LIMIT 1"}
    for n in caps.ORDER:
        q=data["campaigns"]["caps-8"]["queries"][n]
        d,t,f,e=[q[label]["ms"] for label in caps.ROSTER]
        label=extra[n] if n in extra else LABELS[n]
        rows.append(f"| {label} | {d:.1f} | {t:.1f} | {f:.1f} | {e:.1f} | {1-f/e:+.1%} |")
    return "\n".join(rows)


def scale_table(data):
    rows=["| Ten longer joins | 1 CPU ms | 4 CPU ms | 8 CPU ms | 1→8 speedup | 4→8 speedup | CPU cost change 1→8 |",
          "|---|---:|---:|---:|---:|---:|---:|"]
    s=data["scaling"]["metrics"]["long"]
    for e,name in ENGINES.items():
        a,b,c=(s[w][e] for w in ("1","4","8"))
        rows.append(f'| {name} | {a["sum_ms"]:,.0f} | {b["sum_ms"]:,.0f} | {c["sum_ms"]:,.0f} | '
                    f'{c["from_1"]["factor"]:.2f}× | {c["from_4"]["factor"]:.2f}× | '
                    f'{c["from_1"]["cpu_factor"]-1:+.1%} |')
    return "\n".join(rows)


def evidence(data):
    rows=["| Run | Timed calls | Median host load | Host swap in / out MiB |",
          "|---|---:|---:|---:|"]
    for name,run in [*data["campaigns"].items(),("scale",data["scaling"]),("burst",data["burst"])]:
        load=" · ".join(f'{s["median"]:.1f}' for s in run["hosts"])
        swap=" / ".join(f'{sum(s[k] for s in run["hosts"]):,.1f}' for k in ("swap_in_mib","swap_out_mib"))
        rows.append(f'| [{name}]({name}/) | {run["timed"]:,} | {load} | {swap} |')
    return "\n".join(rows)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    data=audit()
    path=OUT/"summary.json"
    if "--write" in sys.argv:
        path.write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n")
    assert data==json.loads(path.read_text())
    print(data["timed"],"timed calls with matching results")
    if "--table" in sys.argv:
        for f in (table,scale_table,goal_table,layout_table,partial_table,caps_table,burst.table,evidence):
            print(f(data),"",sep="\n")
