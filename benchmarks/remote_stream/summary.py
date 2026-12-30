"""Verify matching remote inputs before exposing measurements on the dashboard."""

import json
from collections import defaultdict
from pathlib import Path
from statistics import median

from r2_pages import check


def summarize(rows, ref):
    trials = defaultdict(list)
    inputs = {}
    for row in rows:
        name, tag = row["case"], row["tag"]
        check(row["answer"] == ref["cases"][name]["answer"], "incorrect SQL")
        check(row["mode"] == "R2" and row["inventory"] == ref["files"], "wrong dataset")
        opt = row["options"]
        check(
            row["engine"] == opt["engine"] == {"z": "zero", "d": "duckdb", "b": "duckbatch"}[tag[0]]
            and opt["scan"] == row["scan"] == (tag[1] == "s"),
            "wrong label",
        )
        signature = [
            row[k]
            for k in (
                "plan_sha",
                "files",
                "groups",
                "index_gets",
                "index_bytes",
                "planned_bytes",
                "planned_gets",
            )
        ]
        check(inputs.setdefault((name, tag[1]), signature) == signature, "mismatched plans")
        if tag[1] == "s":
            check(row["files"] == ref["files"], "scan incomplete")
        for kind in ("index", "data"):
            for field in ("bytes", "gets"):
                key = f"{kind}_{field}"
                check(row["http"].get(key, 0) >= row[key], "missing R2 operations")
        if tag[0] == "z":
            st = row["stats"]
            check(row["peak_slots"] <= 2 and st["consumed"] == max(row["files"], 1), "window exceeded")
            check(
                st["peak_keys"] <= opt["groups"] and st["peak_scratch"] <= opt["scratch_mib"] << 20,
                "spill quota",
            )
        if tag[0] == "b":
            check(
                row["peak_slots"] <= 2 and row["stats"]["consumed"] == max(row["files"], 1),
                "DuckDB batch window",
            )
        check(
            row.get("peak_index_pending", 0) <= min(opt.get("index_window", 1), opt["workers"]),
            "index queue",
        )
        # The initial no-cache baseline recorded hits and bytes only.
        if "cache_objects" not in row:
            check(
                opt["data_cache_mib"] == row["cache_bytes"] == row["cache_hits"] == 0, "missing cache count"
            )
        check(
            row.get("cache_objects", 0) <= 64 and row["cache_bytes"] <= opt["data_cache_mib"] * 1048576,
            "projection cache",
        )
        check(
            row["peak_pending"] <= opt["workers"]
            and row["decoded_cache"] <= opt["cache_pages"] * (256 << 10),
            "memory quotas",
        )
        if opt.get("prefetch_files"):
            check(
                row["peak_range_bytes"] <= row["peak_pending"] * (8 << 20) and opt["data_cache_mib"] == 0,
                "prefetch byte limit",
            )
        trials[(name, tag)].append(row)
    results = {}
    for (name, tag), group in sorted(trials.items()):
        r = group[0]

        def traffic(g):
            return g["http"]["index_bytes"] + g["http"].get("data_bytes", 0)

        out = dict(
            t=median(v["ns"] for v in group) / 1e9,
            n=len(group),
            mb=round(median(map(traffic, group)) / 1e6, 6),
            gets=int(median(v["http"]["index_gets"] + v["http"].get("data_gets", 0) for v in group)),
            slots=max(v["peak_slots"] for v in group),
            index=r["index_gets"],
            parquet=r["data_gets"],
            index_mb=round(r["index_bytes"] / 1e6, 5),
            host=round(max(v["host_kib"] for v in group) / 1024, 1),
            sql=round(max(v["sql"]["rss_kib"] for v in group) / 1024, 1),
            files=r["files"],
            groups=r["groups"],
            runs=r.get("stats", {}).get("runs", 0),
        )
        if name == "full-output" and "samples" in r:
            last = r["samples"][-1]
            check(
                len(group) == 1 and last["files"] == r["files"] and 0 < last["ns"] <= r["ns"],
                "incomplete physical time series",
            )
            out.update(
                last_file=last["ns"] / 1e9,
                tail=(r["ns"] - last["ns"]) / 1e9,
                cpu=(r["sql"]["user_us"] + r["sql"]["system_us"]) / 1e6,
                stage_mb=r["peak_stage"] / 1e6,
            )
        results.setdefault(name, {})[tag] = out
    return results


def plan_summary(plan):
    """Expose counters only after the ordered plan matches the publication audit."""
    h = plan["http"]
    check(
        plan["engine"] == "plan"
        and plan["mode"] == "R2"
        and "answer" not in plan
        and not h.get("data_gets", 0)
        and not h.get("data_bytes", 0),
        "unexpected data execution",
    )
    return dict(
        active=False,
        files=plan["files"],
        groups=plan["groups"],
        ns=plan["ns"],
        host_kib=plan["host_kib"],
        index_bytes=h["index_bytes"],
        index_gets=h["index_gets"],
        tree_peak_kib=plan["sampled_tree_kib"],
        planner_kib=plan["planner"]["rss_kib"],
    )


def verified_trace(row):
    check(
        row["files"] == row["inventory"] == row["stats"]["consumed"]
        and row["groups"] == 4 * row["files"]
        and row["case"] == "dense"
        and row["mode"] == "R2",
        "trace scope",
    )
    return dict(
        files=row["files"],
        total=row["inventory"],
        groups=row["groups"],
        ns=row["ns"],
        host_kib=row["host_kib"],
        sql_kib=row["sql"]["rss_kib"],
        index_gets=row["http"]["index_gets"],
        index_bytes=row["http"]["index_bytes"],
        physical_gets=row["http"]["data_gets"],
        data_bytes=row["http"]["data_bytes"],
        tree_kib=row["sampled_tree_kib"],
        verified=True,
        series=[[s["files"], s["host_kib"], s["tree_kib"]] for s in row["samples"]],
    )


def distinct_row(row):
    """A separate trial crosses the direct control's stage limit without aliases."""
    check(
        row["mode"] == "R2"
        and row["case"] == "distinct"
        and row["physical"]
        and row["files"] == row["inventory"] == row["data_gets"] == row["stats"]["consumed"] == 4097
        and row["answer"]["rows"] == 1048833
        and row["spool_verified"]
        and row["options"]["data_cache_mib"] == 0
        and row["peak_slots"] <= 2,
        "invalid distinct trial",
    )
    return dict(
        verified=True,
        files=row["files"],
        rows=row["answer"]["rows"],
        csv=row["answer"]["bytes"],
        host_kib=row["host_kib"],
        sql_kib=row["sql"]["rss_kib"],
        ns=row["ns"],
        stats=row["stats"],
        index_gets=row["http"]["index_gets"],
        physical_gets=row["http"]["data_gets"],
        bytes=row["http"]["index_bytes"] + row["http"]["data_bytes"],
    )


def scale_rows(trials, ref):
    # Compare a matched selection before and after the change in scheduling.
    # Never merge the no-reuse control into the model timings.
    labels = defaultdict(list)
    plans = {}
    for row in trials:
        check(not row["physical"] and not row["scan"], "not an indexed model run")
        options = row["options"]
        parallel = options.get("index_window", 1)
        if not options["data_cache_mib"]:
            check(
                row["cache_hits"] == 0
                and row["planned_bytes"] == row["data_bytes"]
                and row["planned_gets"] == row["data_gets"],
                "unexpected cache hit",
            )
            name = "ranged" if options.get("prefetch_files") else "fresh"
        else:
            name = "reuse"
        sig = tuple(
            row[k]
            for k in (
                "plan_sha",
                "files",
                "groups",
                "planned_gets",
                "planned_bytes",
                "index_gets",
                "index_bytes",
            )
        )
        check(plans.setdefault(row["case"], sig) == sig, "different streamed input")
        labels[f"{name}{parallel}"].append(row)
    return {name: summarize(group, ref) for name, group in labels.items()}


if __name__ == "__main__":
    import argparse
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "movielens"))
    import live

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--oracle", type=Path, required=True)
    p.add_argument("--live", action="store_true")
    p.add_argument("--model", action="store_true")
    p.add_argument("--defaults", action="store_true")
    p.add_argument("--ranges", action="store_true")
    p.add_argument("folders", nargs="+", type=Path)
    args = p.parse_args()
    reference = json.loads(args.oracle.read_text())
    records = [json.loads(f.read_text()) for d in args.folders for f in sorted(d.glob("*.json"))]
    summary = scale_rows(records, reference) if args.model else summarize(records, reference)
    if args.live:
        state = live.status()
        slot = (
            "scale" if args.model else "ranged" if args.ranges else "fast" if args.defaults else "measured"
        )
        state["remoteStream"][slot] = summary
        live.write(live.STATE, state)
    print(len(records), "trials checked", list(summary))
