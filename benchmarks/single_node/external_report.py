"""Replay every accepted result, refusal, CPU assignment and round of the SQL spill study."""

import argparse
import gzip
import json
from statistics import geometric_mean, median

import adaptive_report as previous
from adaptive import orders
from audit import ADAPTIVE, EXTERNAL, IMAGES, ROOT
from cases import digest, file_hash, require

DIR = ROOT / "benchmarks/results/external"
IMAGE = EXTERNAL
MANIFEST = "c447ba263cda973a3157eea68c9f95adbd96714b363045390a4b3f06e6c31140"
BINS = dict(adaptive=ADAPTIVE, external=IMAGE)
POLICY = dict(previous.POLICY, stamp=dict(zero=IMAGE, **IMAGES))
SIZES = dict(adaptive=79216, external=85056, duck=75508568, ice=32242944)
ENGINES = ("adaptive", "external", "bounded", "duck", "ice")
FOLLOW = ["MobilePhoneModel", "top100", "report-Q9-100", "join-supplier10", "join-nation10"]
PRESSURE = {
    "stress": (
        "distinct-68m",
        492020447,
        "04d77b23f1569ddfc7551fbee087b5b05135395453d52e5653a2a3c17f6dd6e3",
    ),
    "permuted": (
        "permuted-68m",
        544175979,
        "ed2fc8cdbc3f393ed383347e356e0b7e9677f0c22de092dd29a5340134437071",
    ),
    "labels": (
        "wide-160k",
        47533956,
        "c888157bc616e3d0324fd19feea2ebc2465d68bf2d47e57b99f9caed7c3a124e",
    ),
}
METRICS = {
    "ns": ("ms", 1e6),
    "us": ("cpuMs", 1e3),
    "outblocks": ("localMiB", 2048),
    "rss": ("maxProcessMiB", 1024),
    "open": ("openMs", 1e6),
}


def read(lane):
    raw = gzip.decompress((DIR / (lane + ".jsonl.gz")).read_bytes())
    return [json.loads(line) for line in raw.splitlines()]


def references():
    path = DIR / "oracle.json"
    require(file_hash(path) == MANIFEST, "capacity oracle drift")
    oracle = json.loads(path.read_bytes())
    cases = oracle["cases"]
    refused = {
        name: [
            c["key"]
            for c in cases
            if (name == "adaptive" and c.get("old_limit"))
            or (name not in IMAGES and (c.get("width_limit") or c.get("plan_limit")))
        ]
        for name in ENGINES
    }
    check = json.loads((DIR / "check.json").read_bytes())
    require(
        len({c["key"] for c in cases}) == len(cases) == 61
        and check
        == dict(
            cases=61,
            checks=381,
            cli_checks=12,
            denials=81,
            manifest=MANIFEST,
            probes=refused,
            reader=IMAGE,
        ),
        "native probe set",
    )
    capacity = []
    for c in cases:
        if not c.get("timed"):
            continue
        k = c["key"]
        status = {e: "refused" if k in refused[e] else "match" for e in ENGINES}
        capacity.append(
            dict(
                check=k,
                sha=c["sha"],
                sql=digest(c["sql"].encode()),
                rows=c["rows"],
                files=len(c["paths"]),
                engines=status,
                bytes=sum(oracle["files"][p]["bytes"] for p in c["paths"]),
            )
        )
    arch = [
        dict(c, engines=dict.fromkeys(SIZES, "match")) for c in list(previous.reference().values())[:37]
    ]
    require(arch[0]["check"] == "startup" and len(capacity) == 8, "case inventory")
    return dict(startup=arch[:1], capacity=capacity, archive=arch[1:]), check


def validate_sample(sample, e, case, cold):
    required = {"sha", "ns", "us", "rss", "outblocks", "inblocks", "rows"}
    extra = {"open", "code", "data"} if cold else set()
    require(
        isinstance(sample, dict)
        and set(sample) == required | extra
        and all(sample[k] == case[k] for k in ("sha", "rows")),
        f"answer or result fields {e}",
    )
    for k in required - {"sha"}:
        require(
            type(sample[k]) is int and sample[k] >= (0 if k.endswith("blocks") else 1),
            f"invalid {k} for {e}",
        )
    if cold:
        require(type(sample["open"]) is int and 0 < sample["open"] < sample["ns"], "open timing")
        for k, size in (("code", SIZES[e]), ("data", case["bytes"])):
            p = sample[k]
            require(
                isinstance(p, list)
                and len(p) == 3
                and all(type(x) is int for x in p)
                and p[:2] == [(size + 4095) // 4096, 0]
                and 0 <= p[2] < 100,
                f"page residency {k} for {e}",
            )


def reduce_case(samples):
    result = {"rounds": len(samples)}
    for k, (metric, div) in METRICS.items():
        if k == "open" and "open" not in samples[0]["external"]:
            continue
        result[metric] = {
            e: round(median(r[e][k] for r in samples) / div, 7) for e in ENGINES if e in samples[0]
        }
    return result


def stress(raw, lane, header):
    key, size, sha = PRESSURE[lane]
    text = lane == "labels"
    n, extra, scratch = (160001, 81, "2048") if text else (68000123, 250003, "1280")
    repeat = (
        (25204, "1a288809138e075663271986b5d893621504740f6b8d2a0b24bf111d35e4fd7d")
        if text
        else (1809027, "d8fb8a67b25c42e100399ec1d059a9a825e26acd9f4e0194ab9a286534ab3ee5")
    )
    paths = ["distinct-0.parquet", "distinct-1.parquet"]
    files = [
        dict(path=paths[0], rows=n, bytes=size, sha=sha),
        dict(path=paths[1], rows=extra, bytes=repeat[0], sha=repeat[1]),
    ]
    # First file is injective on [0,n), the second is a subset. Canonical CSV oracle.
    case = dict(
        key=key,
        order=None,
        sql="SELECT count(DISTINCT k) FROM t;",
        paths=paths,
        sha=digest((json.dumps([str(n)]) + "\n").encode()),
        rows=1,
    )
    limits = dict(adaptive=scratch, external=scratch, bounded=scratch + ",0/1048576")
    require(
        len(raw) == 2
        and raw[0] == dict(header, files=files, case=case, limits=limits)
        and set(raw[1]) == {"values", "end"}
        and raw[1]["end"] == 1,
        "stress input",
    )
    results = raw[1]["values"]
    require(
        tuple(results) == ENGINES and results["adaptive"] == dict(exit=2, error=""), "old reader refusal"
    )
    for e in ENGINES[1:]:
        validate_sample(results[e], e, case, False)
    values = reduce_case([{e: results[e] for e in ENGINES[1:]}])
    return {key: dict(values, scratchMiB=int(scratch), inputBytes=size + repeat[0], distinct=n)}


def replay(raw, lane, refs):
    cold = lane == "startup"
    follow = lane == "follow"
    cycles = 3 if cold else (4 if follow else 1)
    start = dict(lane="archive" if follow else lane, only=FOLLOW if follow else None, cycles=cycles)
    header = dict(start=start, cpus=1 if cold else 4, engines=BINS, environment=POLICY)
    if lane in PRESSURE:
        return stress(raw, lane, header)
    cases = [c for c in refs["archive"] if c["check"] in FOLLOW] if follow else refs[lane]
    i = 1 + len(cases)
    require(len(raw) > i and raw[0] == header and raw[1:i] == cases, "preflight " + lane)
    result = {}
    for seed, c in enumerate(cases, 54870):
        key = c["check"]
        engines = [k for k, state in c["engines"].items() if state == "match"]
        samples = []
        for num, order in enumerate(orders(engines, cycles, seed)):
            require(
                i < len(raw)
                and set(raw[i]) == {"key", "trial", "values"}
                and raw[i]["key"] == key
                and raw[i]["trial"] == num
                and list(raw[i]["values"]) == order,
                f"trial {key}/{num}",
            )
            values = raw[i]["values"]
            for e, sample in values.items():
                validate_sample(sample, e, c, cold)
            samples.append(values)
            i += 1
        result[key] = reduce_case(samples)
    require(raw[i:] == [dict(end=len(cases))], "incomplete or duplicated trial set")
    return result


def compare(group, metric="ms"):
    values = [v[metric] for v in group.values()]
    total = {e: sum(t[e] for t in values) for e in SIZES}
    ratios = {e: [t[e] / t["external"] for t in values] for e in SIZES if e != "external"}
    return dict(
        cases=len(group),
        ms={e: round(t, 6) for e, t in total.items()},
        geo={e: round(geometric_mean(v), 5) for e, v in ratios.items()},
        summed={e: round(total[e] / total["external"], 5) for e in ratios},
        wins={e: sum(x > 1 for x in v) for e, v in ratios.items()},
    )


def build():
    refs, check = references()
    panels = {}
    for lane in [*refs, *PRESSURE, "first", "follow"]:
        panels[lane] = replay(read(lane), "archive" if lane == "first" else lane, refs)
    archive = panels["archive"]
    groups = {
        "all": archive,
        "single": dict(list(archive.items())[:18]),
        "join": dict(list(archive.items())[18:]),
    }
    require(
        all(k.startswith("join-") == (i >= 18) for i, k in enumerate(archive)), "archive classification"
    )
    flagged = {
        k
        for lane in ("first", "archive")
        for k, v in panels[lane].items()
        if v["ms"]["external"] > 1.07 * v["ms"]["adaptive"]
    }
    require(set(FOLLOW) == flagged, "check follow-up selection")
    return dict(
        sha=IMAGE,
        bytes=SIZES,
        accepted={e: 61 - len(v) for e, v in check["probes"].items()},
        aggregate={k: compare(v) for k, v in groups.items()},
        cases=panels,
        diagnostic=compare(panels["first"]),
    )


def dashboard(summary):
    panels = summary["cases"]
    selected = {
        k: dict(ms=v["ms"], rounds=v["rounds"], localMiB=v["localMiB"])
        for lane in ("capacity", *PRESSURE)
        for k, v in panels[lane].items()
    }
    for k, v in summary["aggregate"].items():
        selected[k] = dict(ms=v["ms"], rounds=8, count=v["cases"])
    for k, metric in [("open", "openMs"), ("exit", "ms")]:
        selected[k] = dict(ms=panels["startup"]["startup"][metric], rounds=24)
    return selected


def timings(summary):
    lines = [
        "# Native SQL spill measurements",
        "",
        "All times in milliseconds. See the [methods, inputs and limits](README.md).",
        "A dash in the previous reader column means an explicit refusal.",
        "Forced spill bypasses the in-memory attempt. The archive and startup use automatic mode only.",
        "",
    ]
    panels = summary["cases"]

    def row(key, values):
        return (
            "| "
            + key
            + " | "
            + " | ".join(f"{values[e]:,.4f}" if e in values else "–" for e in ENGINES)
            + " |"
        )

    def start(title):
        lines.extend(
            [
                "## " + title,
                "",
                "| Case | Previous | ZeroDuck | Forced spill | DuckDB | Iceblood |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )

    start("Cold startup on one CPU, 24 rounds")
    for label, k in (("To first open", "openMs"), ("To exit", "ms")):
        lines.append(row(label, panels["startup"]["startup"][k]))
    lines.append("")
    start("Selected capacity cases, 8 or 10 rounds per engine")
    for k, v in panels["capacity"].items():
        lines.append(row(k, v["ms"]))
    lines.append("")
    start("Large physical checks, one observation per engine")
    for lane in PRESSURE:
        for k, v in panels[lane].items():
            lines.append(row(k, v["ms"]))
    lines.extend(
        [
            "",
            "## Local Linux filesystem output",
            "",
            "Median MiB charged by wait4, including result output. This is neither peak scratch nor a device write counter.",
            "",
            "| Case | Previous | ZeroDuck | Forced spill | DuckDB | Iceblood |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for lane in ["capacity", *PRESSURE]:
        for k, v in panels[lane].items():
            lines.append(row(k, v["localMiB"]))
    lines.append("")
    start("Archive, 8 rounds per engine and query")
    for k, v in summary["aggregate"].items():
        lines.append(row("Sum of medians · " + k, v["ms"]))
    for k, v in panels["archive"].items():
        lines.append(row(k, v["ms"]))
    lines.append("")
    start("Follow-up, 32 rounds on each case with a slowdown above 7% in either pass")
    for k, v in panels["follow"].items():
        lines.append(row(k, v["ms"]))
    lines.extend(
        [
            "",
            "Changes relative to the previous build. Positive values took more time.",
            "",
            "| Case | Diagnostic elapsed | Archive elapsed | Follow-up elapsed | Follow-up CPU |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for k, v in panels["follow"].items():
        cells = []
        for sample in (panels["first"][k]["ms"], panels["archive"][k]["ms"], v["ms"], v["cpuMs"]):
            cells.append(f"{(sample['external'] / sample['adaptive'] - 1) * 100:+.2f}%")
        lines.append("| " + " | ".join([k, *cells]) + " |")
    lines.extend(
        [
            "",
            "## Diagnostic recording",
            "",
            "The guest emitted every result before the host reported a shell warning.",
            "The archive above is a separate clean run. These diagnostic values never enter its totals.",
            "",
        ]
    )
    start("First run only")
    lines.append(row("Sum of medians", summary["diagnostic"]["ms"]))
    for k, v in panels["first"].items():
        lines.append(row(k, v["ms"]))
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh reviewed tables and dashboard")
    args = parser.parse_args()
    summary = build()
    for name, text in [
        ("timings.md", timings(summary)),
        ("summary.json", json.dumps(summary, indent=2) + "\n"),
    ]:
        p = DIR / name
        if args.write:
            p.write_text(text)
        require(text == p.read_text(), name + " stale")
    path = ROOT / "ROADMAP.json"
    data = json.loads(path.read_text())
    if args.write:
        # Keep the historical recordings intact and add the new lane alongside them.
        marker = '  "strategyCheck":'
        text = path.read_text()
        if '  "spillCheck":' in text:
            text = text[: text.index('  "spillCheck":')] + text[text.index(marker) :]
        require(text.count(marker) == 1, "missing dashboard marker")
        data["spillCheck"] = dashboard(summary)
        rows = [f'    "{k}": {json.dumps(v)}' for k, v in data["spillCheck"].items()]
        block = '  "spillCheck": {\n' + ",\n".join(rows) + "\n  },\n"
        path.write_text(text.replace(marker, block + marker))
    require(data["spillCheck"] == dashboard(summary), "stale spill dashboard")
    print(
        "Checked 36 original SQL cases, 8 capacity timings, 3 physical pressure trials,"
        " cold startup, diagnostic run, 5 follow-ups and the 61-case matrix."
    )


if __name__ == "__main__":
    main()
