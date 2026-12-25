"""Recheck the full SQL, answers, schedule and Linux measurements from Actions."""
from argparse import ArgumentParser
from dataclasses import replace
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/"benchmarks"))
from sql import report as base
from sql.joins import study

FOUR = "0c53a17749ec5431aa02113db852fdbaaef18a052ab03a096209a8ec9c33d550"
# Reader, DuckDB threads, passes per direction (direct, join, full lists).
CONFIGS = {"release": ("sql-compact", 4, 8, 12, 6),
           "four": ("sql-four", 4, 4, 6, 0),
           "eight": ("sql-compact", 8, 4, 6, 0)}
PANELS = {"archive": "Primary SQL", "other": "Additional SQL", "joins": "Aggregate joins"}
LABELS = {"archive": base.EXPANDED, "other": base.ALTERNATE, "joins": study.LABELS}


def snapshot(path):
    line, stats, *info = path.read_text().splitlines()
    assert stats.startswith("cpu ")
    # Linux /proc/stat includes guest in user and guest_nice in nice.
    cpu = [int(x) for x in stats.split()[1:9]]
    assert len(cpu) == 8
    counters = {s.split()[0].rstrip(":"): int(s.split()[1]) for s in info}
    return dict(time=float(line), ticks=sum(cpu), steal=cpu[7], **counters)


def activity(stem):
    before, after = (snapshot(stem.with_suffix("."+t)) for t in ("before","after"))
    delta = {k: after[k]-v for k,v in before.items()}
    assert delta["ticks"] > 0 and delta["time"] > 0
    return dict(seconds=delta["time"], steal_pct=100*delta["steal"]/delta["ticks"],
                swap_in_pages=delta["pswpin"], swap_out_pages=delta["pswpout"],
                read_kib=delta["pgpgin"], major_faults=delta["pgmajfault"])


def inputs(folder):
    machine = (folder/"machine.txt").read_text()
    assert "nproc 4\n" in machine and "aarch64" in machine
    header = dict(field.split("=") for field in machine.splitlines()[0].split())
    assert re.fullmatch("[a-f0-9]{40}", header["commit"])
    assert header["run"].isdigit() and header["attempt"].isdigit()
    header["cpu"] = re.search(r"^Model name:\s+(.+)$", machine, re.M)[1]
    header["memory_kib"] = int(re.search(r"^MemTotal:\s+(\d+) kB", machine, re.M)[1])
    # check_inputs.sh compares the 140 hashes, including all original partitions.
    assert (folder/"inputs.log").read_bytes() == (base.OUT/"inputs.log").read_bytes()
    assert (folder/"fixtures.sha256").read_bytes() == (
        base.OUT.parent/"sql-compact/direct/fixtures.sha256").read_bytes()
    return header


def read(folder, config):
    header = inputs(folder)
    out = folder/config
    reader, threads, rounds, joins, lists = CONFIGS[config]
    sha = FOUR if config == "four" else base.SHARED
    name, image, width, first, *counts = (out/"config.txt").read_text().split()
    assert (name,image,int(width)) == (config,reader,threads) and first in study.DIRECTIONS
    assert list(map(int,counts)) == [rounds, joins, lists]
    assert (out/"fixtures.sha256").read_bytes() == (folder/"fixtures.sha256").read_bytes()
    data = {k: [] for k in PANELS}
    events = {}
    for direction in study.DIRECTIONS:
        for source, manifest in [("archive", base.manifest), ("other", base.other_manifest)]:
            answers, hashes = manifest()
            for design, count in [("pairs", rounds), ("lists", lists)]:
                if not count:
                    continue
                stem = out/f"{source}-{design}-{direction}"
                rows = base.read(stem, source, design, direction, count, sha, answers, hashes)
                key = source if design == "pairs" else source+"-lists"
                data.setdefault(key, []).extend(rows)
                events[stem.name] = activity(stem)
        pairs, host, _ = study.join_data(out, direction, joins, image=sha, host_stats=activity)
        events["joins-"+direction] = host
        data["joins"].extend(pairs)
    header.update(first=first, reader_sha256=sha, duckdb_threads=threads)
    return header, data, events


def summarize(data):
    summary = {}
    for source, labels in LABELS.items():
        pairs = data[source]
        stats, queries = base.summarize(pairs, labels=labels)
        assert list(queries) == list(labels)
        by_order = {s: base.summarize([p for p in pairs if p.order.startswith(s)], labels=labels)[0]["summed"]
                    for s in ("sql","duck")}
        directional = {s: base.summarize([p for p in pairs if p.direction == s], labels=labels)[0]["summed"]
                       for s in study.DIRECTIONS}
        summary[source] = dict(stats=stats, queries=queries, first_engine=by_order, directions=directional)
    summary["archive"]["without_q21"] = summary["archive"]["queries"]["google100"]["without"]
    first_ten = list(study.LABELS)[:10]
    summary["joins"]["longer_ten"] = base.summarize(
        [p for p in data["joins"] if p.case in first_ten], labels=study.LABELS)[0]["summed"]
    for source in ("archive","other"):
        if source+"-lists" in data:
            summary[source]["lists"] = base.pass_totals(data[source+"-lists"],labels=LABELS[source])
    return summary


def combined(samples):
    # A pass is identified by VM as well as order and repetition.
    assert samples and all(s.keys()==samples[0].keys() for s in samples)
    return {k: [replace(row, run=f"{i}/{row.run}") for i,s in enumerate(samples, 1) for row in s[k]]
            for k in samples[0]}


def audit(folders, config):
    observations = [read(f, config) for f in folders]
    runs = [dict(machine=header, activity=events, results=summarize(data))
            for header,data,events in observations]
    pooled = summarize(combined([data for _,data,_ in observations]))
    return dict(config=config, runs=runs, pooled=pooled)


def markdown(result):
    lines = [f"### {result['config']} · {len(result['runs'])} VM(s)", "",
             "| Panel | Pairs | ZeroDuck ms | DuckDB ms | Summed | Geometric | Faster | ≥2× | Full lists |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k,panel in result["pooled"].items():
        q = panel["stats"]
        lists = f"{panel['lists']['median']:.2f}×" if "lists" in panel else "—"
        lines.append(f"| {PANELS[k]} | {q['pairs']} | {q['z']:.2f} | {q['d']:.2f} | "
                     f"{q['summed']:.3f}× | {q['geometric']:.3f}× | {q['faster']}/{q['count']} | "
                     f"{q['double']}/{q['count']} | {lists} |")
    lines += ["", "Summed divides the sums of per-query medians. Full lists use the median of paired pass ratios.",
              "All 200 input hashes, binary hashes, SQL text, schedules and answers were checked.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    if not __debug__:
        sys.exit("Assertions must be enabled")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("config", choices=list(CONFIGS))
    parser.add_argument("folders", nargs="+", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    result = audit(args.folders, args.config)
    if args.json:
        args.json.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
    print(markdown(result))
