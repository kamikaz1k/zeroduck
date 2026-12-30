"""Audit the stream experiments and produce a small portable results bundle."""

import argparse
from collections import defaultdict
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / ".build/vm-input/stream"
RESULTS = ROOT / "benchmarks/results/stream"
# Measured repetitions, logical paths, output lines, pre-LIMIT groups and modes.
CASES = {
    "scalar": (7, 49, 1, 0, "z131072 d64"),
    "narrow": (7, 1024, 1, 0, "z131072 d64"),
    "small": (7, 49, 10, 1000, "z131072 d64"),
    "parts": (7, 49, 10, 200000, "z131072 d64 z32768 d16 z4096"),
    "ranked": (5, 49, 200000, 200000, "z131072 d64 z4096"),
    "orders": (5, 49, 10, 1500000, "z131072 d128"),
    "shards": (5, 1024, 10, 200000, "z131072 d64"),
    "wide": (5, 64, 171229, 171229, "z131072 z4096 d64"),
    "many.scalar": (3, 65537, 1, 0, "z8192 d512"),
    "many.group": (3, 65537, 196612, 196612, "z8192 d512"),
    "p65536": (3, 65536, 1, 0, "z131072 d512"),
    "p1000000": (3, 1000000, 1, 0, "z131072"),
    "million-control": (0, 1000000, 1, 0, "d512"),
    "parts.list": (7, 49, 10, 200000, "z131072 d64"),
    "many.group.list": (3, 65537, 196612, 196612, "z8192 d512"),
}
FIELDS = ("files", "runs", "passes", "peak_scratch", "read_bytes", "write_bytes", "groups", "peak_keys")


def check(ok, why):
    if not ok:
        raise ValueError(why)


def csv_text(rows):
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue()


def document(data):
    return json.dumps(data, sort_keys=True, indent=2) + "\n"


def collect(root):
    runs, queries = [], []
    identity, profiles, answers = {}, {}, {}
    for part in ("standard", "many", "paths", "lists"):
        remote = root / part
        names = {
            key: digest
            for digest, key in (
                line.split() for line in (remote / "programs.sha256").read_text().splitlines()
            )
        }
        version = (remote / "duck.txt").read_text().strip()
        check(version.startswith("v2.0.1 "), "DuckDB version")
        current = dict(duckdb=version, sha256=names)
        check(not identity or current == identity, "mixed images")
        identity = current
        runs.extend(csv.DictReader((remote / "runs.csv").read_text().splitlines()))
        queries.extend((remote / "queries.tsv").read_text().splitlines())
        for row in csv.DictReader((remote / "answers.csv").read_text().splitlines()):
            task = row["workload"]
            expected = (remote / f"{task}.expected").read_bytes()
            check(sha256(expected).hexdigest() == row["sha256"], task)
            check(len(expected.splitlines()) == int(row["rows"]) == CASES[task][2], task)
            if task.startswith("many."):
                check(expected == (FIXTURES / task.removesuffix(".list")).read_bytes(), task)
            if task == "p1000000":
                check(expected == b"64000000\n", task)
            if task == "parts":
                check(expected.startswith(b"49981,57\n40724,56\n"), "wrong winner")
            label = f"{task}-{row['mode']}"
            check(label not in answers, label)
            answers[label] = row["sha256"]
            if part != "paths" and row["mode"].startswith("d"):
                raw = json.loads((remote / (label + ".json")).read_text())
                system = raw["system"]
                profiles[label] = {
                    k: system[k]
                    for k in ("total_bytes_spilled", "peak_temp_dir_size", "peak_buffer_memory")
                }
                profiles[label]["row_groups"] = raw["query"]["total_row_groups_scanned"]
    failure = root / "paths/million-control-d512.error"
    if failure.exists():
        msg = failure.read_text().splitlines()[0]
        check("Out of Memory" in msg, "unexpected failure")
        identity["million_control_error"] = msg
    identity.update(
        answers=answers,
        profiles=profiles,
        native=json.loads((root / "native.json").read_text()),
        generated=json.loads((FIXTURES / "qa/reference.json").read_text()),
        many=json.loads((FIXTURES / "many.json").read_text()),
    )
    return {
        "runs.csv": csv_text(runs),
        "queries.tsv": "\n".join(queries) + "\n",
        "audit.json": document(identity),
    }


def verify(bundle):
    entries = defaultdict(list)
    for r in csv.DictReader(bundle["runs.csv"].splitlines()):
        entries[(r["workload"], r["mode"])].append(r)
    audit = json.loads(bundle["audit.json"])
    check([line.split("\t")[0] for line in bundle["queries.tsv"].splitlines()] == list(CASES), "queries")
    check(audit["native"]["duckdb_generated"] == audit["generated"]["cases"] == 361, "native cases")
    check(
        audit["native"]["cancellations"] == 2 and audit["native"]["clean_rejections"] >= 47, "failures"
    )
    check(audit["native"]["extra_answers"] >= 29 and audit["native"]["retry"] == 1, "extra trials")
    check(
        audit["native"]["orders_sha256"]
        == "06129b6a2ded2e53e6248e5357e7e0ff9863872faef77057128c06b70e914934",
        "1.5M ranked order counts",
    )
    check(audit["many"]["files"] == 65537, "physical input")
    proof = json.loads((RESULTS / "proofs.json").read_text())
    check(proof["images"]["stream"] == "sha256:" + audit["sha256"]["stream"], "stale proof")
    check(
        len({c["name"] for c in proof["local"]}) == 12
        and all(
            c["verdict"] == "PROVED" and c["conditions"] == c["second_solver_agreed"]
            for c in proof["local"]
        )
        and proof["negative_control"]["verdict"] == "REFUTED"
        and set(proof["negative_control"]["refuted_by"]) == {"z3", "bitwuzla"},
        "local proof coverage",
    )
    signals = json.loads((RESULTS / "io.json").read_text())
    check(
        signals["sha256"] == audit["sha256"]["stream"]
        and signals["checks"] == sum(signals["cases"].values()) >= 231
        and signals["cases"]["run_bounds"] >= 6
        and signals["cases"]["late_output"] >= 4,
        "I/O audit",
    )
    summary = []
    comparisons = 0
    for task, (reps, files, _, groups, modes) in CASES.items():
        answers = set()
        for mode in modes.split():
            trial = entries.pop((task, mode))
            check([int(t["round"]) for t in trial] == list(range(reps + 1)), (task, mode, "rounds"))
            label = f"{task}-{mode}"
            if task == "million-control" and "million_control_error" in audit:
                check(trial[0]["code"] == "1" and not reps, "control classification")
                continue
            check(all(int(t["ns"]) > 0 and t["code"] == "0" for t in trial), label)
            answers.add(audit["answers"][label])
            if mode.startswith("d") and task not in ("p65536", "million-control"):
                check(audit["profiles"][label]["row_groups"] == files, (label, "DuckDB row groups"))
            if mode.startswith("z"):
                cap = int(mode[1:])
                counts = {tuple(int(t[f]) for f in FIELDS) for t in trial}
                check(len(counts) == 1, (label, "variation in scratch"))
                n, runs, passes, peak, read, written, total, keys = counts.pop()
                check((n, total) == (files, groups) and keys <= cap, (label, n, total))
                check(0 <= read <= written and 0 <= peak <= 256 * (1 << 20), label)
                if groups <= cap:
                    check(not any((runs, passes, peak, read, written)), (label, "unnecessary spill"))
                else:
                    check(
                        runs >= 2 and passes >= 1 and peak > 0 and keys == cap, (label, "missing spill")
                    )
            if not reps:
                continue
            timed = trial[1:]
            comparisons += len(timed)
            observation = dict(workload=task, mode=mode, reps=reps)
            for key, value in (("median_ms", "ns"), ("median_peak_kib", "peak_kib")):
                observation[key] = round(
                    median(int(t[value]) for t in timed) / (1e6 if key == "median_ms" else 1), 3
                )
            observation.update({f: timed[0][f] for f in FIELDS})
            summary.append(observation)
        check(
            len(answers) == (0 if task == "million-control" and "million_control_error" in audit else 1),
            task,
        )
    check(not entries, entries)
    for left, right in (("scalar", "narrow"), ("parts", "shards")):
        check(audit["answers"][left + "-z131072"] == audit["answers"][right + "-z131072"], left)
    for workload, mode in (("parts", "z131072"), ("many.group", "z8192")):
        original = audit["answers"][f"{workload}-{mode}"]
        check(original == audit["answers"][f"{workload}.list-{mode}"], "list mismatch")
    print(f"{comparisons} successful timed observations. {len(summary)} configurations.")
    return csv_text(summary)


def check_chart(summary):
    """The static HTML is served without access to the guest or raw reports."""
    page = (ROOT / "benchmarks/movielens/index.html").read_text()
    embedded = page.split('<script type="application/json" id="exData">', 1)[1].split("</script>", 1)[0]
    measured = {
        row["workload"] + "-" + row["mode"]: [
            int(row["reps"]),
            float(row["median_ms"]),
            int(float(row["median_peak_kib"])),
            *[int(row[key] or 0) for key in ("peak_scratch", "runs", "passes")],
        ]
        for row in csv.DictReader(summary.splitlines())
    }
    check(json.loads(embedded) == measured, "dashboard measurements differ from summary.csv")
    print("Dashboard sample counts, medians, scratch bytes, run and pass counts match.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--import-run", type=Path)
    parser.add_argument("--output", type=Path, default=RESULTS)
    parser.add_argument(
        "--check-dashboard", action="store_true", help="audit the published static chart"
    )
    args = parser.parse_args()
    out = args.output
    if args.import_run:
        data = collect(args.import_run)
        data["summary.csv"] = verify(data)
        out.mkdir(parents=True, exist_ok=True)
        for name, content in data.items():
            (out / name).write_text(content)
    else:
        data = {p: (out / p).read_text() for p in ("runs.csv", "audit.json", "queries.tsv")}
        check((out / "summary.csv").read_text() == verify(data), "summary drift")
    if args.check_dashboard:
        check_chart((out / "summary.csv").read_text())
