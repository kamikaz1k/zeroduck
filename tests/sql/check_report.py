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
from sql.joins import compact, promotion, study
from sql.joins.profile import report as profile
from sql.joins.balance import report as balance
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


def damaged_join_inputs():
    # A result from the wrong build, order or SQL text must not enter
    # the report, even when the CSV is otherwise a plausible schedule.
    source = study.OUT/"repeat"
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp)/"sample"
        shutil.copytree(source, dest)
        assert study.timed_joins(dest)["summary"]["pairs"] == 432
        log = (dest/"joins-forward.log").read_text()
        answer = next(l.split()[2] for l in log.splitlines() if l.startswith("answer "))
        query = next(l.split()[2] for l in log.splitlines() if l.startswith("text "))
        corruptions = [(dest/"joins-forward.log", token) for token in
                       (study.JOINS, r.DUCK, query, answer, study.sha(dest/"fixtures.sha256"))]
        corruptions.extend([(dest/"joins-reverse.csv",",1,0,sql,"), (dest/"inputs.log","OK")])
        for path,token in corruptions:
            old=path.read_text()
            assert token in old
            replacement = ",1,0,duck," if path.suffix == ".csv" else "invalid"
            path.write_text(old.replace(token, replacement, 1))
            try:
                study.timed_joins(dest)
            except (AssertionError, ValueError, KeyError):
                pass
            else:
                raise AssertionError(f"accepted incorrect join evidence in {path.name}")
            path.write_text(old)
    print(len(corruptions),"altered join digests, schedules and data checks rejected")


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


def check_join_profile(panels, page, script):
    archive = profile.audit()
    assert archive == json.loads((profile.OUT/"summary.json").read_text())
    trials = archive["campaigns"]
    assert panels["joinProfile"] == {k:trials[k] for k in (*profile.STANDARD,"check-extra")}
    assert 'id="profileView"' in page and 'view.onchange=drawProfile' in script
    assert profile.table(trials) in (profile.OUT/"README.md").read_text()
    assert trials["policy"]["image"] == trials["repeat"]["image"] == trials["switch"]["previous"]
    assert trials["combined"]["previous"] == trials["policy"]["previous"] == study.JOINS
    previously_behind = trials["check-extra"]["queries"]["supplier-total-gap"]
    assert previously_behind["old_vs_duck"] < 1 < previously_behind["r"]
    for trial in profile.STANDARD:
        t = trials[trial]
        assert t["summary"]["pairs"]==432 and t["long"]["pairs"]==240
        assert len(t["order_ratios"]) == (6 if t["previous"] else 2)
    # Independently reconstruct the policy and repeat columns from raw times.
    for name in ("policy","repeat"):
        times = defaultdict(lambda: defaultdict(dict))
        for direction in study.DIRECTIONS:
            for row in r.contents(profile.OUT/name/f"joins-{direction}.csv"):
                if int(row["round"]):
                    times[row["case"]][direction,int(row["round"])][row["engine"]]=int(row["us"])
        assert times.keys()==study.LABELS.keys()
        for key, values in times.items():
            q=trials[name]["queries"][key]
            assert len(values)==24
            for engine,metric in (("sql","z"),("duck","d"),("base","old")):
                if name=="repeat" and engine=="base":
                    continue
                assert q[metric]==median(pair[engine] for pair in values.values())/1000
            assert q["r"]==median(pair["duck"]/pair["sql"] for pair in values.values())
    notes = (profile.OUT/"profile.md").read_text()
    diag = archive["diagnostics"]
    for key,label in (("lineitem","Filtered lineitem"), ("lineitem-groups","Grouped lineitem"),
                      ("supplier10","100k suppliers")):
        before,after=diag[key]["old"],diag[key]["new"]
        assert (f'| {label} | {before["snappy_key"]:,} | {before["snappy_value"]:,} | '
                f'{before["snappy"]/before["worker"]:.1%} → {after["snappy"]/after["worker"]:.1%} |') in notes
    print("Checked experimental reader timings, worker profiles and both 18-join tables.")


def check_join_balance(panels, page, script):
    def close(a,b):
        assert isclose(a,b,abs_tol=6e-8), (a,b)

    archive=balance.audit()
    assert archive==json.loads((balance.OUT/"summary.json").read_text())
    assert panels["joinBalance"]==balance.chart(archive)
    assert 'id="balanceMode"' in page and 'showBalance(data.joinBalance)' in script
    assert archive["timed"]==17088 and archive["partials"]["checked"]==90
    assert len(archive["raw_sha256"])==125
    counted=archive["partials"]["queries"]
    assert len(counted)==5
    for n,target in (("random-key-dense",131072),("random-key-gap",131071),("random-groups",97)):
        assert counted[n]["1"]["records"]==target
        assert counted[n]["8"]["records"]>counted[n]["4"]["records"]>target
    writeup=(balance.OUT/"README.md").read_text()
    for table in (balance.table,balance.scale_table,balance.goal_table,balance.layout_table,
                  balance.partial_table,balance.caps_table,balance.burst.table,balance.evidence):
        assert table(archive) in writeup
    # Independently recompute the long-panel distribution and CPU identity.
    for width in (8,4):
        tag=f"profile-{width}"
        c=archive["campaigns"][tag]
        cells=defaultdict(list)
        for direction in study.DIRECTIONS:
            for row in r.contents(balance.OUT/tag/(direction+".csv")):
                if row["round"]=="0" or row["case"] not in list(study.LABELS)[:10]:
                    continue
                tasks=[int(t) for t in row["task_ns"].split("|")]
                wall,cpu=int(row["wall_ns"]),int(row["cpu_ns"])
                e=row["engine"]
                assert len(tasks)==width+(32 if e=="duck" else 0)
                loads=tasks[:width]
                cells[e].append((cpu,wall,width*max(loads)/sum(loads)-1,
                                 sum(tasks[width:]),sum(loads),max(loads)))
        for e,rows in cells.items():
            p=c["panels"]["long"][e]
            assert len(rows)==20*c["rounds"]
            cpu,wall,peak,extra,workers,top=map(list,zip(*rows))
            close(p["pooled_busy"],sum(cpu)/sum(wall))
            close(p["peak"],median(peak))
            close(p["weighted_peak"],width*sum(top)/sum(workers)-1)
            close(p["slack"],1-sum(cpu)/(width*sum(wall)))
            close(p.get("helper_share",0),sum(extra)/sum(cpu))
            close(p["schedule_limit"],max(0,1-p["sum_cpu"]/(width*p["sum_ms"])))
            assert p["ranks"]==sorted(p["ranks"]) and len(p["ranks"])==width
            close(p["ranks"][-1],1+p["peak"])
            assert isclose(p["elapsed_ratio"],p["work_ratio"]*p["busy_ratio"],abs_tol=3e-7)
        assert len(cells)==4
    # There are no markers in the matched-width run. Every width has
    # the same SQL and answers. Recompute the 1→8 factor independently.
    s=archive["scaling"]["metrics"]["main"]
    elapsed=defaultdict(list)
    for direction in study.DIRECTIONS:
        for row in r.contents(balance.OUT/"scale"/(direction+".csv")):
            if row["case"] in study.LABELS and row["round"]!="0":
                elapsed[row["engine"],row["width"],row["case"]].append(int(row["wall_ns"]))
    assert len(elapsed)==4*3*18 and all(len(v)==12 for v in elapsed.values())
    for e in balance.ENGINES:
        times=[sum(median(elapsed[e,w,n]) for n in study.LABELS) for w in ("1","4","8")]
        close(s["8"][e]["from_1"]["factor"],times[0]/times[2])
        close(s["8"][e]["from_4"]["factor"],times[1]/times[2])
    assert balance.idle_estimate(8,[49]*10)==.375
    assert balance.idle_estimate(4,[1]*12)==0
    assert balance.idle_estimate(8,[1]*12)==.25
    for w in ("4","8","repeat"):
        estimate=archive["estimates"][w]
        actual=archive["campaigns"]["layout-"+w]["queries"]
        assert len(actual)==len(estimate["rows"])==13
        for name,q in estimate["rows"].items():
            expected="groups-codec" if q["idle"]>.20 else "files-codec"
            assert q["choice"]==expected and q["estimate"]==actual[name][expected]["ms"]
    # The eight-CPU control changes only the number of candidate workers.
    # Check the complete paired comparisons independently from the raw timings.
    cap_rows=defaultdict(dict)
    for direction in study.DIRECTIONS:
        for row in r.contents(balance.OUT/"caps-8"/(direction+".csv")):
            if row["round"]!="0":
                key=row["case"],direction,int(row["round"])
                cap_rows[key][row["engine"]]=int(row["wall_ns"])
    assert len(cap_rows)==7*24 and all(len(row)==4 for row in cap_rows.values())
    caps=archive["campaigns"]["caps-8"]
    for name in balance.caps.ORDER:
        runs=[row for (n,_,_),row in cap_rows.items() if n==name]
        reference=[v["eight-workers"] for v in runs]
        assert len(reference)==24
        for engine in ("two-workers","four-workers"):
            times=[v[engine] for v in runs]
            comp=caps["comparisons"]["eight-workers/"+engine][name]
            close(comp["ms"],median(reference)/median(times))
            assert comp["wins"]==sum(a>b for a,b in zip(reference,times))
    # Reconcile the burst duration and output rate at each placement.
    for placements in archive["burst"]["metrics"].values():
        for config in placements.values():
            assert isclose(sum(config[n]["sum_ms"] for n in balance.burst.CASES),
                           config["all"]["sum_ms"],abs_tol=4e-7)
            close(16000/config["all"]["sum_ms"],config["all"]["qps"])
    # Reconstruct finish gaps from each pair of simultaneous clients.
    bursts=defaultdict(list)
    for direction in study.DIRECTIONS:
        for row in r.contents(balance.OUT/"burst"/(direction+".csv")):
            if row["round"]!="0":
                key=(row["pool"],row["engine"],row["case"],direction,row["round"])
                bursts[key].append((int(row["start_ns"]),int(row["finish_ns"])))
    assert len(bursts)==576
    gaps=defaultdict(list)
    for (pool,engine,name,_,_),((a,b),(c,d)) in bursts.items():
        fraction=abs(b-d)/(max(b,d)-min(a,c))
        for label in (name,"all"):
            gaps[pool,engine,label].append(fraction)
    assert len(gaps)==60
    for (pool,engine,label),fractions in gaps.items():
        m=archive["burst"]["metrics"][pool][engine][label]
        close(median(fractions),m["finish_fraction"])
    # Deliberately damage an otherwise valid sample without touching disk.
    first=r.contents(balance.OUT/"profile-8/forward.csv")
    duck,zero=first[0],first[1]
    def reject(row):
        try:
            balance.parse(row,8,"profile")
        except (AssertionError,ValueError):
            return
        raise AssertionError("accepted inconsistent CPU accounting")
    reject(dict(duck,task_ns="|".join(duck["task_ns"].split("|")[:8])))
    reject(dict(duck,queue_ns="0"))
    reject(dict(zero,wall_ns="0"))
    reject(dict(zero,measured_ns="0"))
    reject(dict(zero,first_tick=str(10**15)))
    print("Reconciled worker distributions, scaling, shard selection and two-client controls.")


def check_buffered(panels):
    data = promotion.snapshot()
    assert data == json.loads((promotion.OUT/"summary.json").read_text()) == panels["joinPromotion"]
    assert data["changed"] == 24 and data["baseline"] == study.JOINS
    assert data["image"] == profile.IMAGES["buffered-policy"] == panels["sizes"]["rows"][-3]["sha256"]
    assert data["joins"]["summary"] == panels["joinProfile"]["repeat"]["summary"]
    assert data["matched"] == panels["joinProfile"]["policy"]["relative"]
    checks = data["checks"]
    assert (checks["matched"],checks["rejected"],checks["cli"]) == (1180,260,132)
    assert checks["proof"] == study.local_proofs() and checks["extra_claims"] == 3
    assert checks["extra_conditions"] == 8
    measurements = defaultdict(list)
    for direction in study.DIRECTIONS:
        path = promotion.OUT/"isolation"/(direction+".csv")
        for row in r.contents(path):
            if int(row["round"]):
                key = row["case"], row["engine"].split("-")[0]
                measurements[key].append(int(row["us"]))
    for panel, names in (("archive",r.EXPANDED), ("other",r.ALTERNATE)):
        def total(key):
            cells = [measurements[name,key] for name in names]
            assert all(len(group)==16 for group in cells)
            return sum(median(group) for group in cells)
        assert isclose(total("old")/total("new"), data["isolation"][panel]["pooled"]["ratio"])
        c = data["controls"]
        pairs = c[panel+"-pairs"]
        assert pairs["pairs"] == len(names)*16
        assert list(pairs["queries"]) == list(names)
        assert all(len(points)==2 for points in pairs["series"].values())
        assert c[panel+"-lists"]["passes"] == 12
        multi = c[panel+"-join-baseline"]
        assert multi["pairs"] == len(names)*12 and len(multi["old_over_new_orders"]) == 6
        assert isclose(multi["old_over_new"]["summed"]*multi["duck_over_old"]["summed"], multi["summed"])
        assert isclose(sum(v["z"] for v in pairs["queries"].values()),pairs["z"])
        assert isclose(sum(v["d"] for v in pairs["queries"].values()),pairs["d"])
    # A launch-name swap must be reflected in the recorded executable digests.
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        log = (promotion.OUT/"isolation/forward.log").read_text()
        (folder/"forward.log").write_text(log.replace(r.BOUNDED,r.BUFFERED,1))
        try:
            promotion.isolation(folder)
        except AssertionError:
            pass
        else:
            raise AssertionError("An unverified swapped image was accepted")
    print("Buffered reader, prior reader, 32 single-table queries and swapped launch names audited")


def check_compact(panels):
    data = compact.snapshot()
    assert data == json.loads((compact.OUT/"summary.json").read_text()) == panels["compact"]
    assert compact.headlines(data) in (ROOT/"README.md").read_text()
    report = (compact.OUT/"README.md").read_text()
    assert study.timing_table(data["joins"]) in report
    assert compact.matched_table() in report
    # Round directly from the unrounded times in each trial. Rounding
    # microseconds to two decimal places in ms first can change the integer.
    rows = report.split("| Workload and raw calls |",1)[1].split("\n\n",1)[0].splitlines()[2:]
    controls = [data["screening"]["identical"], data["balanced"]["decoder"],
                data["balanced"]["sql"], data["repeat"], data["swapped"], data["holdout"]]
    trials = [(t["control"],t["duck"]) for t in controls]
    trials.extend((t["old_over_new"],t) for t in data["single"].values())
    for row,(control,duck) in zip(rows,trials,strict=True):
        assert isclose(control["z"],duck["z"])
        cells = [x.strip() for x in row.split("|")[2:-1]]
        times = [f"{v:,.0f}" for v in (control["d"],control["z"],duck["d"])]
        change = f"{control['z']/control['d']-1:+.1%}".replace("-","−")
        assert cells == [*times,change,f"{duck['summed']:.2f}×"],row
    assert data["image"] == r.SHARED and data["previous"] == r.BUFFERED
    assert data["duck"] == r.DUCK and data["checks"]["shared"]["cli"] == 132
    assert data["worker_paths"] == dict(buffered=1065532,decoder=1065532,shared=1060193,operations=1002870)
    for name,size in [("shared",74204), ("decoder",78404)]:
        c = data["checks"][name]
        assert c["bytes"] == size and c["saved"] == 82576-size
        assert (c["valid"],c["closed_form"],c["rejected"]) == (2383,6,521)
        assert (c["claims"],c["conditions"],c["emulated"]) == (27,67,2063)
    for panel, names in (("archive",r.EXPANDED),("other",r.ALTERNATE)):
        pairs = data["controls"][panel+"-pairs"]
        assert list(pairs["queries"]) == list(names) and pairs["pairs"] == 32*len(names)
        assert len(pairs["runs"])==4 and len(pairs["campaigns"])==2
        assert isclose(pairs["separate"],sum(t["d"] for t in pairs["runs"].values())/
                       sum(t["z"] for t in pairs["runs"].values()))
        lists = data["controls"][panel+"-lists"]
        assert lists["passes"] == 24 and all(c["passes"]==12 for c in lists["campaigns"])
        assert len({(row["run"],row["trial"]) for row in lists["rows"]}) == 24
        # Recompute without row pairing to check pooling by query, including
        # cases where the overall ratio lies outside either campaign's ratio.
        times = defaultdict(list)
        for folder in ("pairs","pairs-repeat"):
            for direction in study.DIRECTIONS:
                for row in r.contents(compact.OUT/folder/f"{panel}-pairs-{direction}.csv"):
                    if int(row["round"]):
                        times[row["case"],row["engine"]].append(int(row["us"]))
        for col,engine in (("z","sql"),("d","duck")):
            assert all(len(times[name,engine])==32 for name in names)
            assert isclose(pairs[col],sum(median(times[name,engine]) for name in names)/1000)
        cross = data["single"][panel+"-compact-control"]
        assert cross["pairs"] == 12*len(names) and len(cross["old_over_new_orders"]) == 6
        assert isclose(cross["duck_over_old"]["summed"]*cross["old_over_new"]["summed"],cross["summed"])

    # Independently reconstruct the summed medians from raw calls. Keep
    # all warmups out and never pool the screening runs into a headline.
    for folder, fields, samples in [
            ("identical",("sql","duck","base"),12), ("balanced",("sql","duck","base","decoder"),24),
            ("repeat",("sql","duck","base"),24), ("holdout",("sql","duck","base"),12),
            ("swapped",("sql","duck","base"),24),
            ("direct",("sql","duck"),24)]:
        cells = defaultdict(lambda:defaultdict(list))
        for direction in study.DIRECTIONS:
            for row in r.contents(compact.OUT/folder/f"joins-{direction}.csv"):
                if int(row["round"]):
                    cells[row["case"]][row["engine"]].append(int(row["us"]))
        assert len(cells) == (12 if folder=="holdout" else 18)
        assert all(set(cell)==set(fields) and all(len(v)==samples for v in cell.values())
                   for cell in cells.values())
        times = {k:sum(median(cell[k]) for cell in cells.values()) for k in fields}
        if folder == "balanced":
            for k in ("sql","base","decoder"):
                stats = data["balanced"][k]
                assert isclose(stats["duck"]["summed"],times["duck"]/times[k])
                if k != "base":
                    assert isclose(stats["control"]["summed"],times["base"]/times[k])
        elif folder == "direct":
            assert isclose(data["joins"]["summary"]["summed"],times["duck"]/times["sql"])
        else:
            stats = data["screening"][folder] if folder=="identical" else data[folder]
            old,new = ("sql","base") if folder=="swapped" else ("base","sql")
            assert isclose(stats["duck"]["summed"],times["duck"]/times[new])
            assert isclose(stats["control"]["summed"],times[old]/times[new])
    print("Compact layouts, proofs, checks, separate paired SQL runs and four-way join control audited")


def run():
    assert __debug__
    damaged_inputs()
    damaged_join_inputs()
    data=r.snapshot()
    # The SQL part of the dashboard must be verifiable from a source
    # archive without the historical positional runtime binaries.
    page=(ROOT/"PROGRESS.html").read_text()
    raw,script=re.findall(r'<script[^>]*>(.*?)</script>',page,re.S)
    panels=json.loads(raw)
    capabilities=checked()
    assert panels["sql"]==data and panels["capabilities"]==capabilities
    joined = study.snapshot()
    writeup = (study.OUT/"README.md").read_text()
    assert study.timing_table(joined["joins"]) in writeup
    assert study.timing_table(joined["history"]["hash"]) in writeup
    assert panels["joinStudy"] == {k:joined[k] for k in
                                   ("image","joins","history","extra","grouped_repeat","controls")}
    assert "showJoins(data.joinStudy)" in script and 'id="joinHistory"' in page
    check_join_profile(panels, page, script)
    check_join_balance(panels, page, script)
    check_buffered(panels)
    check_compact(panels)
    assert all(joined["extra"][k]["summary"]["pairs"] == 72 for k in ("dense","gap"))
    assert joined["joins"]["summary"]["pairs"] == 18*12*2
    remaining = joined["joins"]["without_scale"]
    assert remaining["pairs"] == 10*12*2 and remaining["count"] == 10
    for field in ("d","z"):
        assert isclose(remaining[field]+joined["joins"]["scale"][field], joined["joins"]["summary"][field])
    assert [stage["summary"]["pairs"] for stage in joined["history"].values()] == [432,432,216,432,432]
    assert joined["history"]["grouped"]["affected"] == list(study.GROUPED)
    assert joined["history"]["grouped"]["image"] == joined["grouped_repeat"]["image"]
    assert joined["grouped_repeat"]["summary"]["pairs"] == 432
    assert joined["history"]["bounded"]["image"] == joined["joins"]["image"]
    assert joined["extra"]["baseline"] == joined["history"]["grouped"]["image"]
    assert joined["cli"] == dict(queries=30,outputs=60)
    assert joined["proof"] == dict(proved=24,conditions=59,executions=2063,words=80,
                                    steps=12555,unchanged=7,refuted=3)
    assert joined["grouped_build"]["proof"]["proved"] == 21
    for stage in ("interval","reduce","grouped","bounded"):
        data_stage = joined["history"][stage]
        assert len(data_stage["affected_by_order"]) == 6
        assert sum(data_stage[k]["previous_over_current"]["count"] for k in ("eligible","fallback")) == 18
    assert all(len(joined[k]["variants"]) == 3 for k in ("placements","placement_repeat"))
    assert joined["controls"]["archive-pairs"]["pairs"] == 18*8*2
    assert joined["controls"]["other-pairs"]["pairs"] == 14*8*2
    assert joined["controls"]["archive-join-control"]["pairs"] == 18*6*2
    seen = defaultdict(lambda: defaultdict(dict))
    for order in ("forward", "reverse"):
        for row in r.contents(study.OUT/"repeat"/f"joins-{order}.csv"):
            trial = int(row["round"])
            if trial:
                seen[row["case"]][order,trial][row["engine"]] = int(row["us"])
    assert seen.keys() == joined["joins"]["queries"].keys()
    assert 'id="joinFocus"' in page and 'focus.onchange=renderJoinHistory' in script
    for version in [*joined["history"].values(), joined["grouped_repeat"]]:
        assert {k:q["sql"] for k,q in version["queries"].items()} == {
            k:q["sql"] for k,q in joined["joins"]["queries"].items()}
    for key, pairs in seen.items():
        assert len(pairs) == 24
        q = joined["joins"]["queries"][key]
        assert isclose(median(p["sql"] for p in pairs.values()), q["z"]*1000)
        assert isclose(median(p["duck"] for p in pairs.values()), q["d"]*1000)
        assert isclose(median(p["duck"]/p["sql"] for p in pairs.values()), q["r"])
    print("18 join statements, all timed pairs, test digests and single-table controls audited")
    assert panels["sizes"]==size_history() and "showSizes(data.sizes)" in script
    sizes=panels["sizes"]
    positional=[r["bytes"] for r in sizes["rows"] if r["group"]=="Positional" and r["name"]!="v6"]
    changes=[b-a for a,b in zip(positional,positional[1:])]
    assert len(changes)==45 and median(changes)==644 and sum(d<1024 for d in changes)==30
    builds = {x["name"]:x for x in sizes["rows"]}
    assert builds["SQL"]["sha256"]==data["image"] and sizes["duck"]["sha256"]==r.DUCK
    assert builds["Buffered"]["bytes"]==82576
    assert [(x["name"],x["bytes"],x["sha256"]) for x in sizes["rows"][-2:]] == [
        ("Decoder",78404,r.DECODER), ("Shared",74204,r.SHARED)]
    assert [v["image"] for v in joined["history"].values()] == [v["sha256"] for v in sizes["rows"][-8:-3]]
    print("68 packed sizes and 5 separate experiments match the dashboard and DuckDB binary")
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
