"""Validate the published SQL evidence offline, including intentionally damaged copies."""
from collections import Counter, defaultdict
from math import exp, isclose, log
from pathlib import Path
from statistics import median
import json
import re
import shutil
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"benchmarks"))
from sql import report as r
from sql.capabilities import checked, markdown, PAGE
from sizes import checked as size_history


def damaged_inputs():
    stem=r.OUT/"workers/archive-pairs-1-forward"
    source=stem.with_suffix(".csv").read_text()
    log=stem.with_suffix(".log").read_text()
    opts=("archive","pairs","forward",8,r.RELEASE,*r.manifest())
    fields=source.splitlines()
    # Drop a row, alter order or timing, add an extra row and corrupt
    # independently pinned identities. Only temporary text files are changed.
    bad_data=[
        "\n".join(fields[:-1]),
        "\n".join(fields[:3]+fields[4:5]+fields[3:4]+fields[5:]),
        source+fields[-1]+"\n",
        source.replace(fields[-1],fields[-1].rsplit(",",1)[0]+",0"),
        source.replace(",0,0,sql,",",0,0,duck,",1),
    ]
    bad_log=[log.replace(value,"0"*64,1) for value in (
        r.RELEASE,r.DUCK,r.TIMER,opts[-2]["taxi"],opts[-1]["taxi"]["archive"])]
    bad_log.extend([log.replace("verified 18","verified 17"),log.replace("10 01","01 10")])
    with tempfile.TemporaryDirectory() as folder:
        copy=Path(folder)/stem.name
        def audit(data,evidence):
            copy.with_suffix(".log").write_text(evidence)
            copy.with_suffix(".csv").write_text(data)
            return r.read(copy,*opts)
        assert len(audit(source,log))==144
        for data,evidence in ([(x,log) for x in bad_data]+[(source,x) for x in bad_log]):
            assert (data,evidence)!=(source,log)
            try:
                audit(data,evidence)
            except (AssertionError,ValueError):
                continue
            raise AssertionError("accepted damaged SQL evidence")
    print(len(bad_data)+len(bad_log),"mutated schedules, logs, digests and times rejected")


def check_main(data):
    assert data["image"]==r.RELEASE and len(data["campaigns"])==3
    assert data["proof"]==dict(proved=7,checks=28,fixtures=1308,executions=1308,words=41,elf="elf-inline-data")
    answers,_=r.manifest()
    by_case=defaultdict(list)
    # Re-pair raw records without using the report implementation.
    records={}
    for csvfile in sorted((r.OUT/"workers").glob("archive-pairs-*.csv")):
        if "host" in csvfile.stem:
            continue
        for row in r.contents(csvfile):
            if int(row["round"]):
                key=(csvfile.stem,row["case"],int(row["round"]))
                if key not in records:
                    records[key]={}
                assert row["engine"] not in records[key]
                records[key][row["engine"]]=int(row["us"])
    assert len(records)==864
    for (_,case,_),p in records.items():
        by_case[case].append((p["sql"],p["duck"]))
    assert set(by_case)==set(answers)
    times=[0,0]
    logs=[]
    wins=0
    for case,values in by_case.items():
        assert len(values)==48
        q=data["direct"]["queries"][case]
        for i,k in enumerate(("z","d")):
            t=median(pair[i] for pair in values)
            assert t/1000==q[k]
            times[i]+=t
        speed=median(d/z for z,d in values)
        assert speed==q["r"] and sum(z<d for z,d in values)==q["wins"]
        wins+=q["wins"]
        logs.append(log(speed))
    s=data["direct"]["summary"]
    assert wins==s["wins"]
    assert isclose(exp(sum(logs)/18),s["geometric"])
    assert isclose(times[1]/times[0],s["summed"])
    assert isclose(sum(x["duck"] for x in records.values())/sum(x["sql"] for x in records.values()),s["raw"])
    for row in r.contents(r.OUT/"pairs.csv"):
        k=(row["run"],row["case"],int(row["trial"]))
        assert records.pop(k)=={field:int(row[field]) for field in ("sql","duck")}
    assert not records
    queries=r.contents(r.OUT/"queries.csv")
    assert [q["case"] for q in queries]==list(answers)
    for q in queries:
        assert q["sha256"]==answers[q["case"]]
        for k in ("z","d","r","wins","delta","share","without","files","pairs"):
            assert abs(float(q[k])-data["direct"]["queries"][q["case"]][k])<1e-7
    assert len(data["series"])==18 and all(len(v)==6 for v in data["series"].values())
    for rows,passes in ((r.contents(r.OUT/"lists.csv"),data["lists"]),
                        (r.contents(r.OUT/"baseline-lists.csv"),data["baseline_lists"])):
        assert len(rows)==passes["passes"]==12
        assert Counter(row["order"] for row in rows)=={"sql duck":6,"duck sql":6}
        assert isclose(passes["median"],median(float(x["d"])/float(x["z"]) for x in rows))
    print("Audited all 864 release pairs, independent medians and 24 full lists with both SQL builds")


def check_trace(data):
    traces = data["pressure"]
    assert len(traces) == len({t["run"] for t in traces})
    assert r.contents(r.OUT/"pressure.csv") == [
        {k:str(round(v,7) if isinstance(v,float) else v) for k,v in row.items()} for row in traces]
    stem = r.OUT/"paths/paths-pairs-reverse"
    original = stem.with_name(stem.name+"-host.csv")
    # The final two samples have different monotonic times in one UTC second.
    rows = original.read_text().splitlines()
    a,b = [row.split(",") for row in rows[-2:]]
    assert a[0] == b[0] and float(a[3]) < float(b[3])
    with tempfile.TemporaryDirectory() as folder:
        copied = Path(folder)/original.name
        for source in (original,*r.snapshots(original)):
            shutil.copyfile(source,Path(folder)/source.name)
        probe = copied.with_name(stem.name)
        assert r.pressure(probe)["finish"] == b[0]
        for field, value in ((0,rows[1].split(",")[0]), (3,a[3]), (2,"active"), (1,"another-run")):
            bad = b.copy()
            bad[field] = value
            copied.write_text("\n".join([*rows[:-1],",".join(bad)])+"\n")
            try:
                r.pressure(probe)
            except AssertionError:
                continue
            raise AssertionError("accepted a damaged load trace")
    print("Verified host trace boundaries, UTC rounding, monotonic order and snapshot identities")


def check_controls(data):
    rows=r.contents(r.OUT/"release-lists.csv")
    assert len(rows)==12 and set(Counter(t["order"] for t in rows).values())=={2}
    for summary,a,b in (("release_lists","sql","duck"),("positional_lists","v47","duck"),
                        ("relative_lists","sql","v47")):
        names={"sql":"z","duck":"d","v47":"v47"}
        ratios=[float(x[names[b]])/float(x[names[a]]) for x in rows]
        assert isclose(median(ratios),data[summary]["median"])
        assert data[summary]["wins"]==sum(v>1 for v in ratios)
    # Recover predecessors directly from the physical list order and warmup.
    counts=Counter()
    by_previous=defaultdict(list)
    for direction in ("forward","reverse"):
        prefix=r.OUT/"release-cross"/("archive-cross-lists-"+direction)
        records=r.contents(prefix.with_suffix(".csv"))
        assert len(records)==7*3*18
        previous=records[3*18-1]["engine"]
        for i in range(6):
            before={}
            total={}
            for j in range(3):
                idx=(3*(i+1)+j)*18
                block=records[idx:idx+18]
                engine=block[0]["engine"]
                counts[previous,engine]+=1
                before[engine]=previous
                previous=engine
                total[engine]=sum(int(x["us"]) for x in block)
            by_previous[before["sql"],before["duck"]].append(total["duck"]/total["sql"])
    assert len(counts)==6 and set(counts.values())=={6} and all(a!=b for a,b in counts)
    assert len(by_previous)==len(data["predecessors"])==4
    for group in data["predecessors"]:
        values=by_previous.pop((group["before_sql"],group["before_duck"]))
        assert len(values)==group["passes"] and isclose(median(values),group["median_list"])
    print("All six engine orders, predecessor balance and complete-list comparisons verified")


def check_entry_points():
    answers,queries=r.manifest()
    records=(r.OUT/"cli.log").read_text().splitlines()
    assert records[0]==f"reader {r.RELEASE}  -"
    assert records[-1]=="verified 36 one-shot queries and 36 REPL queries"
    expected=[]
    for line in (r.OUT/"archive.tsv").read_text().splitlines():
        name,q,files=line.split("\t")
        if name=="taxi":
            q=q.replace("'taxi/","'/store/parquet/taxi/")
        for digest in (queries[name]["bound"],r.digest(q)):
            expected.append(f"{name} {len(files.split())} {answers[name]} {digest}")
    assert records[1:-1]==expected and len(set(expected))==36
    print("All 18 statements checked via the launcher and prompt with both t and read_parquet")


def run():
    assert __debug__
    damaged_inputs()
    data=r.snapshot()
    # The SQL part of the dashboard must be verifiable from a source
    # archive without the historical positional runtime binaries.
    page=(ROOT/"PROGRESS.html").read_text()
    raw,script=re.findall(r'<script[^>]*>(.*?)</script>',page,re.S)
    panels=json.loads(raw)
    capabilities=checked()
    assert panels["sql"]==data and panels["capabilities"]==capabilities
    assert panels["sizes"]==size_history() and "showSizes(data.sizes)" in script
    sizes=panels["sizes"]
    positional=[r["bytes"] for r in sizes["rows"] if r["group"]=="Positional" and r["name"]!="v6"]
    changes=[b-a for a,b in zip(positional,positional[1:])]
    assert len(changes)==45 and median(changes)==644 and sum(d<1024 for d in changes)==30
    assert sizes["rows"][-1]["sha256"]==data["image"] and sizes["duck"]["sha256"]==r.DUCK
    print("60 packed sizes and 5 separate experiments match the dashboard and DuckDB binary")
    assert PAGE.read_text()==markdown(capabilities)
    assert "showSQL(data.sql)" in script and "showCapabilities(data.capabilities)" in script
    print(len(capabilities),"read SQL rows and dashboard data match the saved comparisons")
    check_main(data)
    check_trace(data)
    check_controls(data)
    check_entry_points()
    assert data["other"]["summary"]["pairs"]==224 and data["other"]["lists"]["passes"]==16
    for name in ("bound","paths","change","release_cross"):
        assert data[name]["summary"]["pairs"]==216
    old=json.loads((r.OUT/"fixtures.json").read_text())
    assert old["reader_sha256"]==r.WORKERS and not old["failures"] and old["valid_queries"]==173
    items=json.loads((r.OUT/"release-fixtures.json").read_text())
    assert [x["seed"] for x in items]==[918284,295017,44709,778991,1288339]
    for sample in items:
        assert sample["reader_sha256"]==r.RELEASE and sample["duckdb"]==data["version"]
        assert not sample["failures"] and sample["shards"]==27
        assert sample["valid_queries"]==236 and sample["expected_rejections"]==52
    print("Five seeded fixture reports match the release image and DuckDB version")


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Enable Python assertions")
    run()
