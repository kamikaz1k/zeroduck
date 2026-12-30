"""Verify the portable R2 evidence without a VM, bucket, DuckDB or credentials."""

import argparse
import json
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import ceil
from pathlib import Path

from metrics import (
    OUT,
    READ_BLOCKS,
    ROOT,
    by_encoding,
    by_read,
    by_window,
    encoding_grid,
    grid,
    read_grid,
    recovered,
    serial_times,
    summarize,
    traffic,
    window_grid,
)

CONTROL = ROOT / "benchmarks/results/remote_stream/measurements.json"
DASHBOARD = ROOT / "benchmarks/results/movielens/status.json"
ENGINE = {"z": "zero", "d": "duckdb"}
IMAGE = {
    "zero": "a260671c6c6cb4f69dd213915b2ad23398bf6d4575cc68a5ca79db02cb1bbff2",
    "duckdb": "d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627",
}
SHAPE = ("inventory", "files", "groups", "data_gets", "data_bytes", "index_gets", "index_bytes", "plan_sha")
MIB = 1 << 20


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    return json.loads(path.read_bytes())


def clean(value):
    # Keep sizes, row counts and hashes. No partial rows, handles or object locators.
    if type(value) is list:
        return [clean(x) for x in value]
    if type(value) is dict:
        return {k: clean(v) for k, v in value.items() if k != "preview"}
    return value


def collect(work, timed, cli):
    def load(folder, pattern):
        return [read(p) for p in sorted(folder.glob(pattern))]

    src = read(work / "samples/many/source.json")
    return clean(
        {
            "profile": "ZDE1",
            "mode": "R2",
            "duckdb": "2.0.1",
            "trials": load(timed, "trial-*.json"),
            "encoding": load(timed, "encoding-*.json"),
            "pages": load(timed, "pages-*.json"),
            "serial": load(work / "serial", "*.json"),
            "many": {k: src[k] for k in ("files", "rows", "groups", "size", "mode")},
            "ref": read(work / "samples/many/reference.json"),
            "race": read(work / "race.json"),
            "recovery": read(work / "recovery-checked.json"),
            "cli": {name: read(cli / (name + ".json")) for name in ("new", "again")},
        }
    )


@lru_cache(maxsize=1)
def unique_answer():
    # The independent DuckDB scan must itself match this constructive answer.
    h = sha256()
    length = 0
    for i in range(-1, 1 << 20):
        b = b"-1,16\n" if i < 0 else f"{i},1\n".encode()
        h.update(b)
        length += len(b)
    return {"sha": h.hexdigest(), "rows": 1048577, "bytes": length}


@lru_cache(maxsize=1)
def references():
    ref = read(CONTROL)
    out = {}
    for scope in ("census", "capacity"):
        c = ref[scope]
        require(c["ref"]["duckdb"] == "2.0.1", "changed oracle")
        for r in c["trials"]:
            key = r["case"], r["tag"]
            if key[0] not in {"rare", "absent", "selective", "near64", "far64"}:
                continue
            a = c["ref"]["cases"][r["case"]]["answer"]
            item = a, tuple(r[name] for name in SHAPE)
            require(out.setdefault(key, item) == item, "unclear reference plan")
    return out


def selection(row, many):
    name, tag = row["case"], row["tag"]
    require(row["engine"] == ENGINE[tag[0]] and row["scan"] is (tag[1] == "s"), "changed engine or scan")
    if name == "distinct":
        expected = unique_answer()
        ni, nb = (3, 2798) if tag[1] == "i" else (2, 2684)
        plan = (16, 16, 16, 16, 5440049, ni, nb, many["plan_sha"])
    else:
        expected, plan = references()[name, tag]
    require(row["answer"] == expected, "wrong complete answer")
    require(tuple(row[k] for k in SHAPE) == plan, "wrong file, mask, range or index count")
    require(row["ns"] > 0 and row["planner"]["rc"] == 0, "planner failed")


def fresh(row, *, read_only=False):
    t, w, b = row["tasks"], row["readers"], row["batch"]
    waves = ceil(t / (2 * w))
    require(b == (4 if row["case"].endswith("64") else 2), "batch size")
    require(
        t == ceil(row["files"] / b) == row["launched"] and row["peak_tasks"] == min(t, 2 * w),
        "task coverage",
    )
    epoch = int(not read_only or row["handoff"] == "disk")
    require(row["retries"] == row["restored"] == 0 and row["epoch"] == epoch, "unexpected resumed run")
    require(row["worker"] == IMAGE[row["engine"]] and row["gather"]["rc"] == 0, "incorrect worker or merge")
    require(len(row["boot_ns"]) == w and min(row["boot_ns"]) > 0, "missing worker boot")
    require(len(row["disk_gib"]) == 2 and min(row["disk_gib"]) >= 28, "missing headroom")
    require(row["stats"]["consumed"] == t, "incomplete gather")
    require(
        row["partial_bytes"] <= min(512, t * 8) * MIB and row["answer"]["bytes"] <= 64 * MIB, "output bound"
    )
    if row["engine"] == "zero" and t:
        require(max(row["stats"]["peak_scratch"], row["worker_scratch"]) <= 48 * MIB, "scratch bound")
        if row["case"] == "distinct":
            require(min(row["worker_runs"], row["stats"]["runs"]) > 0, "missing spill exercise")
    m = row["traffic"]
    expect = {"index": (row["index_gets"], 0)}
    if t:
        expect.update(data=(row["data_gets"], 0))
    if not read_only:
        expect.update(job=(0, 1), head=(0, 2 + 2 * waves))
        if t:
            expect.update(task=(t, t), part=(t, t), page=(0, waves))
    require(set(m) == set(expect), "missing or extra traffic class")
    for k, (gets, puts) in expect.items():
        v = m[k]
        require(all(type(a) is int and a >= 0 for a in v.values()), "negative traffic")
        require(
            (v["get"], v["put"]) == (gets, puts)
            and not any(v[n] for n in ("failed", "retries", "conflicts", "missing")),
            "unexpected requests or retries",
        )
        require(
            (v["rx"] > 0) == bool(gets) and (v["tx"] > 0) == bool(puts) and v["ns"] > 0, "unaudited payload"
        )
    net = traffic(row)
    require(
        row["charged_bytes"] == row["data_bytes"] == net["data"] and row["charged_gets"] == row["data_gets"],
        "data accounting",
    )
    require(net["index"] == row["index_bytes"], "index accounting")
    require(
        net["total"] == sum(v["rx"] + v["tx"] for v in m.values()) <= 6144 * MIB
        and net["gets"] + net["puts"] <= 32768,
        "request cap",
    )
    if read_only:
        require(net["puts"] == 0 and net["total"] == net["data"] + net["index"], "reads wrote remotely")
        only_reads(row)
        pipe = row["pipe_body_bytes"]
        require(37 * t <= pipe <= row["partial_bytes"] + 37 * t, "result transport size")
        if row["codec"] == "raw":
            require(pipe == row["partial_bytes"] + 37 * t, "wrong reply envelope")
        else:
            require(pipe < row["partial_bytes"], "missing compression")
        if row["handoff"] == "direct":
            require(not row["local_io"], "unexpected checkpoint")
        else:
            local = row["local_io"]
            counts = {"job": (0, 1), "head": (1 + 2 * waves, 2 + 2 * waves)}
            if t:
                counts.update(page=(0, waves), part=(t, t))
                require(local["part"]["read"] == local["part"]["write"] == pipe + 32 * t, "local part size")
            require(set(local) == set(counts), "unexpected local file")
            for name, (read_count, writes) in counts.items():
                v = local[name]
                require(
                    (v.get("gets", 0), v["puts"]) == (read_count, writes)
                    and v["write"] > 0
                    and (v.get("read", 0) > 0) == bool(read_count),
                    "local checkpoint accounting",
                )
        require((t > 0) == (row["request_bytes"] > 0), "no assignment")
    elif t:
        require(m["task"]["tx"] == m["task"]["rx"] == row["request_bytes"], "assignment traffic")
        require(37 * t <= net["up"] == net["down"] <= row["partial_bytes"] + 37 * t, "missing partial trip")
        if row.get("codec", "raw") == "raw":
            require(net["up"] == row["partial_bytes"] + 37 * t, "wire envelope size")
    else:
        require(
            net["ratio"] is None and row["request_bytes"] == row["partial_bytes"] == 0, "empty selection"
        )


def schedule(rows, expected, fields):
    got = Counter(tuple(r[k] for k in fields) for r in rows)
    require(got == Counter(expected), "missing, repeated or mislabeled trial")


def studies(x):
    require((x["profile"], x["mode"], x["duckdb"]) == ("ZDE1", "R2", "2.0.1"), "wrong study")
    require(
        x["many"] == {"files": 16, "groups": 16, "size": 5447057, "rows": 1048608, "mode": "R2"},
        "fixture source",
    )
    many = x["ref"]
    require(
        (many["files"], many["rows"], many["duckdb"]) == (16, 1048608, "2.0.1")
        and many["cases"]["distinct"]["answer"] == unique_answer(),
        "wrong independent scan",
    )
    require(
        many["plan_sha"] == "27d93a0ad091f52aa176afd47e0634cbcddb7d6c1744b7d09b2dc33138f4b51e",
        "fixture plan identity",
    )
    key = ("case", "readers", "tag", "rep")
    schedule(x["trials"], (s for block in ("census", "many", "scan", "model") for s in grid(block)), key)
    schedule(
        x["encoding"], (s for block in ("pack", "small") for s in encoding_grid(block)), key + ("codec",)
    )
    schedule(x["serial"], product(("rare", "selective"), ("zi", "di"), range(1, 4)), ("case", "tag", "rep"))
    hashes = {}
    schedule(x["pages"], window_grid(), key + ("index_window",))
    for group in ("trials", "encoding", "pages"):
        for r in x[group]:
            require(("codec" in r) == (group == "encoding"), "mixed campaigns")
            selection(r, many)
            fresh(r)
            if group == "pages":
                require(
                    0 < r["selection_ns"] < r["ns"] and 1 <= r["index_peak"] <= r["index_window"],
                    "page bound",
                )
                if r["case"] == "far64":
                    require(r["index_peak"] == r["index_window"], "window never filled")
                identity = (r["case"], r["tag"], r["rep"], "pages")
                match = (
                    r["partial_sha"],
                    r["partial_bytes"],
                    r["request_bytes"],
                    r["data_bytes"],
                    r["index_bytes"],
                    r["index_gets"],
                )
                require(hashes.setdefault(identity, match) == match, "window changed coverage")
            else:
                require(r.get("index_window", 1) == 1, "mixed page profiles")
            if group == "encoding":
                ident = (r["case"], r["tag"], r["rep"])
                state = (r["partial_sha"], r["partial_bytes"], r["request_bytes"])
                require(
                    len(bytes.fromhex(state[0])) == 32 and hashes.setdefault(ident, state) == state,
                    "decoded partials differ",
                )
    for r in x["serial"]:
        selection(r, many)
        opt = r["options"]
        require(
            r["mode"] == "R2"
            and r["physical"]
            and r["sql"]["rc"] == 0
            and opt["workers"] == opt["index_window"] == 6
            and opt["prefetch_files"]
            and opt["groups"] == 4096
            and not opt["data_cache_mib"],
            "direct reader profile",
        )
        require(
            r["http"]
            == {**{k: r[k] for k in ("data_gets", "data_bytes", "index_gets", "index_bytes")}, "retries": 0},
            "direct baseline traffic",
        )


def single(csv):
    return {"bytes": len(csv), "rows": 1, "sha": sha256(csv).hexdigest()}


def durability(x):
    old, new = single(b"42,48\n"), single(b"11,200\n")
    a, b = x["cli"]["new"], x["cli"]["again"]
    require(a["index_window"] == b["index_window"] == 6, "CLI profile changed")
    for v in (a, b):
        require(
            v["network"] == traffic(v) and v["answer"] == old and v["worker"] == IMAGE["zero"],
            "CLI answer or traffic",
        )
    require(
        a["tasks"] == a["launched"] == b["restored"] == 6 and len(a["boot_ns"]) == 2 and not b["boot_ns"],
        "CLI execution",
    )
    require(
        a["partial_sha"] == b["partial_sha"]
        and b["launched"] == b["network"]["data"] == b["network"]["puts"] == 0
        and b["traffic"]["job"]["get"] == 1,
        "wasteful or changed CLI replay",
    )
    c = x["race"]
    require(
        c["mode"] == "R2"
        and c["contenders"] == 2
        and c["winners"] == 1
        and c["stale_rejected"]
        and c["duplicate_confirmed"]
        and c["traffic"]["head"]["conflicts"] >= 3,
        "head race",
    )
    d = x["recovery"]
    fail, r, p, retry, latest = (d[k] for k in ("crash", "recovered", "replay", "retry", "latest"))
    require(
        d["mode"] == "R2"
        and d["stale_rejected"]
        and d["no_leak"]
        and d["control"]["head"]["conflicts"] >= 1,
        "unguarded restart",
    )
    require(
        fail["epoch"] == 1
        and fail["committed"] == 4
        and fail["active"] == 2
        and fail["traffic"]["part"]["put"] == 6
        and fail["traffic"]["part"]["get"] == 4,
        "incorrect crash boundary",
    )
    require((r["restored"], r["launched"], r["retries"], r["epoch"]) == (4, 2, 2, 2), "lost checkpoint")
    require(
        fail["traffic"]["data"]["rx"] == r["data_bytes"]
        and 0 < r["traffic"]["data"]["rx"] < r["data_bytes"]
        and r["charged_bytes"] == r["data_bytes"] + r["traffic"]["data"]["rx"],
        "wrong reread",
    )
    for v in (r, p, retry):
        require(
            v["answer"] == old
            and v["plan_sha"] == a["plan_sha"]
            and v["tasks"] == v["traffic"]["part"]["get"] == 6,
            "drift after recovery",
        )
    require(
        p["partial_sha"] == r["partial_sha"]
        and p["epoch"] == r["epoch"]
        and p["restored"] == 6
        and p["launched"] == traffic(p)["puts"] == traffic(p)["data"] == 0,
        "sealed replay",
    )
    require(latest["plan_sha"] != r["plan_sha"] and latest["answer"] == new, "wrong new snapshot")
    require(
        retry["launched"] == 9
        and retry["retries"] == 3
        and retry["traffic"]["part"]["put"] == 7
        and retry["traffic"]["data"]["rx"] <= retry["charged_bytes"],
        "missed fault",
    )
    require(
        d["rejected"]["part"]["get"] > 0 and not any(v["put"] for v in d["rejected"].values()),
        "damaged recovery accepted",
    )
    require(
        d["rejected_page"]["page"]["get"] == 1
        and "part" not in d["rejected_page"]
        and not any(v["put"] for v in d["rejected_page"].values()),
        "bad checkpoint replayed",
    )
    late = d["late"]
    last = late["published"]
    require(
        late["stale_output"] == 0
        and late["stale"]["head"]["conflicts"] == 1
        and late["owner"]["head"]["put"] == 1,
        "late owner published",
    )
    require(
        last["answer"] == old
        and last["restored"] == 6
        and last["epoch"] == 3
        and last["launched"] == traffic(last)["data"] == 0
        and last["traffic"]["head"]["put"] == 2,
        "late takeover lost work",
    )


def chart(x):
    trials = x["trials"] + x["encoding"] + x["pages"]
    guests = {tuple(r["boot_ns"]) for r in trials if r["readers"] == 4}
    bytes_total = sum(traffic(r)["total"] for r in trials) + sum(
        r["http"]["data_bytes"] + r["http"]["index_bytes"] for r in x["serial"]
    )
    from statistics import median

    footprint = {
        "bytes": bytes_total,
        "gets": sum(traffic(r)["gets"] for r in trials)
        + sum(r["http"]["data_gets"] + r["http"]["index_gets"] for r in x["serial"]),
        "puts": sum(traffic(r)["puts"] for r in trials),
        "disk": min(min(r["disk_gib"]) for r in trials),
        "starts": len(guests),
        "boot_ms": round(median(max(w) for w in guests) / 1e6, 2),
        "boot_max": round(max(max(w) for w in guests) / 1e6, 2),
        "replay_bytes": x["cli"]["again"]["network"]["total"],
        "recovery_ms": round(x["recovery"]["recovered"]["ns"] / 1e6, 2),
    }
    return {
        "footprint": footprint,
        "trials": summarize(x["trials"]),
        "completed": len(x["trials"]),
        "encoding": by_encoding(x["encoding"]),
        "encoded_trials": len(x["encoding"]),
        "pages": by_window(x["pages"]),
        "page_trials": len(x["pages"]),
        "serial": serial_times(x["serial"]),
        "recovery": recovered(x["recovery"]),
    }


def only_reads(row):
    m = row["traffic"]
    require(
        set(m) <= {"data", "index"}
        and all(v["tx"] == v["put"] == 0 and v["get"] > 0 and v["rx"] > 0 for v in m.values()),
        "unexpected R2 job or write",
    )


def audit_read_rows(rows, archive, *, block=None):
    if block is None:
        # Historical controls belong to the saved evidence only.
        expected = [r for k in ("census", "many", "model") for r in read_grid(k)]
        expected.extend(
            (name, 4, tag, 1, "direct", "raw")
            for name, tag in product(("distinct", "selective"), ("ds", "zs"))
        )
    else:
        expected = list(read_grid(block))
        require(all(not r["scan"] for r in rows), "unexpected full scan")
    schedule(rows, expected, ("case", "readers", "tag", "rep", "handoff", "codec"))
    reference = {}
    sizes = {}
    for r in archive["trials"] + archive["encoding"] + archive["pages"]:
        key = (r["case"], r["tag"], r["readers"])
        sizes[key] = (r["partial_bytes"], r["request_bytes"])
        if "partial_sha" in r:
            reference[key] = (r["partial_sha"], *sizes[key])
    for r in rows:
        selection(r, archive["ref"])
        fresh(r, read_only=True)
        require(
            r["index_window"] == (6 if r["case"].endswith("64") else 1)
            and 1 <= r["index_peak"] <= r["index_window"]
            and 0 < r["selection_ns"] < r["ns"],
            "changed selection profile",
        )
        key = (r["case"], r["tag"], r["readers"])
        # Rare and absent used a single VM in the historical run. The
        # assignment budget may depend on pool width. Compare like for like.
        state = (r["partial_sha"], r["partial_bytes"], r["request_bytes"])
        require(sizes.get(key, state[1:]) == state[1:], "different task or reply size")
        require(
            len(bytes.fromhex(state[0])) == 32 and reference.setdefault(key, state) == state,
            "changed worker output",
        )


def read_chart(x):
    rows = x["trials"]
    indexed = [r for r in rows if not r["scan"]]
    summary = {
        "reads": by_read(rows),
        "read_count": len(rows),
        "indexed": {
            "count": len(indexed),
            "bytes": sum(traffic(r)["total"] for r in indexed),
            "gets": sum(traffic(r)["gets"] for r in indexed),
            "puts": sum(traffic(r)["puts"] for r in indexed),
        },
        "read_footprint": {
            "bytes": sum(traffic(r)["total"] for r in rows),
            "gets": sum(traffic(r)["gets"] for r in rows),
            "puts": sum(traffic(r)["puts"] for r in rows),
            "disk": min(min(r["disk_gib"]) for r in rows),
        },
        "attached": {
            **recovered(x["recovery"]),
            "ms": round(x["recovery"]["recovered"]["ns"] / 1e6, 2),
            "replay_bytes": x["cli"]["again"]["network"]["total"],
        },
    }
    return summary


def read_failures(x):
    d = x["recovery"]
    a, b, c = (x["cli"][k] for k in ("direct", "new", "again"))
    crash, restart, replay, retry = (d[k] for k in ("crash", "recovered", "replay", "retry"))
    require(set(d["damaged"]) == {"page", "part", "head"}, "missing damaged checkpoint")
    for damage in d["damaged"].values():
        only_reads(damage)
        require(damage["rejected"] and damage["csv_bytes"] == 0, "corrupt checkpoint published")
    only_reads(crash)
    require(
        crash["confirmed"] == 4
        and crash["active"] == 2
        and crash["signal"] == 9
        and crash["csv_bytes"] == 0
        and crash["epoch"] == 1
        and crash["lock_contended"]
        and crash["local_io"]["part"]["puts"] == 6,
        "unverified crash or second owner",
    )
    for r in (a, b, c, restart, replay, retry):
        only_reads(r)
        require(
            r["tasks"] == r["stats"]["consumed"] == 6
            and r["files"] == 12
            and r["worker"] == IMAGE["zero"]
            and r["answer"] == single(b"42,48\n")
            and r["partial_sha"] == a["partial_sha"]
            and r["plan_sha"] == a["plan_sha"]
            and r["data_bytes"] == 78818
            and r["index_bytes"] == 9144
            and r["gather"]["rc"] == 0,
            "wrong local replay or answer",
        )
    for r in (a, b, c):
        require(r["network"] == traffic(r) and r["index_window"] == 6, "wrong read CLI")
    require(
        a["handoff"] == retry["handoff"] == "direct"
        and not (a["local_io"] or retry["local_io"])
        and a["epoch"] == retry["epoch"] == 0
        and a["launched"] == b["launched"] == 6
        and len(a["boot_ns"]) == len(b["boot_ns"]) == 2
        and a["pipe_body_bytes"] == b["pipe_body_bytes"] > 0
        and a["network"]["total"] == b["network"]["total"] == 87962,
        "unexpected direct checkpoint",
    )
    require(
        b["handoff"] == c["handoff"] == restart["handoff"] == replay["handoff"] == "disk"
        and b["local_io"]["part"]["puts"] == 6
        and restart["local_io"]["part"]["puts"] == 2,
        "unexpected checkpoint work",
    )
    require(
        restart["epoch"] == 2
        and restart["restored"] == 4
        and restart["launched"] == restart["retries"] == 2
        and restart["traffic"]["data"]["rx"] == 1440
        and restart["traffic"]["index"]["rx"] == 9144
        and crash["traffic"]["data"]["rx"] == 78818,
        "wrong recovery work",
    )
    for r in (c, replay):
        require(
            not r["boot_ns"]
            and r["restored"] == 6
            and r["launched"] == r["pipe_body_bytes"] == 0
            and set(r["traffic"]) == {"index"}
            and traffic(r)["total"] == 9144
            and not any(m.get("puts") for m in r["local_io"].values()),
            "sealed replay did work",
        )
    require(
        retry["retries"] == 3
        and retry["launched"] == 9
        and retry["pipe_body_bytes"] > a["pipe_body_bytes"]
        and retry["traffic"]["data"]["rx"] > 78818,
        "lost worker not retried",
    )


def check_reads(x, archive, dashboard=None):
    require((x["profile"], x["mode"], x["duckdb"]) == ("GET-only", "R2", "2.0.1"), "wrong read campaign")
    audit_read_rows(x["trials"], archive)
    read_failures(x)
    if dashboard is not None:
        for k, v in read_chart(x).items():
            require(dashboard[k] == v, "dashboard drift in " + k)
    print(
        f"{len(x['trials'])} isolated GET-only timings, disk recovery, three retry boundaries and damaged state checked."
    )


def collect_reads(work, cli):
    return clean(
        {
            "profile": "GET-only",
            "mode": "R2",
            "duckdb": "2.0.1",
            "trials": [read(p) for p in sorted(work.glob("read-*.json"))],
            "recovery": read(work / "disk-recovery.json"),
            "cli": {k: read(cli / (k + ".json")) for k in ("direct", "new", "again")},
        }
    )


def check(x, dashboard=None):
    studies(x)
    durability(x)
    if dashboard is not None:
        require(dashboard["step"] == 5, "unfinished dashboard")
        for k, v in chart(x).items():
            require(dashboard[k] == v, "dashboard drift in " + k)
    n = sum(len(x[k]) for k in ("trials", "encoding", "serial", "pages"))
    print(
        f"{n} R2 timings and their plans, request counts, result hashes, recovery, replay, CLI and write race checked."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collect", type=Path, metavar="WORK")
    p.add_argument("--collect-reads", type=Path, metavar="GET_ONLY_WORK")
    p.add_argument("--check-indexed", type=Path, metavar="TRIAL_DIR")
    p.add_argument("--block", default="quick", choices=READ_BLOCKS)
    p.add_argument("--timed", default="timed1")
    p.add_argument("--cli", type=Path)
    p.add_argument("--check-dashboard", action="store_true")
    p.add_argument("--out", type=Path, default=OUT / "measurements.json")
    p.add_argument("--read-out", type=Path, default=OUT / "reads.json")
    args = p.parse_args()
    require(
        sum(bool(a) for a in (args.collect, args.collect_reads, args.check_indexed)) <= 1, "select one study"
    )
    if args.check_indexed:
        rows = clean([read(p) for p in sorted(args.check_indexed.glob("read-*.json"))])
        audit_read_rows(rows, read(args.out), block=args.block)
        print(
            f"{len(rows)} indexed answers checked, {sum(traffic(r)['total'] for r in rows):,} R2 bytes and zero remote writes."
        )
        raise SystemExit(0)
    if args.collect:
        require(args.cli and not args.out.exists(), "select a CLI study and fresh report path")
        data = collect(args.collect, args.collect / args.timed, args.cli)
    else:
        data = read(args.out)
    report = read(DASHBOARD)["exchange"] if args.check_dashboard else None
    check(data, report)
    target = args.read_out
    if args.collect_reads:
        require(args.cli and not target.exists(), "select a fresh CLI run and archive")
        observed = collect_reads(args.collect_reads, args.cli)
        check_reads(observed, data, report)
        with target.open("x") as f:
            json.dump(observed, f, sort_keys=True, separators=(",", ":"), allow_nan=False)
            f.write("\n")
    elif not args.collect:
        check_reads(read(target), data, report)
    if args.collect:
        args.out.parent.mkdir(exist_ok=True, parents=True)
        with args.out.open("x") as f:
            json.dump(data, f, sort_keys=True, separators=(",", ":"), allow_nan=False)
            f.write("\n")
