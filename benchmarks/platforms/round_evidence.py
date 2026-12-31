"""Replay the S18 staged read audit offline, including budgets and saved answers.

Only public digests and counters are retained. 'observed' is payload from
the driver and acknowledged workers. A lost session also carries a separately
checked reservation for transfers whose completion cannot be observed.
"""

import gzip
import json
from dataclasses import asdict
from statistics import median

from direct_evidence import host_range, inspect_nodes
from evidence import (
    HERE,
    DASHBOARD,
    FINGERPRINTS,
    MIB,
    RESULT,
    check,
    digest,
    encode,
    hexword,
    integer,
)
from relation_evidence import FIRST_KERNEL
from relation_ops import Kernel, ORDERED_SHA, Shape
from round_matrix import ENGINES, METERED, OPTIONS, SUITES, TIMEOUT
from route_wire import MAX_HELD, MAX_OWNER, MAX_RANK, MAX_TX, MAX_WINDOW

KEYS_KERNEL = "dbc85d931114c0441cbb5ed73d515ffc22a95ace3e6801dcc76e73b512236f13"  # first key projections, before alternate columns
ORACLES = {
    "matched": "3e324515c75eb6fe04cf04f865b852152267df1e4f59c4a11d870271720a8717",
    "interfaces": "7b5e5a301ec572764e6df77db7d83f424bff1837a8efe675356d61f0060292b4",
    "real": "a4b5d9c1ba56e13622677f5b1ab8376c90f978aa17ae5c8f99e00be11e804397",
    "skew": "cbc1b4dea248270c156f48287733e380d4e8001304391aebdca6e212db2faea2",
    "emulator-merge": "8ae9190c983f48cdb61050ecfd7660a47179856326c1f08c312823d310b2af3b",
    "emulator-columns": "297084eb4512d14c030fc5f90c8608d16253159fc247e4f3d40780f97402e3e4",
    "emulator-rank": "122691ee04fb98b4cb8fcb84f42487106273ebc4b4b507b67908cad0ef328dae",
    "emulator-joins": "2ca16b7ff1298fa03599ef7f0ac29666d8c8a88f26607ad8155eacf7c965016b",
    "tree": "058ea2705df256dc03ea832cf8862f34eb7e734220c30b1318b3465a6284f38d",
    "large": "f99ffae2d51d9b8ef10455e928d5542e6099bf4ec656c51d6b981de0de6c654f",
    "edge": "c54082d702f12e7c9cad2ab881597764e0772e39b03fa77fa858b16e6c1c66ae",
    "soak": "13bae51f05ce56d330f263d0599bd6c6806b850a0f322c609fb200ff29ecd701",
}
COUNTERS = (
    "index_gets",
    "index_bytes",
    "data_gets",
    "data_bytes",
    "charged_gets",
    "charged_bytes",
    "retries",
    "tasks",
    "groups",
    "files",
    "partial_bytes",
    "worker_cpu_us",
    "selection_ns",
    "launched",
    "waves_ns",
)
ROUTES = ("map", "fold", "advance", "reduce", "release")
LOSSES = ("forget-prefix", "forget-map")


def bounds(suite, c, r, pins, *, result_mib=64):
    common = r["settings"]
    engine = r["engine"]
    check(
        common["pool"]
        == dict(
            readers=4, attempts=3, batch_files=c.batch, partial_mib=8, exchange_mib=512
        ),
        "changed pool",
    )
    check(
        common["options"]
        == dict(
            **OPTIONS,
            cache_pages=8,
            data_cache_mib=0,
            frame=8,
            index_window=4,
            groups=c.groups,
            prefetch_files=False,
            result_mib=result_mib,
            stage_mib=4096,
            scratch_mib=48,
            scan=False,
            workers=6,
            engine="zero" if c.op else engine,
        ),
        "different worker limits",
    )
    check(
        common["codec"] == "zlib1"
        and common["timeout"] == TIMEOUT
        and common["window"] == c.window
        and common["replay"] == (c.fault in LOSSES)
        and common["query"] == digest(c.query.sql.encode()),
        "query, timeout or replay changed",
    )
    if suite not in ("large", "edge", "soak"):
        check(common["merge_all"] == c.merge_all, "wrong combine policy")
        check(common["reuse"] is c.reuse, "range link policy")
    if suite == "large":
        check(
            "compact" not in common and "control_saved" not in r["exchange"],
            "earlier wire",
        )
    else:
        check(common["compact"] is c.compact, "wire setting")
    check(len(common["pins"]) == len(c.sources), "pin count")
    for src, pin in zip(c.sources, common["pins"], strict=True):
        check(pins.setdefault(src, hexword(pin)) == pin, "snapshot changed")


def coverage(c, r, *, prefix_limit=MAX_OWNER + 131072):
    # Replay the same map waves, including a partial wave between two inputs.
    # These selected cases never reach the separate per-slot byte barrier.
    peak = live = done = folds = 0
    for side in r.get("inputs", [r]):
        total = integer(side["tasks"], 0, OPTIONS["reads"])
        width = min(c.window, 4)
        while total:
            n = min(total, width)
            if live + n > c.window:
                done += live
                live = 0
                folds += 1
            live += n
            peak = max(peak, live)
            total -= n
    x = r["exchange"]
    check(
        x.get("folds", 0) == folds
        and x.get("folded_tasks", 0) == done
        and x.get("peak_window", 0) == peak <= c.window <= MAX_WINDOW
        and x["final_window"] == live
        and done + live == r["tasks"] == r["stats"]["consumed"],
        "staged coverage",
    )
    check(
        integer(x.get("peak_map_wire", 0)) <= MAX_HELD
        and integer(x.get("peak_prefix_wire", 0)) <= c.fan * prefix_limit,
        "prefix or map budget",
    )
    check(("prefix_root" in x) == bool(folds), "prefix chain")
    if folds:
        hexword(x["prefix_root"])
        check(
            x["fold_ns"] > 0 and x["fold_requests"] > 0 and x["advance_responses"] > 0,
            "missing fold or advance",
        )
    if c.src.isdecimal():
        selected = sum(int(src) for src in c.sources)
        tasks = sum((int(src) + c.batch - 1) // c.batch for src in c.sources)
        check(
            selected == r["files"] == r["data_gets"] and tasks == r["tasks"],
            "physical file and task total",
        )


def equal_batches(c, r):
    """Independent byte accounting for the ordered unique-key file stressor.

    Every early batch is full, and every file contributes exactly one
    distinct non-NULL key. An owner receives a header even for an empty
    partition. In batch j the number of old runs pulled into the merge
    equals the number of trailing one bits of j-1. Earlier counts must
    be present exactly when their level carries.
    """
    x = r["exchange"]
    batches, tail = divmod(int(c.src) - 1, c.batch * c.window)
    check(
        batches == x.get("folds", 0) and tail // c.batch + 1 == x["final_window"],
        "incomplete equal batches",
    )
    headers = c.fan * 48
    rewritten = carried = most = 0
    for n in range(1, batches + 1):
        width = n & -n
        extra = width.bit_length() - 1
        rewritten += (c.window + extra) * headers + 16 * c.batch * c.window * width
        carried += ((n - 1).bit_count() - extra) * c.fan
        most = max(most, n.bit_count())
    check(
        x.get("peak_runs", 0) == most and x.get("fold_carried", 0) == carried,
        "wrong number of merged or retained runs",
    )
    if r["engine"] == "zero":
        check(x.get("fold_combined", 0) == rewritten, "unexpected repeated key bytes")


def selected(suite, c, r, sources, plans, *, disk_cap=None, scratch_mib=48):
    sides = r.get("inputs", [r])
    if c.op:
        q = c.query
        shape = Shape(**q.binding)
        check(
            r["binding"] == q.binding
            and r["shared_input"] is shape.shared
            and len(sides) == len(shape.sources)
            and r["ordered"] == ORDERED_SHA
            and r["kernel"]
            == (
                FIRST_KERNEL
                if suite in ("large", "edge")
                else KEYS_KERNEL
                if suite == "soak"
                else Kernel.sha
            ),
            "binding, image or physical inputs changed",
        )
        check(
            r["input_pins"]
            == [r["settings"]["pins"][i if c.other else 0] for i in range(len(sides))],
            "misbound side",
        )
        check(
            r["plan_sha"] == digest(encode([hexword(s["plan_sha"]) for s in sides])),
            "plan identity",
        )
        for k in COUNTERS:
            check(r[k] == sum(integer(s[k]) for s in sides), "combined " + k)
    else:
        check("inputs" not in r and "kernel" not in r, "expected grouped query")
    check(
        r["readers"] == 4
        and r["batch"] == c.batch
        and r["handoff"] == "direct"
        and not r["scan"]
        and r["inventory"] == sources[c.src]["files"],
        "pool or index changed",
    )
    for i, side in enumerate(sides):
        src = c.other if i and c.other else c.src
        check(
            side["inventory"] == sources[src]["files"]
            and side["restored"] == 0
            and side["peak_tasks"] <= min(4, c.window)
            and side["planner"]["rc"] == 0
            and side["retries"] == int(c.fault == ("right-map" if i else "map"))
            and side["launched"] == side["tasks"] + side["retries"],
            "wrong side or attempt",
        )
        check(
            side["data_bytes"]
            <= side["charged_bytes"]
            <= OPTIONS["data_mib"] * MIB // len(sides)
            and side["data_gets"]
            <= side["charged_gets"]
            <= OPTIONS["reads"] // len(sides)
            and side["index_gets"] <= OPTIONS["index_gets"] // len(sides)
            and side["index_bytes"] <= OPTIONS["index_mib"] * MIB // len(sides)
            and side["partial_bytes"] <= MAX_TX // len(sides),
            "side budgets",
        )
        if r["engine"] == "zero" and side["tasks"]:
            integer(side["worker_scratch"], 0, 48 * MIB)
    projection = [
        r[k]
        for k in (
            "plan_sha",
            "tasks",
            "groups",
            "files",
            "data_gets",
            "data_bytes",
            "index_bytes",
            "index_gets",
        )
    ]
    check(
        projection == plans.setdefault(r["name"], projection),
        "different indexed read plans",
    )
    if r["engine"] == "zero":
        x = r["exchange"]
        check(
            max(r["stats"]["peak_scratch"], x.get("fold_peak_scratch", 0)) <= scratch_mib * MIB
            and max(r["stats"]["peak_keys"], x.get("fold_peak_keys", 0)) <= c.groups,
            "spill budget",
        )
        if c.groups == 8 or c.src in ("40970", "409700", "million"):
            check(
                r["stats"]["runs"]
                + x.get("fold_runs", 0)
                + sum(s.get("worker_runs", 0) or 0 for s in sides)
                > 0,
                "missing spill",
            )
    coverage(c, r, prefix_limit=disk_cap or MAX_OWNER+131072)
    if suite in ("tree", "interfaces") and c.src.isdecimal() and not c.other:
        equal_batches(c, r)


def owners(c, r, seen, *, disk_cap=None):
    x = r["exchange"]
    extra = int(c.fault == "owner")
    group = x["owners"]
    check(
        x["fan"] == c.fan == len(group)
        and x["owner_rounds"] == 1 + extra
        and x["owner_attempts"] == c.fan + extra,
        "owner count",
    )
    scope = hexword(group[0]["scope"])
    check(
        scope not in seen and len({hexword(o["request"]) for o in group}) == c.fan,
        "reused session or request",
    )
    seen.add(scope)
    for i, o in enumerate(group):
        moved = int(i == 0) * extra
        check(
            o["owner"] == i
            and o["scope"] == scope
            and o["slot"] == i + (0 if disk_cap else moved)
            and o["attempt"] == 1 + moved
            and o["tasks"] == o["stats"]["consumed"] == r["tasks"]
            and o["usage"]["rc"] == 0
            and o["stats"].get("spool", 0) <= (disk_cap or MAX_OWNER),
            "owner receipt",
        )
        hexword(o["part"]["hash"])
        hexword(o["part"]["sha"])
    check(
        x["rank_bytes"] == sum(o["part"]["size"] for o in group) <= (disk_cap or MAX_RANK)
        and x["candidates"] == sum(o["rows"] for o in group),
        "owner output",
    )
    if not extra:
        check(x["owner_wire"] == sum(o["part"]["wire"] for o in group), "owner wire")
    if c.op and Shape(**c.query.binding).scalar:
        check(x["candidates"] == c.fan and r["answer"]["rows"] == 1, "scalar coverage")
    return scope


def network(c, r, scope):
    rpc, x, traffic = r["rpc"], r["exchange"], r["traffic"]
    replay = c.fault in LOSSES
    folds = x.get("folds", 0)
    retry = int(c.fault in ("advance", "fold"))
    calls = r["launched"] + x["owner_attempts"] + 4 + (4 + c.fan) * folds + retry
    check(
        rpc["peak_calls"] <= 4
        and rpc["instances"] <= 4
        and x.get("barrier_retries", 0) == retry
        and not x.get("uncertain_calls"),
        "call accounting",
    )
    check(rpc["calls"] > calls if replay else rpc["calls"] == calls, "worker calls")
    for way in ("request", "response"):
        n = sum(integer(x.get(k + "_" + way + "s", 0)) for k in ROUTES)
        actual = integer(rpc[way + "_bytes"], 1)
        check(actual > n if replay else actual == n, "missing RPC payload")
    check(
        set(traffic) <= {"index", "data"}
        and all(
            v["tx"]
            == v["put"]
            == v["failed"]
            == v["missing"]
            == v["retries"]
            == v["conflicts"]
            == 0
            for v in traffic.values()
        ),
        "unexpected storage operation",
    )
    received = sum(v["rx"] for v in traffic.values())
    gets = sum(v["get"] for v in traffic.values())
    reserved = 0
    request_cap = 0
    peer = x.get("peer_bytes", 0) + x.get("peer_requests", 0)
    peer_high = x.get("peer_reserved", 0)
    check(
        peer <= peer_high
        and peer_high + x["owner_wire"] <= x["charged"] <= MAX_TX
        and x["owner_wire"] <= x["owner_reply_bytes"] <= rpc["response_bytes"],
        "traffic budget",
    )
    check(
        peer < peer_high if c.fault == "fold" else peer == peer_high,
        "peer retry accounting",
    )
    check(("replay" in r) == replay, "unexpected replay")
    if replay:
        ledger = r["replay"]
        check(
            ledger["scope"] == scope and len(ledger["previous"]) == 1,
            "missing retry history",
        )
        old = ledger["previous"][0]
        check(
            hexword(old["scope"]) != scope and old["accepted"] > 0 and old["folds"] > 0,
            "replay must use a new session",
        )
        if c.fault == "forget-map":
            check(old["accepted"] == r["tasks"], "tail loss")
        else:
            check(old["folds"] == 1 and old["accepted"] == c.window, "prefix loss")
        check(
            ledger["peer_seen"] == old["peer_seen"] + peer
            and ledger["peer_high"] == old["peer_high"] + peer_high
            and 0 <= old["peer_seen"] <= old["peer_high"],
            "prior peer traffic",
        )
        peer, peer_high = ledger["peer_seen"], ledger["peer_high"]
        spent = ledger["used"]
        check(
            spent["partial"]
            == old["reserved"]["partial"] + r["partial_bytes"]
            <= MAX_TX
            and spent["exchange"]
            == old["reserved"]["exchange"] + x["charged"]
            <= MAX_TX,
            "replay exchange budget",
        )
    for kind, label in (("data", "charged"), ("index", "index")):
        for met, stat in (("get", "gets"), ("rx", "bytes")):
            v = traffic.get(kind, {}).get(met, 0)
            key = kind + "_" + stat
            total = r[label + "_" + stat]
            ceiling = (
                OPTIONS[kind + "_mib"] * MIB
                if met == "rx"
                else OPTIONS["reads" if kind == "data" else "index_gets"]
            )
            if replay:
                check(
                    v >= total and spent[key] == old["reserved"][key] + total,
                    "cumulative charge",
                )
                total = spent[key]
            check(
                v <= total <= ceiling and (v == total or replay and kind == "data"),
                "storage accounting",
            )
            if met == "rx":
                reserved += total
            else:
                request_cap += total
    check(
        rpc.get("accepted_reads", 0) == traffic.get("data", {}).get("get", 0),
        "missing data reads",
    )
    control = rpc["request_bytes"] + rpc["response_bytes"]
    saved = integer(x.get("control_saved", 0))
    if "compact" in r["settings"] and r["tasks"]:
        check((saved > 0) == c.compact, "missing or unexpected compression")
    return dict(
        storage=received,
        gets=gets,
        dataGets=traffic.get("data", {}).get("get", 0),
        indexGets=traffic.get("index", {}).get("get", 0),
        dataReceived=traffic.get("data", {}).get("rx", 0),
        indexReceived=traffic.get("index", {}).get("rx", 0),
        reserved=reserved,
        reservedGets=request_cap,
        rpc=control,
        peer=peer,
        peerReserved=peer_high,
        total=received + control + peer,
        upper=reserved + control + peer_high,
        saved=saved,
    )


def interfaces(nodes, received):
    check(type(nodes) is list and len(nodes) == 6, "missing network sample")
    for node in nodes:
        check(set(node) == {"rx", "tx"}, "malformed network sample")
        integer(node["rx"])
        integer(node["tx"])
    tx = sum(n["tx"] for n in nodes)
    rx = sum(n["rx"] for n in nodes)
    service = nodes[-1]
    storage = service["rx"] + service["tx"]
    # The private bridge may include link-layer housekeeping, TCP
    # offload and a few late ACKs. Do not claim exact physical bytes.
    check(abs(tx - rx) <= max(32768, tx // 20), "inconsistent bridge counters")
    check(
        service["tx"] >= received["storage"]
        and tx >= received["total"]
        and tx >= storage,
        "traffic smaller than the measured payload",
    )
    return dict(interfaceTx=tx, interfaceRx=rx, storageLink=storage)


def audit(suite, a):
    cases = SUITES[suite]
    check(a["suite"] == suite, "wrong archive")
    target = "emulator" if suite.startswith("emulator") else "mirror"
    inspect_nodes(a["nodes"], target)
    if suite not in ("large", "edge", "soak"):
        check(
            a["nodes"]["peer_control"]
            == digest((HERE / "peer_control.py").read_bytes()),
            "different column control",
        )
    obs = host_range(a["rows"])
    ref = a["oracle"]
    check(
        ref["version"] == "2.0.1"
        and digest(encode(ref)) == ORACLES[suite]
        and set(cases) == set(ref["answers"]),
        "wrong oracle or physical sources",
    )
    declared = {name: asdict(c) for name, c in cases.items()}
    if suite in ("large", "edge", "soak"):
        for d in declared.values():
            del d["merge_all"]
            del d["reuse"]
    if suite == "large":
        for d in declared.values():
            del d["compact"]
    check(a["cases"] == declared, "changed matrix")
    expected = [
        (n, rep, e)
        for j, (n, c) in enumerate(cases.items())
        for rep in range(c.repeats)
        for e in ENGINES[:: 1 if (j + rep) % 2 == 0 else -1]
    ]
    check(
        [(r["name"], r["rep"], r["engine"]) for r in a["rows"]] == expected,
        "missing or reordered execution",
    )
    pins, plans, seen = {}, {}, set()
    trials = {n: {e: [] for e in ENGINES} for n in cases}
    for r in a["rows"]:
        n, e = r["name"], r["engine"]
        c = cases[n]
        check(
            r["worker"] == FINGERPRINTS[e]
            and r["answer"] == ref["answers"][n]
            and r["gather"]["rc"] == 0
            and 0 < r["ns"] < TIMEOUT * 10**9
            and 0 < r["driver_kib"] <= 256 * 1024,
            "image, result or resource mismatch",
        )
        bounds(suite, c, r, pins)
        selected(suite, c, r, ref["sources"], plans)
        scope = owners(c, r, seen)
        cost = network(c, r, scope)
        if suite not in ("edge", "large", "soak"):
            # For a replay the original lost generation has a separate
            # allowance. Here we can verify opens on the completed session.
            total_gets = r["charged_gets"]
            opens = integer(r["exchange"].get("range_opens", 0), 0, total_gets)
            check(r["launched"] <= opens, "fewer links than map attempts")
            if not c.reuse or target == "mirror":
                check(
                    opens == (r["launched"] if c.reuse else total_gets),
                    "wrong range reuse",
                )
            cost.update(opens=opens)
        check(
            ("interfaces" in r) == (suite in METERED), "missing Linux network counters"
        )
        if "interfaces" in r:
            cost.update(interfaces(r["interfaces"], cost))
        x = r["exchange"]
        trials[n][e].append(
            dict(
                ms=r["ns"] / 1e6,
                foldMs=x.get("fold_ns", 0) / 1e6,
                tasks=r["tasks"],
                folds=x.get("folds", 0),
                peak=x.get("peak_window", 0),
                data=r["data_bytes"],
                index=r["index_bytes"],
                rows=r["answer"]["rows"],
                prefix=x.get("peak_prefix_wire", 0),
                driverKiB=r["driver_kib"],
                runs=x.get("peak_runs", 0),
                spillRuns=x.get("fold_runs", 0),
                finalScratch=r["stats"].get("peak_scratch", 0),
                rewritten=x.get("fold_combined", 0),
                scratchWrite=x.get("fold_written", 0),
                scratchRead=x.get("fold_read", 0),
                scratchPeak=x.get("fold_peak_scratch", 0),
                **cost,
            )
        )
    # Condition pairs compare the same rows with one execution option changed.
    for group in [
        ("past-limit", "original-wire"),
        ("fast", "checkpoint"),
        ("linear-merge", "balanced-merge"),
        ("network-packed", "network-fresh", "network-plain"),
        ("network-selective", "network-selective-fresh"),
        ("network-grouped", "network-resume"),
        ("skew-top", "staged-top"),
        ("real-joined", "real-staged"),
    ]:
        if group[0] in cases:
            for other in group[1:]:
                check(
                    plans[other] == plans[group[0]]
                    and ref["answers"][other] == ref["answers"][group[0]],
                    "different inputs or answers in paired experiment",
                )
    if suite == "interfaces":
        for old, new in (
            ("network-packed", "network-eight"),
            ("network-selective", "network-selective-eight"),
        ):
            before, after = plans[old], plans[new]
            # A different batch size changes only the number of tasks in this vector.
            check(
                before[:1] + before[2:] == after[:1] + after[2:]
                and after[1] < before[1]
                and ref["answers"][old] == ref["answers"][new],
                "changing files per task altered selected ranges",
            )
    report = {}
    for n, engines in trials.items():
        c = cases[n]
        report[n] = dict(
            trials=c.repeats,
            suite=suite,
            window=c.window,
            batch=c.batch,
            fan=c.fan,
            sql=c.query.sql,
            fault=c.fault,
            compact=suite != "large" and c.compact,
            reuse=suite not in ("edge", "large", "soak") and c.reuse,
            mergeAll=suite in ("edge", "large", "soak") or c.merge_all,
            files=[ref["sources"][s]["files"] for s in c.sources],
            sizes=[ref["sources"][s]["size"] for s in c.sources],
            physical=all(ref["sources"][src]["source"] == "files" for src in c.sources),
        )
        answer = ref["answers"][n]
        report[n]["resultBytes"] = integer(answer["bytes"])
        if c.op and Shape(**c.query.binding).scalar:
            # Keep exact decimal text for counts larger than JavaScript's integers.
            value = answer["preview"].removesuffix("\n")
            check(
                value.isdecimal()
                and answer["preview"] == value + "\n"
                and len(answer["preview"]) == answer["bytes"],
                "scalar answer missing",
            )
            report[n]["count"] = value
        for e, records in engines.items():
            report[n][e] = {
                k: round(median(t[k] for t in records), 3) for k in records[0]
            }
    return dict(
        n=len(expected), cases=report, peaks=a["nodes"]["peak_kib"], host=obs, pins=pins
    )


def read(suite):
    with gzip.open(RESULT / ("rounds-" + suite + ".json.gz")) as f:
        return json.load(f)


def physical(receipt):
    # This adds a second SQL result on every original file to the
    # reference derived from the source generator. Use the same ordered
    # manifest and the same exact SQL. Neither check reads the index.
    expected = {}
    for suite, name in (
        ("edge", "past-limit"),
        ("large", "ten-thousand"),
        ("soak", "hundred-thousand"),
    ):
        row = read(suite)["oracle"]
        check(digest(encode(row)) == ORACLES[suite], "unverified reference")
        c = SUITES[suite][name]
        check(
            c.query.sql == receipt["sql"] and row["version"] == receipt["version"],
            "wrong SQL or version",
        )
        entry = dict(row["sources"][c.src])
        entry.pop("source")
        entry["answer"] = row["answers"][name]
        expected[c.src] = entry
    check(
        expected == receipt["results"],
        "original files disagree with the synthetic reference",
    )
    return max(v["files"] for v in expected.values())


def report_for(suites):
    results = {n: audit(n, read(n)) for n in suites}
    cases = {n: c for report in results.values() for n, c in report["cases"].items()}
    pins = {}
    for report in results.values():
        for src, pin in report["pins"].items():
            check(pins.setdefault(src, pin) == pin, "cross-suite pin drift")
    if "tree" in results and "soak" in results:
        previous = read("soak")["oracle"]
        previous["answers"]["large-runs"] = previous["answers"].pop("hundred-thousand")
        check(read("tree")["oracle"] == previous, "different large reference")
        for engine in ENGINES:
            for item in ("data", "index", "gets", "rows", "tasks", "folds"):
                check(
                    cases["large-runs"][engine][item]
                    == cases["hundred-thousand"][engine][item],
                    "changed scale test " + item,
                )
    check(len(cases) == sum(len(SUITES[n]) for n in suites), "duplicate case")
    files = RESULT / "rounds-files.json"
    return dict(
        independentlyRead=physical(json.loads(files.read_bytes()))
        if files.is_file()
        else 0,
        total=sum(report["n"] for report in results.values()),
        cases=cases,
        peaks={k: r["peaks"] for k, r in results.items()},
    )


def summary():
    check(set(ORACLES) == set(SUITES), "incomplete experiment matrix")
    report = report_for(SUITES)
    check(report["total"] == 344 and len(report["cases"]) == 92, "trial coverage")
    check(report["independentlyRead"] == 409700, "missing independent physical check")
    return report


if __name__ == "__main__":
    s = summary()
    check(
        json.loads(DASHBOARD.read_bytes())["rounds"] == s,
        "staged results do not match dashboard",
    )
    print(
        s["total"],
        "indexed answers matched across",
        len(s["cases"]),
        "cases, all within the shared limits",
    )
