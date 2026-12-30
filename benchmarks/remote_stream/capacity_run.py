"""Selective reads and a metadata-only traversal of the supported-size model."""

import argparse
import json
import sys
from pathlib import Path
from trace import trace

from bench import session
from capacity import BROAD, CASES, FILES, GROUPS, MATCHES, NEAR, ROWS
from query import Options
from r2_pages import check, read_ticket, write_ticket
from summary import plan_summary, summarize

ENGINES = {"zi": "zero", "di": "duckdb", "bi": "duckbatch"}


def publish(**fields):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "movielens"))
    import live

    state = live.status()
    state["remoteStream"].setdefault("capacity", {}).update(fields)
    live.write(live.STATE, state)


def plan(conn, src, ref, out, live):
    n = ref["files"]
    groups = GROUPS * n
    check(not out.exists(), "choose a new destination")
    # The query planner may account for a PB, but the separate transport
    # rejects every Parquet request. No SQL reader runs on this path.
    opts = Options(
        engine="plan",
        frame=64,
        index_mib=512,
        data_mib=(src["dense_bytes"] + (1 << 20) - 1) >> 20,
        reads=groups,
    )

    def record(p):
        if p["files"] < 100_000 and p["files"] not in (1, 4096):
            return
        check(p["physical_gets"] == 0 and p["data_bytes"] == 0, "unexpected data GET")
        print(
            "planned", p["files"], "of", n, p["host_kib"], "KiB", round(p["ns"] / 1e9, 1), "s", flush=True
        )
        if live:
            publish(planning=dict(p, active=True))

    row = trace(conn, BROAD.sql, opts, record)
    check(
        "answer" not in row
        and "sql" not in row
        and row["files"] == row["inventory"] == n
        and row["groups"] == row["planned_gets"] == groups
        and row["planned_bytes"] == src["dense_bytes"]
        and row["plan_sha"] == ref["dense_sha"]
        and not row.get("http", {}).get("data_gets", 0),
        "incomplete broad traversal",
    )
    write_ticket(out, row)
    if live:
        publish(planning=plan_summary(row))
    print(
        "verified full plan",
        row["groups"],
        row["planned_bytes"],
        row["host_kib"],
        row["ns"] / 1e9,
        flush=True,
    )


def reads(conn, src, ref, out, live):
    options = dict(groups=128, frame=8, index_window=6, prefetch_files=True)
    out.mkdir(exist_ok=True)
    n = ref["files"]
    repeats = 3 if src["mode"] == "R2" else 1
    rows = []
    for rep in range(1, repeats + 1):
        # Rotate engine order. The miss is a correctness control, timed once.
        probes = list(CASES) if rep == 1 else list(CASES)[:2]
        if rep % 2 == 0:
            probes.reverse()
        for name in probes:
            case = CASES[name]
            keys = list(ENGINES)
            start = (rep - 1 + int(case.key != NEAR)) % len(keys)
            for tag in keys[start:] + keys[:start]:
                path = out / f"{name}-{rep}-{tag}.json"
                opts = Options(engine=ENGINES[tag], **options)
                if path.exists():
                    row = json.loads(path.read_text())
                    check(
                        row["options"] == vars(opts)
                        and row["rep"] == rep
                        and row["tag"] == tag
                        and row["case"] == name
                        and row["mode"] == src["mode"],
                        "stale trial",
                    )
                else:
                    row = trace(conn, case.sql, opts, lambda p: None, spool=True)
                    row.update(case=name, rep=rep, tag=tag)
                check(
                    row["answer"] == ref["cases"][name]["answer"]
                    and row["spool_verified"]
                    and row["inventory"] == n
                    and row["plan_sha"] == ref["plans"][name]
                    and row["files"] == row["groups"] == row["data_gets"] == (MATCHES if case.group else 0)
                    and not row["cache_hits"],
                    "incorrect stream or query result",
                )
                if not path.exists():
                    write_ticket(path, row)
                rows.append(row)
                print(
                    "matched",
                    name,
                    rep,
                    tag,
                    round(row["ns"] / 1e9, 3),
                    row["index_gets"],
                    row["data_bytes"],
                    row["host_kib"],
                    flush=True,
                )
                if live:
                    publish(trials=len(rows), results=summarize(rows, ref))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--area", type=Path, required=True)
    p.add_argument("--live", action="store_true")
    p.add_argument("--plan", action="store_true", help="only plan the full traversal")
    a = p.parse_args()
    pin = a.area / "pin"
    source = json.loads((a.area / "source.json").read_text())
    oracle = json.loads((a.area / "reference.json").read_text())
    check(
        oracle["files"] == source["files"]
        and source["rows"] == oracle["rows"] == source["files"] * GROUPS * ROWS
        and read_ticket(pin)["mode"] == source["mode"],
        "different sample",
    )
    if a.live:
        check(source["mode"] == "R2" and source["files"] == FILES, "unexpected live sample")
        publish(
            size=source["logical_bytes"],
            total=FILES,
            physical=source["physical_bytes"],
            index=source["audit_index_bytes"],
            build=round(source["build_s"], 1),
            audit=round(source["verify_s"], 1),
        )
    with session(pin) as transport:
        if a.plan:
            plan(transport, source, oracle, a.area / "dense.json", a.live)
        else:
            reads(transport, source, oracle, a.area / "reads", a.live)
