"""Reconstruct the native spill and SQL plan evidence without executing any engine."""
import argparse
import gzip
import json
from statistics import geometric_mean, median

from adaptive import orders
from adaptive_report import POLICY, reference
from audit import IMAGES, NATIVE, ROOT
from cases import digest, require

DIR = ROOT / "benchmarks/results/partitioned"
BEFORE = "0acfd7401169d498a99f25736c0e9a51b1ac166823f3814bc61748f02920f4b1"
ENGINES = ("before", "zero", "duck", "ice")
SIZES = dict(before=85976, zero=88472, duck=75508568, ice=32242944)
RECHECK = ["adgroups", "original38", "report-Q9-100", "report-Q14-100", "report-Q15-100", "join-random-groups"]
PRESSURE = ("ordered", "permuted", "groups", "repeated", "larger")
# Independent result and file digests, query bytes, flags and run coverage.
# The checks intentionally omit timings and variable kernel I/O accounting.
FIXTURES = {
    "stress": "872bd439be346ee75700da9eedd9b16a4e9fcdd58285caede3eaae45cbeadf33",
    "check": "8596188a7e76b4800766d722f4a111ec81fbd62bc14207ccd1fa023436b178b9",
    "plans": "a0e57f3e01115ca83123f8809bc5b0d024a10151f3ca0aba1fa7d7f1fa9cb7a4",
    "indexed": "09e6a33949aeaff40a192d7171c4ddedec1da1b55dcfc9b70970972d4b30b217",
}
ENVIRONMENT = dict(POLICY, stamp=dict(zero=NATIVE, **IMAGES))


def load(lane):
    data = gzip.decompress((DIR / (lane + ".jsonl.gz")).read_bytes())
    return [json.loads(line) for line in data.splitlines()]


def header(lane, item):
    cycles = {"recheck": 2, "startup": 6}.get(lane, 1)
    start = dict(mode="archive" if lane == "recheck" else lane, cycles=cycles,
                 only=RECHECK if lane == "recheck" else None)
    require(item == dict(start=start, environment=ENVIRONMENT, before=BEFORE), "engine, budget or recipe")
    return cycles


def verify_sql(lane, raw):
    header(lane, raw[0])
    pinned = [{k: v for k, v in row.items() if k not in ("output_bytes", "metrics")} for row in raw[1:]]
    require(digest(json.dumps(pinned, sort_keys=True).encode()) == FIXTURES[lane],
            "different fixtures, results or readers")
    rows = raw[2:-1]
    for r in rows:
        if lane == "check":
            require(r["checked"] == list(ENGINES) and set(r["output_bytes"]) == {"0", "1", "32"},
                    "missing scratch controls")
            for mib, physical in r["output_bytes"].items():
                require(0 <= physical <= (int(mib) << 20) + 65536, "spill exceeded query budget")
            if r["key"] in ("unique", "mixed-g", "mixed-w"):
                require(r["output_bytes"]["32"] > 1 << 20, "missing spill")
            if r["key"] == "skew":
                for physical in (r["output_bytes"]["32"], r["metrics"]["local_bytes"]):
                    require(7 << 20 <= physical <= 9 << 20, "one full partition")
            if r["key"] == "visible-skew":
                require(0 <= r["metrics"]["local_bytes"] <= 65536, "missed shared set")
        else:
            require({"zero", "ice", "duck"} <= r["results"].keys()
                    and set(r["results"].values()) == {"match"}, "unsuccessful comparison")
            if lane == "indexed":
                facts = r["metrics"]
                if r["key"].startswith("in-"):
                    require(not facts["pruned"], "incomplete posting union")
                if r["key"] == "spill-many":
                    require(facts["tasks"] == facts["peak_inflight"] == 2 and facts["peak_frame"] == 65568
                            and facts["worker_spill"] > 3423*65568 and facts["merge_spill"] > 0,
                            "missing multi-pass merge")
                if r["key"] == "spill-2047":
                    require(facts["refused"] == "local sorted-run scratch", "scratch failure missing")
                if r["key"] == "row-32750":
                    require(facts["refused"] == "output bytes" and facts["peak_frame"] == 32750*64,
                            "partial byte limit")
                if r["key"].startswith("text-"):
                    require(facts["partial_bytes"] == int(r["key"][5:])*64*5, "unpacked labels")
    return raw[-1]


def medians(samples, cold):
    result = {"rounds": len(samples)}
    metrics = {"ms": lambda r: r["ns"]/1e6, "cpuMs": lambda r: r["us"]/1e3,
               "cpus": lambda r: r["us"]*1000/r["ns"], "localMiB": lambda r: r["outblocks"]/2048,
               "maxProcessMiB": lambda r: r["rss"]/1024}
    if cold:
        metrics["openMs"] = lambda r: r["open"]/1e6
    for k, metric in metrics.items():
        result[k] = {e: round(median(metric(t[e]) for t in samples), 7) for e in ENGINES}
    return result


def verify(lane, raw, refs):
    cycles = header(lane, raw[0])
    cold = lane == "startup"
    keys = (["startup"] if cold else PRESSURE if lane == "stress" else
            [k for k in refs if k in RECHECK] if lane == "recheck" else list(refs)[1:37])
    if lane == "stress":
        pinned = [r for r in raw if "check" in r]
        require(digest(json.dumps(pinned, sort_keys=True).encode()) == FIXTURES[lane],
                "changed stress workload or result")
    out = {}
    require(len(raw) == 2+len(keys)*(1+8*cycles) and raw[-1] == dict(end=len(keys)),
            "incomplete measurements")
    stream = iter(raw[1:-1])
    for i, key in enumerate(keys, 1):
        case = next(stream)
        require(case["check"] == key and case["cpus"] == (1 if cold else 4), "CPU assignment or order")
        if lane != "stress":
            ref = refs[key]
            # The harness counts fact paths, while the manifest also counts the dimension.
            files = ref["files"] - int(key.startswith("join-"))
            require(case["files"] == case["inputs"] == files and not case["flags"]
                    and all(case[k] == ref[k] for k in ("sql", "sha", "rows")), "archive pin")
        samples = []
        for trial, order in enumerate(orders(ENGINES, cycles, 64311+i)):
            r = next(stream)
            values = r["values"]
            require(r["key"] == key and r["trial"] == trial and list(values) == list(order),
                    "unbalanced run")
            for e, value in values.items():
                require(value["sha"] == case["sha"] and value["rows"] == case["rows"], "wrong answer")
                for k in ("ns", "us", "rss", "outblocks", "inblocks"):
                    require(type(value[k]) is int and value[k] >= (0 if k.endswith("blocks") else 1),
                            "invalid measurement")
                if cold:
                    require(0 < value["open"] < value["ns"], "startup ordering")
                    for size, pages in zip((SIZES[e], refs["startup"]["bytes"]), value["pages"], strict=True):
                        require(pages[:2] == [(size + 4095)//4096, 0] and 0 <= pages[2] < 100,
                                "cold residency")
            samples.append(values)
        out[key] = medians(samples, cold)
    return out


def totals(items):
    data = [v["ms"] for v in items.values()]
    require(len(data) == 36, "archive coverage")
    return dict(
        ms={e: round(sum(row[e] for row in data), 5) for e in ENGINES},
        relative={e: round(geometric_mean(row[e]/row["zero"] for row in data), 6) for e in ENGINES},
        faster={e: sum(row["zero"] < row[e] for row in data) for e in ENGINES},
    )


def selected(archive):
    """Flag every case whose elapsed or CPU median rose by more than 5%."""
    return [k for k, row in archive.items()
            if any(row[m]["zero"] > row[m]["before"] * 1.05 for m in ("ms", "cpuMs"))]


def report():
    refs = reference()
    result = {k: verify(k, load(k), refs) for k in ("stress", "startup", "archive", "recheck")}
    result["controls"] = {k: verify_sql(k, load(k)) for k in ("check", "plans", "indexed")}
    require(selected(result["archive"]) == RECHECK, "retest selection differs from original medians")
    result["total"] = totals(result["archive"])
    result["sizes"] = SIZES
    return result


def dashboard(result):
    data = {k: result[k] for k in ("stress", "startup", "total", "sizes")}
    data["repeats"] = {
        k: {label: {m: result[lane][k][m] for m in ("ms", "cpuMs")}
            for label, lane in (("first", "archive"), ("repeat", "recheck"))}
        for k in selected(result["archive"])
    }
    return data


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--update", action="store_true")
    args = cli.parse_args()
    result = report()
    dest = DIR / "summary.json"
    plan = ROOT / "ROADMAP.json"
    if args.update:
        dest.write_text(json.dumps(result, indent=2) + "\n")
        text = plan.read_text()
        marker = '  "spillCheck":'
        if '  "partitionCheck":' in text:
            text = text[:text.index('  "partitionCheck":')] + text[text.index(marker):]
        rows = [f'    "{k}": {json.dumps(v)}' for k, v in dashboard(result).items()]
        block = '  "partitionCheck": {\n' + ",\n".join(rows) + "\n  },\n"
        plan.write_text(text.replace(marker, block+marker))
    require(json.loads(dest.read_bytes()) == result, "stale partitioned results")
    require(json.loads(plan.read_bytes())["partitionCheck"] == dashboard(result), "stale partition chart")
    print(result["total"])
