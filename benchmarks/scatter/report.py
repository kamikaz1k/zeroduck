"""Audit archived S13 trials against earlier original-file DuckDB and model references."""

import argparse
import json
import sys
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median

from package import BENCH, FILES

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "benchmarks/results"
HERE = RESULTS / "scatter"
DASH = RESULTS / "movielens/status.json"
sys.path.insert(0, str(ROOT / "benchmarks/remote_stream"))
from r2_pages import MIB, check, hexword, integer

ENGINES = ("zi", "di", "zs", "ds")
STUDIES = ("census", "capacity", "unique_local")
RAW = HERE / "measurements.json"
INITIAL = HERE / "initial/measurements.json"
# One interrupted control, recorded separately from a normal collection.
# Never substitute an earlier observation for the missing measurement.
STOP = ("selective", 2, 1, "direct")


def read(path):
    return json.loads(path.read_bytes())


def load(paths):
    result = {}
    for name, path in zip(STUDIES, paths, strict=True):
        with path.open() as src:
            result[name] = {
                "setup": json.loads(next(src)),
                "trials": [json.loads(line) for line in src],
            }
    return result


def expected(study):
    if study == "census":
        return list(product(["selective"], range(3), (1, 2, 4), (*ENGINES, "direct")))
    if study == "capacity":
        return [
            *product(("near64", "far64"), range(3), (1, 2, 4), ("zi", "di")),
            *product(("absent80",), [0], [4], ("zi", "di")),
        ]
    return list(product(["distinct"], [0], [4], ENGINES))


def audit_source(name, setup, arch, images):
    check(
        setup["version"] == "v2.0.1 (Cyanoptera) 8d78114e90" and setup["cpu_ids"] == [0, 1, 2, 3],
        "unmatched CPU or DuckDB",
    )
    check(setup["binary"] == images, "unverified images")
    source = arch["source"]
    if name == "census":
        check(
            setup["machine"] == "aarch64" and setup["batch"] == 4 and setup["runs"] == 3, "study design"
        )
        check(all(setup[k] == source["pin"][k] for k in ("files", "size", "rows")), "wrong corpus")
    else:
        pb = name == "capacity"
        check(
            setup["study"] == ("capacity" if pb else "distinct")
            and setup["batch"] == (2 if pb else 8)
            and setup["keys"] == (4096 if pb else 128)
            and setup["storage"] == ("tmpfs" if pb else "disk"),
            "scale configuration",
        )
        current = setup["source"]
        extra = (
            ("physical_bytes", "physical_files", "logical_bytes", "group_bytes") if pb else ("size",)
        )
        check(
            current["mode"] == "disk"
            and all(current[k] == source[k] for k in ("rows", "files", "groups", *extra)),
            "wrong scale fixture",
        )
    return source["pin"] if name == "census" else source


def validate_isolation(receipt, image):
    # Bind every source distributed to the handler to the same package
    # checked in the isolated guest. A clean checkout needs no .build files.
    members = {Path(p).name: sha256((BENCH / p).read_bytes()).hexdigest() for p in FILES}
    members["partial"] = image
    manifest = "".join(f"{members[n]}  {n}\n" for n in sorted(members))
    check(receipt["manifest_sha"] == sha256(manifest.encode()).hexdigest(), "package changed")
    check(receipt["image"] == image and receipt["architecture"] == "aarch64", "isolation image")
    check(receipt["uid"] == 65534 and receipt["python"] == "3.13.16", "isolation runtime")
    integer(receipt["guest_kib"], 512 * 1024, 1024 * 1024)
    sizes = {
        "winner": [128, 128, 112],
        "nullable": [48] * 3,
        "high": [147264],
        "all-null": [48] * 3,
        "limits": [80] * 3,
    }
    expected = {
        (name, batch, mode): size
        for name, entries in sizes.items()
        for batch, size in enumerate(entries, 1)
        for mode in ("cli", "handler")
    }
    results = {}
    for name, n, mode, size, sha in receipt["checks"]:
        check(expected.pop((name, integer(n, 1), mode), None) == integer(size, 48), "unexpected replay")
        check(results.setdefault((name, n), hexword(sha)) == sha, "handler output changed")
    check(not expected, "incomplete replay")
    return {
        "tasks": len(results),
        "invocations": len(receipt["checks"]),
        "guest_kib": receipt["guest_kib"],
    }


def audit(report, *, initial=False):
    folder = INITIAL.parent if initial else HERE
    legacy = read(RESULTS / "remote_stream/measurements.json")
    proofs = read(folder / "proofs.json")
    images = {k: v.removeprefix("sha256:") for k, v in proofs["images"].items()}
    images["plan"] = read(RESULTS / "remote_stream/proofs.json")["images"]["planner"].removeprefix(
        "sha256:"
    )
    check(set(report) == set(STUDIES), "missing study")
    tests = read(folder / "qualification.json")
    suites, comparisons = ([14, 6], 169) if initial else ([16, 7], 185)
    check(
        tests["suites"] == suites and tests["retries"] == 5 and tests["comparisons"] == comparisons,
        "missing generated comparisons",
    )
    summary = {"count": 0, "version": "2.0.1", "cases": {}, "qualification": tests}
    if not initial:
        summary["isolated"] = validate_isolation(read(HERE / "isolation.json"), images["partial"])
    for name in STUDIES:
        setup, rows = (report[name][k] for k in ("setup", "trials"))
        arch = legacy[name]
        source = audit_source(name, setup, arch, images)
        ref = arch["ref"]
        keys = [(r["case"], r["repeat"], r["readers"], r["method"]) for r in rows]
        grid = expected(name)
        if "stopped_at" in report[name]:
            check(
                not initial and name == "census" and report[name]["stopped_at"] == list(STOP),
                "unexpected interrupted trial",
            )
            grid.remove(STOP)
            summary["stopped_at"] = list(STOP)
        check(Counter(keys) == Counter(grid), "missing, duplicated or extra trial")
        comparison = {}
        for r, (case, rep, w, method) in zip(rows, keys, strict=True):
            check(r["answer"] == ref["cases"][case]["answer"], "independent answer mismatch")
            integer(r["ns"], 1)
            summary["count"] += 1
            if method == "direct":
                check(
                    r["threads"] == w and r["rc"] == 0 and not r.get("plan_sha"),
                    "invalid direct control",
                )
                continue
            indexed = method[1] == "i"
            zero = method[0] == "z"
            check(
                r["scan"] is (not indexed) and r["engine"] == ("zero" if zero else "duckdb"),
                "wrong method",
            )
            check(
                r["image"]
                == (
                    images["partial"]
                    if zero
                    else "d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627"
                ),
                "worker digest",
            )
            pool = r["pool"]
            batch = setup["batch"]
            check(
                r["inventory"] == source["files"]
                and pool
                == {
                    "readers": w,
                    "batch_files": batch,
                    "attempts": 2,
                    "partial_mib": 32,
                    "exchange_mib": 512,
                }
                and r["key_budget"] == setup.get("keys", 8192),
                "wrong pool or file count",
            )
            n = r["tasks"]
            check(n == r["stats"]["consumed"] == (r["files"] + batch - 1) // batch, "unmerged task")
            check(int(n > 0) <= r["peak_tasks"] <= min(n, w * 2), "unbounded task window")
            check(
                r["retries"] == 0
                and r["charged_gets"] == r["data_gets"] <= 65536
                and r["charged_bytes"] == r["data_bytes"] <= 8192 * MIB
                and r["planner"]["rc"] == r["gather"]["rc"] == 0,
                "transfer or completion mismatch",
            )
            check(
                r["worker_stage"] * w <= 8192 * MIB
                and 0 <= r["partial_bytes"] <= min(512, 32 * n) * MIB
                and 0 <= r["request_bytes"] <= n * 1_000_000
                and r["index_bytes"] <= 256 * MIB
                and r["index_gets"] <= 16384,
                "budget violation",
            )
            for k in (
                "worker_stage",
                "files",
                "groups",
                "data_bytes",
                "data_gets",
                "request_bytes",
                "partial_bytes",
                "index_bytes",
                "index_gets",
                "driver_kib",
                "worker_kib",
                "worker_cpu_us",
            ):
                integer(r[k])
            if zero:
                check(
                    r["stats"]["peak_keys"] <= r["key_budget"]
                    and max(r["worker_scratch"] or 0, r["stats"]["peak_scratch"]) <= 256 * MIB,
                    "peak keys or disk quota",
                )
                check(
                    r["partial_bytes"] >= 48 * n and (r["partial_bytes"] - 48 * n) % 16 == 0,
                    "invalid wire length",
                )
            # Check the actual occurrence, object and mask sequence, in addition to the final rows.
            if name == "census":
                baseline = next(
                    row
                    for row in arch["trials"]
                    if row["case"] == case and row["tag"] == ("zi" if indexed else "zs")
                )
                check(
                    all(
                        r[k] == baseline[k]
                        for k in ("plan_sha", "files", "groups", "data_bytes", "data_gets")
                    ),
                    "selection drift",
                )
            elif name == "capacity":
                hits = 0 if case == "absent80" else 64
                check(
                    r["plan_sha"] == ref["plans"][case]
                    and r["files"] == r["groups"] == r["data_gets"] == hits
                    and r["data_bytes"] == hits * 5764392,
                    "capacity mask drift",
                )
            else:
                check(
                    r["plan_sha"] == ref["plan_sha"] and r["files"] == r["groups"] == 4097,
                    "unique mask drift",
                )
                if zero:
                    check(
                        r["worker_runs"] > 0
                        and r["stats"]["runs"] > 0
                        and r["stats"]["groups"] == 1048833,
                        "missing spill",
                    )
            shared = tuple(
                r[k]
                for k in (
                    "plan_sha",
                    "files",
                    "groups",
                    "data_bytes",
                    "data_gets",
                    "index_bytes",
                    "index_gets",
                    "request_bytes",
                )
            )
            check(comparison.setdefault((case, indexed), shared) == shared, "mismatched engine plans")
        for case in sorted({r["case"] for r in rows}):
            subset = [r for r in rows if r["case"] == case]
            evidence = {"rows": ref["cases"][case]["answer"]["rows"], "methods": {}}
            for method in sorted({r["method"] for r in subset}):
                ms = [r for r in subset if r["method"] == method]
                trials = {}
                for w in sorted({r["readers"] for r in ms}):
                    batch = [r for r in ms if r["readers"] == w]
                    samples = [
                        round(r["ns"] / 1e6, 3) for r in sorted(batch, key=lambda t: t["repeat"])
                    ]
                    trials[str(w)] = {"ms": samples, "median": median(samples)}
                values = {"trials": trials}
                if method != "direct":
                    for k in (
                        "tasks",
                        "files",
                        "groups",
                        "data_bytes",
                        "index_bytes",
                        "index_gets",
                        "request_bytes",
                        "partial_bytes",
                        "peak_tasks",
                        "driver_kib",
                    ):
                        values[k] = max(r[k] for r in ms)
                    if method == "zi" and case == "distinct":
                        values.update(
                            worker_runs=ms[0]["worker_runs"],
                            merge_runs=ms[0]["stats"]["runs"],
                            peak_disk=ms[0]["stats"]["peak_scratch"],
                        )
                evidence["methods"][method] = values
            summary["cases"][case] = evidence
    return summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", nargs=3, type=Path, metavar=("CELL", "CAPACITY", "UNIQUE"))
    p.add_argument("--output", type=Path, default=RAW)
    p.add_argument("--live", action="store_true")
    p.add_argument("--check-dashboard", action="store_true")
    a = p.parse_args()
    evidence = load(a.collect) if a.collect else read(a.output)
    summary = audit(evidence)
    earlier = audit(read(INITIAL), initial=True)
    summary["initial"] = {"count": earlier["count"], "cases": earlier["cases"]}
    if a.collect:
        a.output.write_text(json.dumps(evidence, sort_keys=True, indent=2, allow_nan=False) + "\n")
    if a.live:
        sys.path.insert(0, str(ROOT / "benchmarks/movielens"))
        import live

        state = live.status()
        state["scatter"] = summary
        live.write(live.STATE, state)
    if a.check_dashboard:
        state = read(DASH)
        check(state["done"] and state["scatter"] == summary, "stale S13 dashboard")
    for name, item in summary["cases"].items():
        print(
            name,
            {
                m: [round(s["median"], 1) for s in v["trials"].values()]
                for m, v in item["methods"].items()
            },
        )
    print(summary["count"], "successful local trials. DuckDB and plan references agree.")


if __name__ == "__main__":
    main()
