"""Check the recorded component evidence and reproduce the summary, offline."""

import argparse
import csv
from collections import defaultdict
import json
from pathlib import Path
from statistics import median

RESULTS = Path(__file__).resolve().parents[1] / "results/tpch"
MODES = ("zero", "zero_index", "duck", "duck_index")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def read(folder, name):
    return json.loads((folder / (name + ".json")).read_text())


def times(folder, inputs):
    samples = defaultdict(dict)
    with (folder / "queries.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["dataset"], row["mode"], int(row["key"])
            run = int(row["round"])
            elapsed, probe = int(row["elapsed_ns"]), int(row["probe_ns"])
            require(run not in samples[key], ("duplicate", key, run))
            require(0 <= probe <= elapsed and elapsed > 0, key)
            require((probe > 0) == (key[1] == "duck_index"), key)
            samples[key][run] = elapsed
    totals = {}
    checked = 0
    for name, info in inputs.items():
        data = {}
        for mode in MODES:
            total = 0
            for trial in info["trials"]:
                key = name, mode, trial["key"]
                runs = samples.pop(key)
                require(sorted(runs) == list(range(1, 9)), key)
                total += median(runs.values())
                checked += len(runs)
            data[mode] = round(total / 1e6, 3)
        totals[name] = data
    require(not samples and checked == 960, "unexpected timed cases")
    return checked, totals


def build(folder, inputs, depths):
    costs = {}
    with (folder / "build.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            case = row["case"]
            require(case not in costs and int(row["peak_kib"]) > 0, case)
            costs[case] = int(row["elapsed_ns"])
            require(costs[case] > 0, case)
    direct = {
        k: round(costs.pop(k) / 1e6, 3)
        for k in ("sf1-capture", "sf1-backfill", "wide-capture", "wide-backfill")
    }
    # The 24 passes include the source once on each pass, with 8 bytes
    # of frame header per group. SF1 has no nulls and needs no validity map.
    burst = median(costs.pop(f"burst-{i}") for i in range(1, 4))
    rows = inputs["sf1"]["rows"] * 24
    elapsed = []
    for item in depths:
        level = item["levels"]
        ns = median(costs.pop(f"depth{level}-{i}") for i in range(1, 6))
        elapsed.append(round(ns / item["checks"] / 1000, 2))
    require(not costs, "unexpected build cases")
    return dict(
        extraction_ms=direct,
        replay_rows=rows,
        replay_key_bytes=rows * 8,
        replay_seconds=round(burst / 1e9, 4),
        replay_million_rows_s=round(rows * 1000 / burst, 2),
        depth_batch_us_per_probe=elapsed,
    )


def summarize(folder):
    refs = read(folder, "sf1-reference")
    inputs = read(folder, "input")
    pages = read(folder, "pages")
    edges = read(folder, "bounds")
    lists = read(folder, "postings")
    lance = read(folder, "lance")
    proofs = read(folder, "wide-proof")
    sf, wide = inputs["sf1"], inputs["wide"]
    require(len(refs["tables"]) == 8 and refs["scale_factor"] == 1, "SF1 inventory")
    require(sum(t["bytes"] for t in refs["tables"].values()) == refs["parquet_bytes"], "sizes")
    require([q["query"] for q in refs["queries"]] == list(range(1, 23)), "reference")
    require(sf["rows"] == refs["tables"]["lineitem"]["rows"] and not sf["nulls"], "lines")
    require((sf["files"], wide["files"]) == (49, 64) and wide["nulls"] > 0, "fixtures")
    for inp in (sf, wide):
        for trial in inp["trials"]:
            mask = int(trial["mask"], 16)
            require(mask.bit_count() == trial["files"] and mask < 1 << inp["files"], "mask")
            require(bool(mask) == bool(trial["count"]) == (trial["total"] != "NULL"), "miss")
    counts = refs["lineitem_match_counts"]
    probe = next(t for t in sf["trials"] if t["key"] == 15)
    require(sum(counts["part_15"]) == probe["count"] == 41, "part 15")
    require(
        int(probe["mask"], 16) == sum(1 << i for i, n in enumerate(counts["part_15"]) if n), "groups"
    )
    require(all(counts["q6"]) and sum(counts["q6"]) == 114160, "Q6 coverage")
    depths = pages["synthetic"]
    require([d["levels"] for d in depths] == [1, 2, 3, 4], "depth coverage")
    for d in depths:
        require(d["checks"] == d["hits"] + d["misses"] == d["real_leaves"] * 4 + 5, "checks")
        require(d["first_read_bytes"] == 32832 * d["levels"] + 8256, "read accounting")
    deep = depths[-1]
    require(deep["largest_tag"] > 59 * 10**12 and deep["real_leaves"] == 1024, "logical address")
    require(lists["probes"] == deep["checks"] and lists["matched"] == deep["hits"], "list probes")
    require(
        lists["returned_ids"]
        == sum(lists["counts"]) + (lists["matched"] - len(lists["counts"])) * lists["ordinary"],
        "ID count",
    )
    require(lists["max_ordinal"] + 1 == lists["groups"] and lists["boundary_ordinal"] > 2**32, "domain")
    require((pages["rejected"], edges["bad"], lists["bad"]) == (24, 6, 12), "negative cases")
    updates, static, change = edges["updates"], lance["static"], lance["changes"]
    n = updates["commits"]
    require(n == change["commits"] == 56 and updates["versions"] == n + 1, "history")
    require(updates["expected_sql"] == 4 * n + 1, "snapshot checks")
    for name in (
        "prior_pins",
        "lagging_pins",
        "refreshed_pins",
        "rechecked_after_optimization",
        "stale_negative_controls",
    ):
        require(change[name] == n, name)
    require(change["live_files"] == n * updates["files_per_pin"], "input files")
    require(n <= change["selected_files"] <= change["live_files"], "fallback files")
    require(change["unindexed_after"] == 0 and change["unindexed_rows"] > 0, "maintenance")
    require(static["mapped_keys"] == sf["keys"] and static["pairs"] == sf["memberships"], "maps")
    require(static["zero_pack_bytes"] == pages["actual"]["sf1"]["bytes"], "same pack")
    require(static["queries"] == static["side_btree_plans"] == static["full_btree_plans"] == 9, "B-tree")
    window = read(folder, "window")
    alternate = lance["window"]
    require(window["levels"] == [391, 79, 16, 4, 1] and window["files"] == 1024, "layout")
    require(window["rows"] == sf["rows"] and window["domain"] == lists["groups"], "same rows")
    require(window["raw_checks"] == sf["keys"] + 1 and window["bad"] == 16, "window checks")
    require(alternate["mapped_keys"] == window["keys"] == sf["keys"], "window map")
    require(
        alternate["pairs"] == window["memberships"]
        and alternate["zero_pack_bytes"] == window["index_bytes"],
        "window lists",
    )
    require(alternate["queries"] == len(window["trials"]) == len(sf["trials"]), "window queries")
    for first, last in zip(sf["trials"], window["trials"]):
        require(all(first[k] == last[k] for k in ("key", "count", "total")), "changed answer")
    trace = read(folder, "window-reads")
    ids = window["part_15"]
    require(len(ids) == trace["selected"] == 38 and sum(n for _, n in ids) == 41, "scattered key")
    require(
        len(trace["reads"]) == trace["short_reads"] == 8
        and sum(size for _, size in trace["reads"]) == trace["requested_bytes"] == 148144,
        "bytes",
    )
    require(trace["elf"] == proofs["images"]["tree-local"] and trace["malformed_maps"] == 16, "trace")
    inputs["window"] = window
    require(
        len(proofs["local"]) == 14
        and all(
            p["verdict"] == "PROVED" and p["conditions"] == p["second_solver_agreed"] > 0
            for p in proofs["local"]
        ),
        "proofs",
    )
    bad = proofs["negative_control"]
    require(bad["verdict"] == "REFUTED" and set(bad["refuted_by"]) == {"z3", "bitwuzla"}, "control")
    checked, elapsed = times(folder, inputs)
    repeat = folder / "repeat"
    runs = [
        dict(
            timed_answers=checked,
            sum_query_medians_ms=elapsed,
            builder_and_probe=build(folder, inputs, depths),
        )
    ]
    if repeat.exists():
        checked, elapsed = times(repeat, inputs)
        runs.append(
            dict(
                timed_answers=checked,
                sum_query_medians_ms=elapsed,
                builder_and_probe=build(repeat, inputs, depths),
            )
        )
    return dict(
        scope="local component tests, no object storage",
        reference_parquet_bytes=refs["parquet_bytes"],
        reference_queries=len(refs["queries"]),
        real_and_modified_keys=sf["keys"] + wide["keys"],
        total_timed_answers=sum(r["timed_answers"] for r in runs),
        runs=runs,
        directory_probes=sum(d["checks"] for d in depths),
        deepest_full_path_bytes=deep["first_read_bytes"],
        list_probes=lists["probes"],
        returned_ids=lists["returned_ids"],
        versioned_sql=updates["expected_sql"],
        replacements=n,
        lance_smaller_pct=round(
            100 * (1 - static["lance_map_btree"]["all_bytes"] / static["zero_pack_bytes"]), 1
        ),
        window_lance_smaller_pct=round(
            100 * (1 - alternate["lance_map_btree"]["all_bytes"] / window["index_bytes"]), 1
        ),
        selected_window_files=sum(t["files"] or window["files"] for t in window["trials"]),
        scanned_window_files=window["files"] * len(window["trials"]),
        fewer_candidate_files_pct=round(100 * (1 - change["selected_files"] / change["live_files"]), 1),
        local_proofs=len(proofs["local"]),
        spec_examples=sum(p["cases"] for p in proofs["local"]),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=RESULTS)
    parser.add_argument("--check", action="store_true", help="require an identical summary.json")
    args = parser.parse_args()
    data = summarize(args.folder)
    if args.check:
        require(data == read(args.folder, "summary"), "recorded summary differs")
    print(json.dumps(data, indent=2))
