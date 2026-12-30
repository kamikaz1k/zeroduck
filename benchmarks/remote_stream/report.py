"""Bundle only measurements and result hashes. Recheck without R2 or a VM."""

import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

import capacity
from cases import CASES as CENSUS
from model import CASES as MODEL
from r2_pages import check, hexword
from summary import distinct_row, plan_summary, scale_rows, summarize, verified_trace

ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "benchmarks/results/remote_stream"
DASHBOARD = ROOT / "benchmarks/results/movielens/status.json"
PB = 1953125
QUAD = 7812500
ALLOWED_TEXT = {
    "R2",
    "disk",
    "2.0.1",
    "zero",
    "duckdb",
    "duckbatch",
    "plan",
    "zi",
    "di",
    "bi",
    "zs",
    "ds",
    "distinct",
    *capacity.CASES,
    *(case.sql for case in capacity.CASES.values()),
    *CENSUS,
    *MODEL,
    *(case.sql for case in [*CENSUS.values(), *MODEL.values()]),
}
SHAPES = (
    "pb-reads1",
    "pb-uncached",
    "pb-prefetch6",
    "pb-physical6",
    "pb-ranging",
    "pb-repeat-2-1",
    "pb-repeat-2-6",
    "pb-repeat-3-1",
    "pb-repeat-3-6",
)


def read(path):
    return json.loads(path.read_text())


def answer(row):
    a = row["answer"]
    row["answer"] = {key: a[key] for key in ("bytes", "rows", "sha")}
    hexword(a["sha"])
    return row


def collect(base):
    def oracle(name):
        o = read(base / name)
        for r in o["cases"].values():
            answer(r)
        return o

    def trials(*folders):
        return [answer(read(p)) for name in folders for p in sorted((base / name).glob("*.json"))]

    def unique(name):
        return dict(
            source=read(base / name / "source.json"),
            ref=oracle(name + "/reference.json"),
            trials=[
                answer(read(base / name / (prefix + engine + ".json")))
                for prefix in ("", "paired-")
                for engine in ("zero", "duckbatch")
            ],
        )

    def supported(name):
        return dict(
            source=read(base / name / "source.json"),
            ref=oracle(name + "/reference.json"),
            trials=trials(name + "/reads"),
            planner=read(base / name / "dense.json"),
        )

    source = read(base / "source2/capture.json")
    source.pop("database_sha")
    return dict(
        capacity=dict(supported("capacity-r2"), cost_plan=read(base / "capacity-r2/preview.json")),
        smoke=supported("cap-smoke"),
        unique=unique("distinct-r2"),
        unique_local=unique("distinct-local"),
        census=dict(
            source=source,
            ref=oracle("reference.json"),
            defaults=trials("r2-fast6"),
            ranged=trials("r2-ranging", "r2-scan6"),
            trials=trials("r2-fast1", "r2-scan1", "r2-common1", "r2-output"),
        ),
        model=dict(
            source=read(base / "pb-r2/model.json"),
            ref=oracle("pb-oracle.json"),
            trials=trials(*SHAPES),
            superseded=trials("pb-reads6", "pb-fresh6"),
            dense=[answer(read(base / f"pb-{name}.json")) for name in ("dense", "duck", "spill")],
        ),
        local=dict(
            source=read(base / "quad/model.json"),
            ref=oracle("quad-oracle.json"),
            trials=trials("quad-small1", "quad-reuse2", "quad-reuse3"),
            planner=read(base / "dense-plan.json"),
        ),
    )


def public_values(obj):
    # Reports must contain only scalar measurements, named cases,
    # digests and the fixed SQL statements. Never copy a pin or row sample.
    if isinstance(obj, dict):
        for k, v in obj.items():
            check(
                k
                not in (
                    "preview",
                    "run",
                    "bucket",
                    "headers",
                    "endpoint",
                    "path",
                    "pin_file",
                    "uuid",
                    "manifest",
                ),
                "private field",
            )
            public_values(v)
    elif isinstance(obj, list):
        for v in obj:
            public_values(v)
    elif isinstance(obj, str):
        check(
            obj in ALLOWED_TEXT or re.fullmatch("[0-9a-f]{64}", obj),
            "unexpected report text",
        )
    else:
        check(
            obj is None or type(obj) in (int, bool) or type(obj) is float and math.isfinite(obj),
            "unexpected report value",
        )


def complete(rows, counts):
    got = Counter((r["case"], r["tag"]) for r in rows)
    check(got == counts, f"incomplete benchmark {counts - got} extra {got - counts}")


def check_runs(rows, ref, mode):
    matched = {}
    for r in rows:
        check(
            r["engine"]
            == r["options"]["engine"]
            == {"z": "zero", "d": "duckdb", "b": "duckbatch"}[r["tag"][0]]
            and r["scan"] == r["options"]["scan"] == (r["tag"][1] == "s"),
            "incorrect engine label",
        )
        check(r["mode"] == mode and r["inventory"] == ref["files"], "wrong snapshot")
        source = CENSUS if r["inventory"] == 45 else MODEL
        if r["case"] in capacity.CASES:
            source = capacity.CASES
        case = CENSUS["full-output"] if r["case"] == "distinct" else source[r["case"]]
        check(ref["cases"][r["case"]]["sql"] == case.sql and r["key"] == case.key, "wrong SQL case")
        check(r["answer"] == ref["cases"][r["case"]]["answer"], "incorrect answer")
        check(r["ns"] > 0 and r["external_ns"] >= r["ns"] and r["host_kib"] >= r["before_kib"], "timing")
        check(all(r[p]["rc"] == 0 and r[p]["rss_kib"] > 0 for p in ("planner", "sql")), "guest measurement")
        hexword(r["plan_sha"])
        key = r["case"], r["scan"]
        sig = r["files"], r["groups"], r["plan_sha"], r["planned_gets"], r["planned_bytes"]
        check(matched.setdefault(key, sig) == sig, "different file, mask or byte stream")
        o = r["options"]
        if o.get("prefetch_files"):
            check(
                r["peak_range_bytes"] <= r["peak_pending"] * (8 << 20) and o["data_cache_mib"] == 0,
                "data queue bytes",
            )
        check(
            1 <= o["frame"] <= 64
            and 1 <= o["workers"] <= 16
            and 0 <= o["cache_pages"] <= 32
            and 1 <= o.get("index_window", 1) <= 16
            and r["largest_page"] <= 256 << 10,
            "page or frame capacity",
        )
        check(
            r.get("peak_index_pending", 0) <= min(o.get("index_window", 1), o["workers"])
            and r["peak_pending"] <= o["workers"]
            and r["decoded_cache"] <= o["cache_pages"] * (256 << 10),
            "queue or cache capacity",
        )
        check(
            r.get("cache_objects", 0) <= 64 and r["cache_bytes"] <= o["data_cache_mib"] << 20, "disk cache"
        )
        if not o["data_cache_mib"]:
            check(not r["cache_hits"] and r["planned_bytes"] == r["data_bytes"], "unexpected data reuse")
        check(
            r["index_bytes"] <= o["index_mib"] << 20 and r["index_gets"] <= o["index_gets"], "index budget"
        )
        check(r["planned_gets"] <= o["reads"] and r["planned_bytes"] <= o["data_mib"] << 20, "data budget")
        check(
            r["data_gets"] + r["cache_hits"] == r["planned_gets"] and r["data_bytes"] <= r["planned_bytes"],
            "projection accounting",
        )
        check(
            r["answer"]["bytes"] <= o["result_mib"] << 20 and r["peak_stage"] <= o["stage_mib"] << 20,
            "disk quota",
        )
        if r["tag"][0] in ("z", "b"):
            check(
                r["peak_slots"] <= 2 and r["stats"]["consumed"] == max(1, r["files"]), "unreleased handoff"
            )
        if r["tag"][0] == "z":
            st = r["stats"]
            check(
                st["peak_keys"] <= o["groups"] and st["peak_scratch"] <= o["scratch_mib"] << 20,
                "spill budget",
            )
        if "samples" in r:
            prev = peak = 0
            for s in r["samples"]:
                check(
                    prev < s["files"] <= r["files"] and peak <= s["host_kib"] <= r["host_kib"],
                    "missed sample",
                )
                check(0 < s["tree_kib"] <= r["sampled_tree_kib"], "host tree measurement")
                prev, peak = s["files"], s["host_kib"]
            # Progress points are emitted per file. A true negative only
            # has process samples and the empty SQL schema witness.
            check(
                bool(prev) == bool(r["files"]) and r["samples_tree"] >= max(1, len(r["samples"])),
                "missing or unexpected per-file trace",
            )


def verify_unique(pack, mode):
    from distinct import expected

    rows, ref, src = pack["trials"], pack["ref"], pack["source"]
    check(
        src["mode"] == mode
        and ref["duckdb"] == "2.0.1"
        and src["files"] == ref["files"] == 4097
        and src["groups"] == 4097
        and src["rows"] == ref["rows"] == 4097 * 258,
        "distinct inputs",
    )
    target = expected(4097)
    target.pop("preview")
    check(ref["cases"]["distinct"]["answer"] == target, "wrong signed winner or unique keys")
    for prefetch in (False, True):
        group = [r for r in rows if r["options"].get("prefetch_files", False) == prefetch]
        complete(group, Counter([("distinct", "zi"), ("distinct", "bi")]))
        check(all(r["peak_pending"] == (6 if prefetch else 1) for r in group), "unexpected queue depth")
    check_runs(rows, ref, mode)
    for r in rows:
        check(
            r["physical"]
            and r["plan_sha"] == ref["plan_sha"]
            and not r["cache_hits"]
            and r["options"]["data_cache_mib"] == 0
            and r["spool_verified"]
            and r["data_gets"] == r["groups"] == r["files"] == r["stats"]["consumed"] == 4097
            and r["peak_slots"] == 2
            and r["peak_stage"] < src["size"],
            "lost a distinct object",
        )
        if r["tag"] == "zi":
            check(
                r["stats"]["peak_keys"] == 128
                and r["stats"]["runs"] > 4097
                and r["stats"]["groups"] == target["rows"],
                "incomplete spilled grouping",
            )
        else:
            check(r["stats"]["batches"] == 4097, "DuckDB did not stream")
    if mode == "R2":
        summarize(rows, ref)
        pub = src["publish"]["stream_data"]
        check(
            pub["PUT"] == 4097 and pub["tx"] == src["size"] == src["http"]["data_bytes"],
            "missing physical readback",
        )


def verify_capacity(pack, mode):
    """Check the supported-size model independently of generated dashboard text."""
    source, ref, rows, plan = (pack[k] for k in ("source", "ref", "trials", "planner"))
    n = capacity.FILES if mode == "R2" else 8192
    m = capacity.MATCHES
    sizes = source["sizes"]
    weights = (n - 2 * m, m, m)
    ranges = source["group_bytes"]
    total = sum(x * y for x, y in zip(weights, sizes, strict=True))
    check(
        source["mode"] == mode
        and ref["duckdb"] == "2.0.1"
        and ref["files"] == source["files"] == n
        and source["groups"] == n * capacity.GROUPS
        and ref["rows"] == source["rows"] == n * capacity.GROUPS * capacity.ROWS
        and source["physical_files"] == len(ranges) == len(sizes) == 3
        and all(80_000_000 <= z <= capacity.DATA_CAP for z in sizes)
        and source["physical_bytes"] == sum(sizes)
        and source["logical_bytes"] == total
        and (mode != "R2" or total >= 10**15),
        "inconsistent represented bytes or row counts",
    )
    check(
        all(
            len(parts) == capacity.GROUPS
            and sum(parts) < size
            and all(capacity.GROUP_CAP // 2 < x <= capacity.GROUP_CAP for x in parts)
            for size, parts in zip(sizes, ranges, strict=True)
        ),
        "bad sample extents",
    )
    total_ranges = sum(x * sum(y) for x, y in zip(weights, ranges, strict=True))
    check(set(ref["cases"]) == set(capacity.CASES), "wrong capacity probes")
    for name, case in capacity.CASES.items():
        check(
            answer(dict(answer=capacity.closed_form(case)))["answer"] == ref["cases"][name]["answer"],
            "capacity full-file reference",
        )
    check_runs(rows, ref, mode)
    counts = Counter((r["case"], r["tag"], r["rep"]) for r in rows)
    want = Counter(
        (name, tag, rep)
        for name, c in capacity.CASES.items()
        for tag in ("zi", "di", "bi")
        for rep in range(1, 4 if mode == "R2" and c.group else 2)
    )
    check(counts == want, "incomplete capacity trials")
    for r in rows:
        case = capacity.CASES[r["case"]]
        hits = m if case.group else 0
        slot = 1 if case.key == capacity.NEAR else 2
        slots = 0 if not hits else m if r["tag"] == "di" else 2
        check(
            r["spool_verified"]
            and not r["physical"]
            and not r["cache_hits"]
            and not r["options"]["data_cache_mib"]
            and r["options"]["prefetch_files"]
            and r["groups"] == r["files"] == r["data_gets"] == hits
            and r["peak_slots"] == slots
            and r["data_bytes"] == hits * ranges[slot][-1]
            and r["plan_sha"] == ref["plans"][r["case"]],
            "incomplete large-object reads",
        )
        if hits and r["tag"] == "zi":
            stats = r["stats"]
            check(
                stats["peak_keys"] == 128
                and stats["groups"] == capacity.KEYS
                and stats["runs"] > 1
                and stats["passes"] > 0,
                "missing large-file spill",
            )
    check(
        plan["mode"] == mode
        and plan["engine"] == plan["options"]["engine"] == "plan"
        and plan["files"] == plan["inventory"] == n
        and not plan["physical"]
        and not plan["scan"]
        and plan["key"] == capacity.COMMON
        and plan["planner"]["rc"] == 0
        and plan["groups"] == plan["planned_gets"] == plan["options"]["reads"] == n * capacity.GROUPS
        and plan["planned_bytes"] == source["dense_bytes"] == total_ranges
        and plan["plan_sha"] == ref["dense_sha"]
        and "answer" not in plan
        and "sql" not in plan
        and plan["index_bytes"] <= plan["options"]["index_mib"] << 20
        and plan["index_gets"] <= plan["options"]["index_gets"]
        and plan["peak_index_pending"] <= 6
        and plan["decoded_cache"] <= 8 << 18
        and plan["largest_page"] <= 256 << 10,
        "incorrect supported-size full plan",
    )
    hexword(plan["plan_sha"])
    prev = peak = 0
    for s in plan["samples"]:
        check(
            prev < s["files"] <= n
            and peak <= s["host_kib"] <= plan["host_kib"]
            and 0 < s["tree_kib"] <= plan["sampled_tree_kib"]
            and s["groups"] == capacity.GROUPS * s["files"]
            and s["physical_gets"] == s["data_bytes"] == 0,
            "invalid broad plan trace",
        )
        prev, peak = s["files"], s["host_kib"]
    check(prev == n and plan["ns"] > 0, "missing end of full plan")
    if mode == "R2":
        h = plan["http"]
        check(
            not h.get("data_gets", 0)
            and not h.get("data_bytes", 0)
            and h["index_bytes"] >= plan["index_bytes"] >= source["audit_index_bytes"]
            and h["index_gets"] >= plan["index_gets"] >= source["audit_index_gets"]
            and source["http"]["data_bytes"] >= source["physical_bytes"]
            and source["publish"]["stream_data"]["tx"] >= source["physical_bytes"],
            "missing independent publication audit or unexpected Parquet transfer",
        )
        results = summarize(rows, ref)
        preview = pack["cost_plan"]
        check(
            set(preview)
            == {
                "mode",
                "files",
                "row_groups",
                "index_gets",
                "index_bytes",
                "planned_data_gets",
                "planned_data_bytes",
                "fetched_data_gets",
                "fetched_data_bytes",
            },
            "unexpected cost fields",
        )
        for row in rows:
            if row["case"] != "far64":
                continue
            check(
                preview["mode"] == "plan"
                and preview["files"] == row["files"]
                and preview["row_groups"] == row["groups"]
                and preview["index_gets"] >= row["index_gets"]
                and preview["index_bytes"] >= row["index_bytes"]
                and preview["planned_data_gets"] == row["data_gets"]
                and preview["planned_data_bytes"] == row["data_bytes"]
                and preview["fetched_data_gets"] == preview["fetched_data_bytes"] == 0,
                "public preview differs from the observed ranges",
            )
        check(
            results["near64"]["zi"]["index"] < results["far64"]["zi"]["index"],
            "missing placement difference",
        )
        return dict(
            total=n,
            size=total,
            physical=sum(sizes),
            index=source["audit_index_bytes"],
            build=round(source["build_s"], 1),
            audit=round(source["verify_s"], 1),
            trials=len(rows),
            results=results,
            planning=plan_summary(plan),
        )


def verify(data):
    public_values(data)
    verify_unique(data["unique"], "R2")
    verify_unique(data["unique_local"], "disk")
    large = verify_capacity(data["capacity"], "R2")
    verify_capacity(data["smoke"], "disk")
    check(data["unique"]["ref"] == data["unique_local"]["ref"], "different distinct objects")
    c, m, q = (data[name] for name in ("census", "model", "local"))
    for pack, n, mode in [(c, 45, "R2"), (m, PB, "R2"), (q, QUAD, "disk")]:
        ref = pack["ref"]
        check(ref["files"] == n and ref["duckdb"] == "2.0.1", "wrong control")
        check_runs(pack["trials"], ref, mode)
        if pack is not c:
            src = pack["source"]
            check(
                src["files"] == n
                and src["groups"] == 4 * n
                and src["rows"] == ref["rows"]
                and src["mode"] == mode
                and src["posts"]["100"] == n,
                "model inventory",
            )
            hexword(ref["dense_sha"])
    check(
        c["source"]["memberships"] == 22481170
        and c["source"]["pin"]["rows"] == c["ref"]["rows"]
        and c["source"]["pin"]["groups"] == 1439,
        "missing coverage audit",
    )
    need = Counter({(k, t): 3 for k in ("selective", "absent", "rare") for t in ("zi", "di")})
    complete(c["defaults"], need)
    complete(c["ranged"], need + Counter([("selective", "zs"), ("selective", "ds")]))
    check_runs(c["defaults"] + c["ranged"] + c["trials"], c["ref"], "R2")
    check(
        all(
            r["options"].get("prefetch_files", False) and r["options"]["index_window"] == 6
            for r in c["ranged"]
        ),
        "missing range scheduling experiment",
    )
    fast = summarize(c["defaults"], c["ref"])
    ranged = summarize(c["ranged"], c["ref"])
    need.update(("all", t) for t in ("zi", "di", "zs", "ds"))
    need.update(("selective", t) for t in ("zs", "ds"))
    need.update(("full-output", t) for t in ("zi", "di", "bi"))
    complete(c["trials"], need)
    census = summarize(c["trials"], c["ref"])
    for case, measure in fast.items():
        for tag, row in measure.items():
            prior = census[case][tag]
            for k in ("files", "groups", "index", "parquet", "mb"):
                check(row[k] == prior[k] == ranged[case][tag][k], "different fast path inputs")
    for r in c["trials"] + c["ranged"] + c["defaults"]:
        check(r["physical"] and not r["cache_hits"], "physical snapshot only")
        if r["case"] == "absent":
            check(not r["data_bytes"] and not r["data_gets"], "miss downloaded data")
        if r["case"] == "full-output":
            check(r["spool_verified"] and r["options"]["prefetch_files"], "missing CSV readback")
            check(r["answer"]["rows"] == 17245 and r["answer"]["bytes"] > 65536, "incomplete CSV")
            if r["tag"] == "zi":
                check(r["stats"]["runs"] > 1, "no spill on full result")
    scale = scale_rows(m["trials"], m["ref"])
    pairs = Counter()
    for r in m["trials"]:
        o = r["options"]
        width = "ranges" if o.get("prefetch_files") else o.get("index_window", 1)
        pairs[r["case"], width, bool(o["data_cache_mib"]), r["tag"], r["rep"]] += 1
    want = Counter(
        (k, w, True, t, n)
        for k in ("local2048", "scatter512", "scatter2048")
        for w in (1, 6)
        for t in ("zi", "di")
        for n in (1, 2, 3)
    )
    want.update(("scatter512", w, False, t, 1) for w in (1, 6, "ranges") for t in ("zi", "di"))
    want.update((k, 1, True, t, 1) for k in ("one", "last", "long") for t in ("zi", "di"))
    check(pairs == want, "missing matched scatter trial")
    check_runs(m["superseded"] + m["dense"] + m["trials"], m["ref"], "R2")
    check(len(m["superseded"]) in (0, 8), "incomplete original page eviction experiment")
    complete(m["dense"], Counter([("dense", "zi"), ("dense", "bi"), ("dense-groups", "zi")]))
    summarize(m["dense"], m["ref"])
    dense, control, spill = m["dense"]
    for r in m["dense"]:
        check(
            r["files"] == PB and r["groups"] == 4 * PB and r["plan_sha"] == m["ref"]["dense_sha"],
            "dense omission",
        )
        check(
            r["stats"]["consumed"] == PB and r["cache_objects"] == m["source"]["physical_files"],
            "missing alias",
        )
        check(r["cache_bytes"] <= 1 << 20 and r["options"]["frame"] == 64, "dense cache")
    check(control["stats"]["batches"] == (PB + 63) // 64, "unexpected batch count")
    check(spill["stats"]["peak_keys"] == 1 and spill["stats"]["runs"] == PB, "did not exercise every spill")
    complete(
        q["trials"],
        Counter(
            (k, t)
            for k in ("one", "missing", "last", "scatter512", "local2048", "scatter2048", "long")
            for t in ("zi", "di")
        ),
    )
    p = q["planner"]
    check(
        p["files"] == QUAD
        and p["groups"] == 4 * QUAD
        and p["plan_sha"] == q["ref"]["dense_sha"]
        and p["engine"] == "plan"
        and "answer" not in p,
        "invalid isolated planner",
    )
    print(
        len(c["trials"]) + len(c["defaults"]) + len(c["ranged"]),
        "Census R2 queries,",
        len(m["trials"]) + len(m["dense"]),
        "model R2 queries,",
        len(data["unique"]["trials"]),
        "distinct R2 queries,",
        len(data["capacity"]["trials"]),
        "supported-size R2 queries,",
        len(q["trials"]) + len(data["unique_local"]["trials"]) + len(data["smoke"]["trials"]),
        "local queries,",
        len(m["superseded"]),
        "superseded comparisons checked",
    )
    unique = {
        (r["tag"], r["options"].get("prefetch_files", False)): distinct_row(r)
        for r in data["unique"]["trials"]
    }
    return dict(
        capacity=large,
        measured=census,
        fast=fast,
        ranged=ranged,
        scale=scale,
        trace=verified_trace(dense),
        control=verified_trace(control),
        unique=unique["zi", False],
        uniqueControl=unique["bi", False],
        uniqueRanges=unique["zi", True],
        uniqueControlRanges=unique["bi", True],
        spill=dict(
            s=round(spill["ns"] / 1e9, 2),
            host=spill["host_kib"],
            sql=spill["sql"]["rss_kib"],
            **spill["stats"],
        ),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, help="freshly measured campaign folder")
    p.add_argument("--output", type=Path, default=ARCHIVE / "measurements.json")
    p.add_argument("--live", action="store_true")
    p.add_argument("--check-dashboard", action="store_true")
    a = p.parse_args()
    report = collect(a.collect) if a.collect else read(a.output)
    summary = verify(report)
    if a.collect:
        # Keep all underlying runs inspectable.
        text = json.dumps(report, allow_nan=False, sort_keys=True, indent=2) + "\n"
        a.output.write_text(text)
    if a.live:
        import sys

        sys.path.insert(0, str(ROOT / "benchmarks/movielens"))
        import live

        state = live.status()
        state["remoteStream"].update(summary)
        live.write(live.STATE, state)
    if a.check_dashboard:
        state = read(DASHBOARD)
        s = state["remoteStream"]
        check(state["done"] and s["n"] == 5, "incomplete dashboard")
        for name, rows in summary.items():
            check(s.get(name) == rows, "stale dashboard " + name)
        print("All remote dashboard series agree with the recorded trials.")


if __name__ == "__main__":
    main()
