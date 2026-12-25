"""Compare independently audited VMs, keeping the Apple reference separate."""
from collections import defaultdict
from pathlib import Path
from statistics import median
import csv
import io
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hosted import report
from sql import report as base
from sql.joins import study

OUT = base.OUT.parent / "hosted-arm64"
APPLE = base.OUT.parent / "sql-compact"
VMS = {"reference": ("forward", "release"),
       "a": ("reverse", "release four eight"),
       "b": ("forward", "four eight release"),
       "c": ("reverse", "eight release four")}
JOBS = {True: ("51722237110", "4ddca197168deed31f7b58a802b2a243f16916d1"),
        False: ("51722940107", "be7694c22d844891e983e8f346d3a3ea7bca77e2")}


def dispersion(data, field):
    """Median relative MAD across query blocks, each with its own median."""
    blocks = defaultdict(list)
    for p in data:
        blocks[p.run,p.case].append(getattr(p, field))
    values = []
    for group in blocks.values():
        assert len(group) in (4,6,8,12)
        m = median(group)
        values.append(median(abs(t-m) for t in group)/m)
    return median(values)


def apple():
    # Use both complete direct campaigns. Lists and joins are separate schedules.
    data = []
    for name in ("pairs", "pairs-repeat"):
        runs = {}
        for tag, manifest in (("archive",base.manifest), ("other",base.other_manifest)):
            for design,n in (("pairs",8), ("lists",6)):
                rows = []
                for direction in study.DIRECTIONS:
                    stem = APPLE/name/f"{tag}-{design}-{direction}"
                    rows += base.read(stem, tag, design, direction, n, base.SHARED, *manifest())
                runs[tag if design=="pairs" else tag+"-lists"] = rows
        data.append(runs)
    merged = report.combined(data)
    merged["joins"] = [p for d in study.DIRECTIONS
                       for p in study.join_data(APPLE/"direct", d, 12, image=base.SHARED)[0]]
    check = json.loads((APPLE/"summary.json").read_text())
    summary = report.summarize(merged)
    for tag in report.PANELS:
        old = check["joins"]["summary"] if tag == "joins" else check["controls"][tag+"-pairs"]
        for key in ("pairs", "faster", "double", "summed", "geometric", "z", "d"):
            assert old[key] == summary[tag]["stats"][key], (tag, key)
        if tag != "joins":
            assert check["controls"][tag+"-lists"]["median"] == summary[tag]["lists"]["median"]
    return merged


def vm_data(folder, name):
    direction, order = VMS[name]
    expected_run, expected_sha = JOBS[name=="reference"]
    if name != "reference":
        assert (folder/"order.txt").read_text().strip() == order
        assert base.contents(folder/"workers.csv") == [
            dict(reader=reader,case=case,peak_children=n)
            for reader,n in [("sql-compact","8"), ("sql-four","4")]
            for case in ("google100","clickbench")]
    measurements, metadata = {}, {}
    last = 0
    for config in order.split():
        header, data, events = report.read(folder, config)
        assert (header["run"],header["commit"]) == (expected_run,expected_sha)
        assert header["first"] == direction
        for d in (study.DIRECTIONS if direction=="forward" else reversed(study.DIRECTIONS)):
            # Within one direction we run each complete panel before moving on.
            for panel in ("archive", "archive-lists", "other", "other-lists", "joins"):
                if panel not in data:
                    continue
                stem = panel if panel=="joins" or panel.endswith("-lists") else panel+"-pairs"
                block = folder/config/f"{stem}-{d}"
                start, stop = [report.snapshot(block.with_suffix("."+suffix))["time"]
                               for suffix in ("before","after")]
                assert last <= start < stop, (name, config, block.name, last, start)
                last = stop
        measurements[config] = data
        metadata[config] = dict(machine=header, activity=events)
    return measurements, metadata


def overview(data):
    result = report.summarize(data)
    for key,panel in result.items():
        panel["relative_mad"] = {e: dispersion(data[key], e) for e in ("sql","duck")}
    return result


def collect(root=OUT):
    measurements, metadata = {}, {}
    for vm in VMS:
        measurements[vm],metadata[vm] = vm_data(root/vm, vm)
    experiment = {}
    for config in report.CONFIGS:
        by_vm = {v: values[config] for v,values in measurements.items() if config in values}
        pooled = report.combined(list(by_vm.values()))
        experiment[config] = dict(vms={k: overview(data) for k,data in by_vm.items()},
                                  pooled=overview(pooled))
    return dict(apple=overview(apple()), comparisons=experiment, metadata=metadata)


def detail(table):
    """One row per case, with a release estimate for every machine."""
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["panel","case","label","timed_pairs","zeroduck_ms","duckdb_ms","paired_speedup",
                     "summed_without_case","apple_paired_speedup"]+[f"{v}_paired_speedup" for v in VMS])
    release = table["comparisons"]["release"]
    for tag in report.PANELS:
        for name,p in release["pooled"][tag]["queries"].items():
            ratios = [vm[tag]["queries"][name]["r"] for vm in release["vms"].values()]
            writer.writerow([tag,name,p["label"],p["pairs"],*(round(x,5) for x in [
                p["z"],p["d"],p["r"],p["without"],table["apple"][tag]["queries"][name]["r"],*ratios])])
    return stream.getvalue()


def chart(table):
    """The compact dashboard needs only confirmed totals and per-VM ratios."""
    release = table["comparisons"]["release"]
    out = {}
    for key,title in report.PANELS.items():
        stats = release["pooled"][key]["stats"]
        out[key] = dict(label=title, count=stats["count"])
        for metric in ("summed","geometric","passes"):
            if metric=="passes" and key=="joins":
                continue
            def get(data):
                return data[key]["lists"]["median"] if metric=="passes" else data[key]["stats"][metric]
            values = [get(vm) for vm in release["vms"].values()]
            out[key][metric] = dict(perVM=values, median=median(values),
                                    pooled=get(release["pooled"]), apple=get(table["apple"]))
    machines = {k: table["metadata"][k]["release"]["machine"]["cpu"] for k in release["vms"]}
    return dict(machines=machines, panels=out)


def verify(root=OUT, write=False):
    table = collect(root)
    files = {"queries.csv": detail(table),
             "chart.json": json.dumps(chart(table), indent=2, allow_nan=False)+"\n"}
    for name,value in files.items():
        if write:
            (root/name).write_text(value)
        assert (root/name).read_text() == value, name
    return chart(table)


if __name__=="__main__":
    if not __debug__ or sys.argv[1:] not in ([],["--write"]):
        sys.exit("Usage: python3 benchmarks/hosted/campaign.py [--write]")
    print(json.dumps(verify(write=bool(sys.argv[1:])), indent=2))
