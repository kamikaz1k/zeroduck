"""Reconcile the join profile from the source archive. No VM or local binaries needed."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT/"benchmarks"))
from sql.joins import study
from sql.joins.profile.panels import panel

OUT = ROOT/"benchmarks/results/sql-join-profile"
ORIGINAL = study.JOINS
B = study.base
TRIALS = {
    "claims": ("groups", "files"),
    "decoder-only": ("files-codec", "files"),
    "codec": ("groups-codec", "groups"),
    "combined": ("groups-codec", "files"),
    "policy": ("buffered-policy", "files"),
    "repeat": ("buffered-policy", None),
    "holdout": ("groups-codec", "files"),
    "buffer": ("buffer", "groups-codec"),
    "check-extra": ("buffered-policy", "files"),
    "layout": ("groups-codec", "files-codec"),
    "filtered": ("masked","groups-codec"),
    "scalar": ("compare","buffered-policy"),
    "skip": ("skip","buffered-policy"),
    "sampled": ("sampled","buffered-policy"),
    "skew": ("sampled","buffered-policy"),
    "switch": ("sampled","buffered-policy"),
}
STANDARD = ("claims","decoder-only","codec","combined","policy","repeat","switch")
ORDERS = ("012","120","201","021","210","102")
IMAGES = {name:digest for digest,name,n in (x.split() for x in (OUT/"readers.txt").read_text().splitlines())}
assert IMAGES["files"] == ORIGINAL


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def grid(folder, direction, image, previous):
    manifest = folder/"profile.tsv"
    source = {"sampled":"filtered","skip":"scalar"}.get(folder.name,folder.name)
    rows = list(panel(source))
    rounds = 12 if folder.name in ("sampled","skew","skip") else 6
    assert manifest.read_text() == "".join("\t".join(row)+"\n" for row in rows)
    answers = dict(line.split() for line in (folder/"profile-answers.txt").read_text().splitlines())
    names = [r[0] for r in rows]
    assert list(answers) == names and all(len(x)==64 for x in answers.values())
    facts = B.contents(folder/"rows.csv")
    assert names == [r["case"] for r in facts]
    assert all(0 < int(r["selected"]) <= int(r["total"]) for r in facts)
    if source != folder.name:
        for file in ("profile.tsv","profile-answers.txt","rows.csv"):
            assert sha(folder/file) == sha(OUT/source/file)
    if folder.name=="layout":
        assert all(int(r["case"].split("-")[-1])==int(r["files"]) and r["total"]==r["selected"] for r in facts)
    stem = folder/("joins-"+direction)
    log = stem.with_suffix(".log").read_text().splitlines()
    assert log[0] == f"SQL joins {direction} {rounds}"
    assert [l.split()[0] for l in log[1:6]]==[image,B.DUCK,sha(manifest),sha(folder/"fixtures.sha256"),previous]
    assert log[6:8]==["v2.0.1 (Cyanoptera) 8d78114e90","CLOCK_MONOTONIC "+B.TIMER]
    if direction=="reverse":
        names.reverse()
        rows.reverse()
    expected = [s for case, _, _, sql in rows for s in
                (f"text {case} {B.digest(sql)}  -",f"answer {case} {answers[case]}")]
    assert log[8:] == expected+[f"verified {len(names)} statements"]
    pairs = B.schedule(B.contents(stem.with_suffix(".csv")),names,ORDERS,("sql","duck","base"),
                       direction,rounds,"pairs",stem,initial="102")
    return pairs, B.pressure(stem), names


def campaign(name):
    folder = OUT/name
    current, old = TRIALS[name]
    image, previous = IMAGES[current], IMAGES.get(old)
    assert sha(folder/"inputs.log")==sha(B.OUT/"inputs.log")
    assert sha(folder/"fixtures.sha256")==sha(study.OUT/"timings/fixtures.sha256")
    pairs, host, orders = [], [], {}
    for direction in study.DIRECTIONS:
        if name in ("filtered","scalar","layout","sampled","skew","skip"):
            timed, pressure, names = grid(folder,direction,image,previous)
        else:
            suite = "cases" if name in STANDARD else "holdout"
            rounds = 12 if name in STANDARD or name=="check-extra" else 6
            timed, pressure, names = study.join_data(folder,direction,rounds,
                                                      suite=suite,image=image,compare=previous)
        if direction == "forward":
            labels = {n:study.LABELS.get(n,n) for n in names}
        host.append(pressure["median"])
        pairs.extend(timed)
        orders[direction] = B.summarize(timed,labels=labels)[0]["summed"]
    summary, queries = B.summarize(pairs,labels=labels)
    totals = B.pass_totals(pairs,labels)
    result = dict(image=image, previous=previous, load=host, directions=orders, summary=summary,
                  passes={k:v for k,v in totals.items() if k!="rows"}, queries=queries)
    if name in STANDARD:
        assert list(labels)==list(study.LABELS)
        result["long"] = B.summarize([p for p in pairs if p.case in list(labels)[:10]],labels=labels)[0]
    if previous:
        result["relative"], refs = B.summarize(pairs,reference="base",labels=labels)
        result["original_db"], originals = B.summarize(pairs,field="base",labels=labels)
        for key,q in queries.items():
            q.update(old=refs[key]["d"],relative=refs[key]["r"],beats_old=refs[key]["wins"])
            q.update(old_vs_duck=originals[key]["r"],old_wins=originals[key]["wins"])
    result["order_ratios"] = {}
    for order in sorted({p.order for p in pairs}):
        part = [p for p in pairs if p.order==order]
        s = B.summarize(part,labels=labels)[0]
        row = {"duck":s["summed"]}
        if previous:
            row["old"]=B.summarize(part,reference="base",labels=labels)[0]["summed"]
        result["order_ratios"][order] = row
    return result


def chart():
    return {key:campaign(key) for key in (*STANDARD,"check-extra")}


def table(campaigns):
    rows = ["| Join | Current ms | Candidate ms | DuckDB ms | Paired | Paired repeat |",
            "|---|---:|---:|---:|---:|---:|"]
    for key,r in campaigns["policy"]["queries"].items():
        again = campaigns["repeat"]["queries"][key]
        rows.append(f'| {r["label"]} | {r["old"]:.2f} | {r["z"]:.2f} | {r["d"]:.2f} '
                    f'| {r["r"]:.2f}× | {again["r"]:.2f}× |')
    return "\n".join(rows)


def stage(pc):
    if 1244<=pc<=1311 or 1329<=pc<=1350 or 1664<=pc<=1695 or 4544<=pc<=4556:
        return "snappy"
    if 741<=pc<=846 or 4449<=pc<=4501 or 4533<=pc<=4543 or 1445<=pc<=1458:
        return "dictionary"
    if 2052<=pc<=2091 or 5136<=pc<=5171:
        return "measure"
    if 1984<=pc<=2051 or 4675<=pc<=4719 or 5064<=pc<=5116 or 5276<=pc<=5336:
        return "probe"
    return "other"


def diagnostics():
    cases = list(study.LABELS)+["random-total-gap","supplier-total-gap"]
    answers = dict(line.split() for f in ("answers.txt","holdout-answers.txt")
                   for line in (HERE.parent/f).read_text().splitlines())
    phases = defaultdict(list)
    for r in B.contents(OUT/"sample/workers.csv"):
        key = r["case"],r["mode"],int(r["rep"])
        ticks = int(r["hz"])/1000
        assert int(r["worker"])==len(phases[key])
        phases[key].append((int(r["start_tick"])/ticks,int(r["end_tick"])/ticks,int(r["cpu_ns"])/1e6))
    assert set(phases)=={(n,m,r) for n in cases for m in ("files","groups") for r in range(1,17)}
    times = defaultdict(list)
    for (case,mode,_),span in phases.items():
        assert len(span)==9 and span[0][0]==0
        workers = span[1:]
        start, end = min(w[0] for w in workers), max(w[1] for w in workers)
        assert start>=0 and end<=span[0][1] and all(a<b and cpu>0 for a,b,cpu in span)
        times[case,mode].append((end-min(w[1] for w in workers),start,span[0][2],
                               sum(w[1]-w[0] for w in workers)/8/(end-start),
                               sum(w[2] for w in workers)))
    summary = {}
    for (case,mode),rows in times.items():
        fields = ("finish_spread_ms","first_start_ms","parent_cpu_ms","span_fraction","worker_cpu_ms")
        summary.setdefault(case,{})[mode] = dict(zip(fields,map(median,zip(*rows))))
    for kind,filename in (("sample","pc.csv"),("column","columns.csv")):
        logs = (OUT/kind/"profile.log").read_text().splitlines()
        assert logs[0].split()[0]==sha(OUT/"claims/fixtures.sha256")
        assert logs[1].split()[0]==sha(OUT/"holdout/holdout.tsv")
        readers = ("groups-pc","groups-time","files-pc","files-time") if kind=="sample" else ("old-column","new-column")
        assert [l.split() for l in logs[2:2+len(readers)]]==[[IMAGES[r],r] for r in readers]
        checked = cases if kind=="sample" else cases+["random-key-dense","supplier-key-dense"]
        assert sorted(logs[2+len(readers):]) == sorted(f"verified {q} {answers[q]}" for q in checked)
        samples = defaultdict(Counter)
        rows = B.contents(OUT/kind/filename)
        assert sum(int(row["samples"]) for row in rows) == (75211 if kind=="sample" else 89197)
        for row in rows:
            n, m, p, count = row["case"],row["mode"],int(row["file_offset"]),int(row["samples"])
            assert n in checked and count>0 and 176<=p<(82928 if kind=="sample" else 82944) and p%4==0
            assert m in (("files","groups") if kind=="sample" else ("old","new"))
            pc = (p-61104)//4
            hits = samples[n,m]
            if row["role"]=="parent":
                hits["parent"]+=count
                if pc==1509:
                    hits["write_return"]+=count
                continue
            assert row["role"]=="worker"
            hits["worker"]+=count
            tag = stage(pc)
            if pc<0:
                assert m=="new" and p<48816
                tag = "snappy"
            hits[tag]+=count
            if kind=="column" and tag=="snappy":
                assert row["descriptor"] in ("0","1")
                hits["snappy_key" if row["descriptor"]=="0" else "snappy_value"] += count
        for (n,m),hits in samples.items():
            summary.setdefault(n,{}).setdefault(m,{}).update(hits)
    return summary


def audit():
    results = {name:campaign(name) for name in TRIALS}
    assert len(IMAGES)==17 and len(set(IMAGES.values()))==17
    assert results["check-extra"]["image"]==results["policy"]["image"]
    assert results["check-extra"]["summary"]["pairs"]==288
    checks = (("codec","groups-codec",93811),("masked","masked",93811),("buffer","buffer",93811),
              ("buffered-policy","buffered-policy",93811),("buffered-policy","buffered-policy",271828),
              ("compare","compare",93811),("sampled","sampled",93811),("skip","skip",93811))
    for log, build, seed in checks:
        r = json.loads((OUT/f"{log}-{seed}.json").read_text())
        assert r["reader_sha256"]==IMAGES[build] and r["seed"]==seed and not r["failures"]
        assert (r["duckdb_queries"],r["joins"],r["closed_form"],r["expected_rejections"])==(401,400,2,87)
    proofs = json.loads((OUT/"proofs.json").read_text())["proofs"]
    assert [r["name"] for r in proofs]==["schedule","append","literal_step","clamp","accumulate","stride"]
    for r in proofs:
        assert r["sha256"]==IMAGES[r["reader"]] and r["verdict"]=="PROVED"
        assert r["conditions"]==r["second_solver_agreed"]>0 and r["second_solver_ineligible"]==0
    assert sum(r["conditions"] for r in proofs)==14
    return dict(campaigns=results,diagnostics=diagnostics())


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    data = audit()
    path = OUT/"summary.json"
    if "--write" in sys.argv:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False)+"\n")
    assert json.loads(path.read_text()) == data
    if "--table" in sys.argv:
        print(table(data["campaigns"]))
        sys.exit(0)
    for name, c in data["campaigns"].items():
        s = c["summary"]
        delta = f', {c["relative"]["summed"]:.3f}x vs comparison' if "relative" in c else ""
        print(f'{name} {s["pairs"]} pairs {s["summed"]:.3f}x vs DuckDB{delta}')
