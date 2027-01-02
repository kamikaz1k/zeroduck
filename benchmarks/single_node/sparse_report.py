"""Offline, answer-checked comparison of the Text control and sparse SQL reader."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
from statistics import median

from audit import IMAGES, OUTPUT, SPARSE, TEXT, check_order
from cases import BASE, require
from controls import SPACING

DIR = OUTPUT.parent/"sparse"
IMAGES_ALL = dict(zero=TEXT,new=SPARSE,**IMAGES)
SOURCES = ("first","repeat","confirm")
FAST = ("dense-","span131072-","negative-","positive-")


def reference(repeat):
    for name, path in (("spacing",SPACING),("translated",SPACING.with_name("offsets.json"))):
        for case in json.loads(path.read_bytes())["cases"]:
            key = case["layout"]+"/"+case["name"]
            if not repeat or key.startswith(FAST):
                yield (name,key,case["answer"],case["rows"])
    if not repeat:
        for line in (BASE/"sql/joins/answers.txt").read_text().splitlines():
            name, answer = line.split()
            yield ("archive","join-"+name,answer,None)


def verify(raw, repeat):
    first,*rows,last = raw
    n = 32 if repeat else 12
    require(first==dict(event="begin",mode="repeat" if repeat else "time",engines=IMAGES_ALL,
                        cpus=4,memory=5*2**30,rounds=n,arch="aarch64"),"machine or image drift")
    inputs = list(reference(repeat))
    require(len(rows)==len(inputs)==(8 if repeat else 40),"incomplete run")
    require(last==dict(event="end",failed=0,passed=Counter(c for c,*_ in inputs)), "run did not finish")
    for row,(category,key,answer,count) in zip(rows,inputs,strict=True):
        require((row["event"],row["category"],row["key"],row["sha"])==("checked",category,key,answer)
                and row["checks"]==dict.fromkeys(IMAGES_ALL,answer),"preflight "+key)
        require(len(row["trials"])==n,"sample count "+key)
        for trial in row["trials"]:
            require(set(trial)==set(IMAGES_ALL),"engine coverage "+key)
            for sample in trial.values():
                if count is None:
                    count = sample["rows"]
                require(sample["sha"]==answer and sample["rows"]==count and count>0,"wrong answer "+key)
                require(all(type(sample[m]) is int and sample[m]>0 for m in ("wall","cpu","rss")),
                        "invalid timing "+key)
        check_order([list(trial) for trial in row["trials"]], IMAGES_ALL, entry=True)
    return rows


def summarize(rows, extra=None):
    summary = {}
    for i,row in enumerate(rows):
        key,category = row["key"],row["category"]
        if category=="spacing":
            category = "bounded" if key.startswith(FAST) else "wide"
        trials = row["trials"]
        if extra is not None:
            require(extra[i]["key"]==key,"mismatched repeat")
            trials = trials+extra[i]["trials"]
        times = {e:median(t[e]["wall"] for t in trials)/1e6 for e in IMAGES_ALL}
        summary[key] = dict(category=category,ms=times)
    return summary


def replay():
    data = {}
    for name in SOURCES:
        payload = gzip.decompress((DIR/(name+".jsonl.gz")).read_bytes())
        data[name] = verify(list(map(json.loads,payload.splitlines())), name=="repeat")
    return {**{k:summarize(rows) for k,rows in data.items()},
            "pooled":summarize(data["first"],data["confirm"])}


def totals(summary, *categories):
    return {e:sum(r["ms"][e] for r in summary.values() if not categories or r["category"] in categories)
            for e in IMAGES_ALL}


def markdown(studies):
    lines = ["# Aggregate join timings", "",
             "All times are median milliseconds per query in fresh native processes. "
             "Totals sum the query medians. The pooled column set uses all 24 samples per engine per query "
             "from the two full runs. The separate 32-round repeat has no weight in those totals.",
             "", "[Method, scope and limitations](README.md) · [Machine-readable results](summary.json)", ""]
    for name,title in (("pooled","Pooled"), ("first","First run"), ("confirm","Confirmation"),
                       ("repeat","Fast-path repeat")):
        summary = studies[name]
        lines += ["## "+title,"","| Query | Text | Sparse | DuckDB | Iceblood |",
                  "|---|---:|---:|---:|---:|"]
        for k,v in summary.items():
            lines.append(f"| {k} | "+" | ".join(f"{ms:.3f}" for ms in v["ms"].values())+" |")
        for group in dict.fromkeys(v["category"] for v in summary.values()):
            lines.append(f"| **{group} total** | "+" | ".join(f"{t:.3f}" for t in totals(summary,group).values())+" |")
        lines.append("")
    return "\n".join(lines)


def outputs():
    studies = replay()
    return {DIR/"summary.json":json.dumps(studies,indent=2)+"\n",DIR/"timings.md":markdown(studies)}


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for path, content in outputs().items():
        if args.write:
            path.write_text(content)
        require(path.read_text()==content,"stale join report "+path.name)
    print("Checked all 4,864 timed answers and 352 preflights.")
