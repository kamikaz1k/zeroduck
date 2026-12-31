"""Replay S12 identity, cost, retention and capacity checks without a catalog or SDK."""

from functools import cache
from itertools import product
from statistics import median

from direct_evidence import ENGINES, WIDTHS, inspect_nodes
from evidence import DUCK_SHA, MIB, Partial, check, hexword
from rewrite_model import CASE, SEED, expected, histories

SEEDS = (SEED, SEED + 13)
STAGES = ("initial", "append", "compact", "substitute", "delete")


def schedule():
    for i, seed in enumerate(SEEDS):
        for j, n in enumerate(WIDTHS if not i else WIDTHS[::-1]):
            for k, e in enumerate(ENGINES if (i + j) % 2 else ENGINES[::-1]):
                yield seed, e, n, not (j or k)


@cache
def answers(seed):
    return {s: (len(rows), expected(rows)) for s, rows in histories(seed).items()}


def profile(spec, w, scan, pin):
    check(
        spec
        == dict(
            snapshot=pin,
            sql=CASE.sql,
            codec="zlib1",
            pool=dict(readers=w, batch_files=1, attempts=3, partial_mib=8, exchange_mib=512),
            options=dict(
                scan=scan,
                groups=256,
                scratch_mib=48,
                data_mib=16,
                reads=64,
                index_mib=2,
                index_gets=64,
                index_window=4,
                cache_pages=8,
                workers=6,
                frame=8,
                result_mib=64,
                stage_mib=4096,
                data_cache_mib=0,
                prefetch_files=False,
            ),
        ),
        "different rewrite trial limits",
    )


def check_history(rec, seed):
    check(
        rec["seed"] == seed and rec["duckdb"] == "2.0.1" and rec["iceberg"] == "0.12.0",
        "wrong rewrite fixture",
    )
    stages = rec["history"]
    pages = {}
    for doc, name, num, seq in zip(stages, STAGES, (16, 18, 6, 6, 6), (1, 2, 4, 6, 8), strict=True):
        check(
            doc["stage"] == name
            and doc["files"] == num
            and doc["size"] > 0
            and (doc["rows"], doc["answer"]) == answers(seed)[name],
            "wrong identity history",
        )
        x = doc["identity"]
        check(
            x["sequence"] == seq
            and x["field"] == 2
            and x["uuid"] == stages[0]["identity"]["uuid"]
            and int(x["snapshot"]) > 0,
            "incorrect snapshot history",
        )
        for key in (doc["pin"], x["manifest"], doc["source"], doc["root"], *doc["pages"]):
            hexword(key)
        pages[name] = set(doc["pages"])
        check(doc["root"] in pages[name], "missing root")
    check(
        len({s["identity"]["snapshot"] for s in stages}) == 5
        and len({s["pin"] for s in stages}) == 5,
        "repeated history",
    )
    inventory = set.union(*pages.values())
    released = inventory - pages["delete"]
    held = released - pages["initial"]
    check(
        held
        and held < released
        and rec["retention"]
        == dict(
            held=sorted(held),
            released=sorted(released),
            stale_rejected=True,
            removed=0,
        ),
        "unsafe retirement",
    )


def traffic(r, width):
    tx, rpc = r["traffic"], r["rpc"]
    check(
        set(tx) == {"data", "index"}
        and 1 <= rpc["peak_calls"] <= width
        and 1 <= rpc["instances"] <= width
        and rpc["accepted_reads"] == tx["data"]["get"]
        and rpc["worker_ns"] >= rpc["span_ns"] > 0,
        "bad worker totals",
    )
    check(
        all(
            t["put"] == t["tx"] == t["failed"] == 0 and t["get"] > 0 and t["rx"] > 0
            for t in tx.values()
        ),
        "unexpected write or failure",
    )


def validate(r, answer, e, n, scan, files, resumed=False):
    check(
        r["engine"] == e
        and r["worker"] == (Partial.binary_sha if e == "zero" else DUCK_SHA)
        and r["readers"] == n
        and r["scan"] == scan
        and r["batch"] == 1
        and r["inventory"] == files
        and r["tasks"] == r["files"] == files
        and r["answer"] == answer
        and 0 < r["peak_kib"] <= 256 * 1024,
        "unmatched snapshot answer",
    )
    traffic(r, n)
    check(
        r["index_bytes"] == r["traffic"]["index"]["rx"]
        and r["index_gets"] == r["traffic"]["index"]["get"]
        and r["launched"] == r["rpc"]["calls"]
        and r["ns"] > 0,
        "missing transfer",
    )
    if e == "zero":
        check(
            r["stats"]["peak_keys"] <= 256
            and r["stats"]["runs"] >= 1
            and 0 < r["stats"]["peak_scratch"] <= 48 * MIB,
            "expected spill",
        )
    if not resumed:
        check(
            r["handoff"] == "direct"
            and not r["retries"]
            and r["launched"] == files
            and r["charged_bytes"] == r["data_bytes"] == r["traffic"]["data"]["rx"]
            and r["charged_gets"] == r["data_gets"] == r["traffic"]["data"]["get"],
            "unexpected control charges",
        )


def replay(row, engine, n, seed, sweep):
    check_history(row, seed)
    initial = row["history"][0]
    profile(row["spec"], n, False, initial["pin"])
    a, b = row["fresh"], row["resumed"]
    for i, r in enumerate((a, b)):
        validate(r, initial["answer"], engine, n, False, 16, i)
    for key in (
        "answer",
        "plan_sha",
        "partial_sha",
        "partial_bytes",
        "data_bytes",
        "data_gets",
        "groups",
    ):
        check(a[key] == b[key], "changed plan or answer after restart")
    f = b["interrupted"]
    traffic(f, n)
    check(
        f["exclusive"]
        and f["accepted"] == f["active"] == 2 * n
        and f["late"] == 1
        and f["duplicate"] == 4 * n
        and f["retries"] == f["rpc"]["lost"] == 1
        and f["rpc"]["calls"] == 4 * n + 1
        and f["bytes"] == f["traffic"]["data"]["rx"]
        and f["reads"] == f["traffic"]["data"]["get"]
        and f["pause_ns"] > 0,
        "incomplete interruption",
    )
    if engine == "zero":
        check(0 < f["scratch"] <= 48 * MIB, "no spill at interruption")
    check(
        b["handoff"] == "disk"
        and b["epoch"] == 2
        and b["restarts"] == 1
        and b["storage_mode"] == "emulator"
        and b["retries"] == 2 * n + 1
        and b["restored"] == 2 * n
        and b["launched"] == 16 - 2 * n
        and b["supervised_ns"] - f["pause_ns"] > b["ns"]
        and b["head_corruption_rejected"]
        and b["index_corruption_rejected"]
        and b["csv_sha"] == a["answer"]["sha"]
        and b["csv_bytes"] == a["answer"]["bytes"],
        "wrong replay",
    )
    for key, charged, ix, data_cap, ix_cap in (
        ("rx", "charged_bytes", "bytes", 16 * MIB, 2 * MIB),
        ("get", "charged_gets", "gets", 64, 64),
    ):
        check(
            sum(t["traffic"]["data"][key] for t in (f, b)) == b[charged] <= data_cap
            and sum(t["traffic"]["index"][key] for t in (f, b)) == b["index_charged"][ix] <= ix_cap,
            "cost lost on restart",
        )
    controls = product(row["history"], ENGINES, (False, True)) if sweep else ()
    coverage = {}
    for sample, (stage, e, scan) in zip(row["controls"], controls, strict=True):
        r = sample["r"]
        check(sample["stage"] == stage["stage"], "omitted history")
        profile(sample["spec"], 2, scan, stage["pin"])
        validate(r, stage["answer"], e, 2, scan, stage["files"])
        check(
            coverage.setdefault((sample["stage"], scan), r["plan_sha"]) == r["plan_sha"],
            "different coverage",
        )


def verify(archive):
    nodes = archive["nodes"]
    inspect_nodes(nodes, "emulator")
    peaks = nodes["peak_kib"]
    groups, plans = {}, {}
    for row, (seed, e, n, sweep) in zip(archive["rows"], schedule(), strict=True):
        replay(row, e, n, seed, sweep)
        a, b = row["fresh"], row["resumed"]
        proof = (row["history"][0]["source"], a["plan_sha"], a["data_bytes"], a["data_gets"])
        check(plans.setdefault(seed, proof) == proof, "changed initial physical inventory")
        groups.setdefault((e, n), []).append((a, b))
    table = []
    for (e, n), pairs in sorted(groups.items()):

        def mid(fn, pairs=pairs):
            return round(median(fn(a, b, b["interrupted"]) for a, b in pairs), 2)

        table.append(
            dict(
                engine=e,
                readers=n,
                restored=2 * n,
                retries=2 * n + 1,
                clean=mid(lambda a, b, f: a["ns"] / 1e6),
                resumed=mid(lambda a, b, f: b["ns"] / 1e6),
                total=mid(lambda a, b, f: (b["supervised_ns"] - f["pause_ns"]) / 1e6),
                original=mid(lambda a, b, f: a["data_bytes"] + a["index_bytes"]),
                charged=mid(lambda a, b, f: b["charged_bytes"] + b["index_charged"]["bytes"]),
                reads=mid(lambda a, b, f: b["charged_gets"] + b["index_charged"]["gets"]),
                repeated=mid(lambda a, b, f: b["charged_bytes"] - a["data_bytes"]),
                exchange=mid(
                    lambda a, b, f: sum(
                        x["rpc"][k] for x in (f, b) for k in ("request_bytes", "response_bytes")
                    )
                ),
                scratch=mid(lambda a, b, f: f["scratch"]),
                disk=mid(lambda a, b, f: b["checkpoint_bytes"]),
            )
        )
    return dict(
        trials=len(archive["rows"]),
        controls=sum(len(r["controls"]) for r in archive["rows"]),
        peaks=peaks,
        table=table,
    )
