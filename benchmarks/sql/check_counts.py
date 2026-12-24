"""Verify the archived SQL diagnostic builds, traces, timings and output digests."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"benchmarks"))
from sql import report as r
from sizes import source_bytes

OUT = ROOT/"benchmarks/results/verification/aggregate"
SPLIT = "055be9165249bc1cbef21b092320453447d3964b0df2fab6d0f598bf7cf9ad60"
PROBES = {"sql-release":r.RELEASE,
          "sql-visits":"2b6bd906e91d191fcdb768945dee32e8d1ae1cdcf81f7531274e7fd64a8920c1",
          "sql-visit":"fec996ced6c29efe32526c0b1660e0c3e379e2edebab9c951d00d1fa00c00c2b",
          "control-across":"ca1f067ef88bc9ceb5b1138618c5d976419cf145a84697a1978eff6ec71345b7",
          "control-pair":"2a44902a04f5b6379563b58397892f83fa5bbb188162b9e2e92fb8d544f7ef58"}
SITES = {"taxi":"CE","regions":"ACE","lineitem":"CE","adcount":"C","original37":"CD","original38":"CD"}
TOTALS = {"taxi":(12578090197,3777275), "regions":(5722387745,646557), "lineitem":(53969203912060,7458190)}


def builds():
    frontend = source_bytes(ROOT/"engine/sql/frontend.hex")
    release = source_bytes(ROOT/"engine/sql/reader.hex")+frontend
    assert sha256(release).hexdigest()==r.RELEASE and len(release)==57008
    variants = {"across":(r.ACROSS,{9409,9410}), "scalar":(r.SCALAR,{9394}),
                "visit":(PROBES["sql-visit"],{9409,12155,12156,12157,12158}),
                "counts":(r.COUNTS,{4526,4527,4568,4571,9328,9329,9380,9381,9409,9410})}
    def changes(data):
        return {i for i in range(14208) if data[176+4*i:180+4*i] != release[176+4*i:180+4*i]}
    for label,(expected,pcs) in variants.items():
        raw = source_bytes(ROOT/f"experiments/sql-{label}.hex")+frontend
        assert len(raw)==len(release) and sha256(raw).hexdigest()==expected
        assert raw[:176]==release[:176] and changes(raw)==pcs
    visit = source_bytes(ROOT/"experiments/sql-visits.hex")
    trace = [4526,4568,9328,9380,9409]
    assert len(visit)==57328 and sha256(visit).hexdigest()==PROBES["sql-visits"]
    assert changes(visit)=={*trace,12166}
    for i,pc in enumerate(trace):
        begin=57008+64*i
        assert visit[begin+52:begin+56]==release[176+4*pc:180+4*pc]
        assert visit[begin+60]==ord("A")+i
    for name,path in (("across","exit"),("pair","pair")):
        assert sha256(source_bytes(ROOT/f"verification/reader/{path}.hex")).hexdigest()==PROBES["control-"+name]
    assert sha256(source_bytes(ROOT/"experiments/sql-separated.hex")).hexdigest()==SPLIT


def trace(root,answers,hashes):
    expected = [sha+"  /binset/"+name for name,sha in PROBES.items()]
    expected += [sha256(r.CASES.read_bytes()).hexdigest()+"  /scripts/sql/cases.tsv",
                 "across exited 1","pair exited 1","verified 18 statements twice"]
    assert (root/"visits.log").read_text().splitlines()==expected
    for rec,q in zip(r.contents(root/"visits.csv"),answers,strict=True):
        assert rec["case"]==q and rec["answer_sha256"]==answers[q] and rec["text_sha256"]==hashes[q]["archive"]
        assert rec["sites"]==SITES.get(q,"") and None not in rec
        triple = rec["sum"],rec["marked_sum"],rec["visits_9409"]
        if q in TOTALS:
            n,visits=TOTALS[q]
            assert tuple(map(int,triple))==(n,n+visits,visits)
        else:
            assert triple==("","","")
    assert not r.read(root/"separated","archive","check","forward",0,SPLIT,answers,hashes)


def summary(pairs,baseline,trial):
    def value(p,field):
        return getattr(p,field)
    def time(field):
        return sum(median(value(p,field) for p in pairs if p.case==q)
                   for q in sorted({p.case for p in pairs}))/1000
    ratios=[value(p,trial)/value(p,baseline) for p in pairs]
    base,new,duck = time(baseline),time(trial),time("duck")
    return dict(pairs=len(pairs),trial_wins=sum(x<1 for x in ratios),equal=sum(x==1 for x in ratios),
                median_trial_over_release=round(median(ratios),6),release_ms=base,trial_ms=new,
                duck_ms=duck,release_speedup=round(duck/base,6),trial_speedup=round(duck/new,6))


def audit(root):
    builds()
    answers,hashes = r.manifest()
    trace(root,answers,hashes)
    hosts = {}
    def series(prefix,design,rounds,labels,sha):
        selected = {q:answers[q] for q in labels}
        pairs = []
        for d in ("forward","reverse"):
            stem = root/(prefix+d)
            hosts[stem.name]=r.pressure(stem)
            pairs.extend(r.read(stem,"archive",design,d,rounds,sha,selected,hashes))
        assert len(pairs)==len(labels)*2*rounds
        return pairs
    report={}
    for prefix,design,rounds,labels in (("","aggregate",24,TOTALS),("carry-","carry",24,TOTALS),
                                       ("all-","counts",12,answers),("reached-","reached",48,SITES)):
        aggregate = design in ("aggregate","carry")
        pairs=series(prefix,design,rounds,labels,r.RELEASE if aggregate else r.COUNTS)
        if aggregate:
            result={field:{q:summary([p for p in pairs if p.case==q],"sql",field) for q in labels}
                    for field in ("across","scalar")}
        else:
            selected=[p for p in pairs if p.case in SITES]
            groups={q:[p for p in pairs if p.case==q] for q in labels}
            groups["affected"]=selected
            for d in ("forward","reverse"):
                groups["affected_"+d]=[p for p in selected if p.direction==d]
            if design=="counts":
                groups["unaffected"]=[p for p in pairs if p.case not in SITES]
                groups["all"]=pairs
            result={k:summary(g,"base","sql") for k,g in groups.items()}
        report[design]=result
    report["host"]=hosts
    return report


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--run",type=Path,default=OUT)
    parser.add_argument("--write",action="store_true")
    options=parser.parse_args()
    report=audit(options.run)
    file=options.run/"summary.json"
    if options.write:
        file.write_text(json.dumps(report,indent=2)+"\n")
    assert json.loads(file.read_text())==report
    for key in ("counts","reached"):
        print(key,report[key]["affected"])
    print("Verified two controls, two untimed traces per query, 18 split-image answers, "
          "288 four-engine rounds and 1,008 three-engine rounds.")
