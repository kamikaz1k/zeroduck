"""Cross-check the working tree, saved claims and (optionally) rebuilt readers."""

import argparse
import json
import re
import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

if __package__:
    from .suites import CHANNEL_TESTS, CHECKS, PROOFS
else:
    from suites import CHANNEL_TESTS, CHECKS, PROOFS

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "benchmarks/results"
PILOT = ROOT / "verification/retirement"
BUILD_IMAGES = {
    "frontend": "zeroduck-sql",
    "shared": "zeroduck-shared",
    "text": "zeroduck-text",
    "sparse": "zeroduck-sparse",
    "adaptive": "zeroduck-adaptive",
    "external-sql": "zeroduck-external",
    "stream": "zeroduck-stream",
    "stream-wide": "zeroduck-stream-wide",
    "remote": "vm-input/remote/reader",
    "planner": "vm-input/remote/plan",
    "partial": "vm-input/remote/partial",
    "gather": "vm-input/remote/gather",
    "route": "vm-input/remote/route",
    "ordered": "vm-input/remote/ordered",
    "relations": "vm-input/remote/relations",
    "external": "vm-input/remote/external",
    "qa-bind": "vm-input/analytics/qa-bind",
    "qa-route": "vm-input/analytics/qa-route",
    "qa-exec": "vm-input/analytics/qa-exec",
}
IMAGES = {"native-cli": "bin/zeroduck", **{k: ".build/" + v for k, v in BUILD_IMAGES.items()}}
# A digest of selected inputs, not a claim that HEAD includes local changes.
INPUTS = {
    "readers": ("zeroduck", "table", "join", "query", "engine", "kernels", "examples"),
    "harness": (
        "workspace/*.py",
        "tests",
        "verification",
        "benchmarks/*.hex",
        "benchmarks/*.py",
        "experiments/*.hex",
    ),
    "transport": (
        "benchmarks/single_node",
        "benchmarks/hosted",
        ".github/workflows/benchmarks.yml",
        ".github/workflows/controls.yml",
        "benchmarks/analytics",
        "benchmarks/census",
        "benchmarks/remote_stream",
        "benchmarks/scatter",
        "benchmarks/elastic",
        "benchmarks/platforms",
        "benchmarks/movielens",
        "benchmarks/tpch",
        "benchmarks/stream",
        "benchmarks/sql",
    ),
    "references": tuple(
        "benchmarks/results/" + name
        for name in (
            "single_node",
            "sparse",
            "adaptive",
            "external",
            "holdout",
            "hosted",
            "analytics",
            "census",
            "remote_stream",
            "scatter",
            "elastic",
            "platforms",
            "stream",
            "sql",
            "sql-*",
            "tpch",
            "verification",
            "movielens/status.json",
        )
    ),
    "plan": (
        "ROADMAP.json",
        "TPCH-PB-PLAN.md",
        "INDEX-*.md",
        "PLAN.md",
        "README.md",
        "workspace/README.md",
        "AGENTS.md",
    ),
}


def require(ok, what):
    if not ok:
        raise ValueError(what)


def read(path):
    return json.loads(path.read_text())


def fingerprints():
    result = {}
    for name, patterns in INPUTS.items():
        paths = set()
        for pattern in patterns:
            for p in ROOT.glob(pattern):
                paths.update(p.rglob("*") if p.is_dir() else (p,))
        digest = sha256()
        count = 0
        for p in sorted(paths):
            if (
                p.is_symlink()
                or not p.is_file()
                or "__pycache__" in p.parts
                or p.name.startswith(".")
                or p.suffix == ".pyc"
            ):
                continue
            digest.update(p.relative_to(ROOT).as_posix().encode() + b"\0" + sha256(p.read_bytes()).digest())
            count += 1
        require(count, "missing inputs for " + name)
        result[name] = {"files": count, "sha256": digest.hexdigest()}
    return result


def configuration():
    # Import just the local dataclasses, without opening a VM or storage.
    sys.path[:0] = [str(ROOT / "benchmarks" / s) for s in ("platforms", "elastic", "scatter", "remote_stream", "movielens", "census")]
    import r2_pages as pages
    import route_wire as peers
    import peer_spill as spill
    import writer_limits as writer
    from attached import MAX_BYTES, RESERVE
    from pool_budget import DISK_LIMIT
    from command import DEFAULTS as isolated, WORKERS as guests
    from journal import LOG_LIMIT
    from ice_limits import DEFAULT
    from query import Options
    from runtime import MAX_FILES
    from remote_worker import MAX_REQUEST, MAX_RESPONSE, SCRATCH
    from scatter_limits import MAX_BODY, MAX_FILES as MAX_TASK_FILES, Pool

    opts = Options()
    pool = Pool()
    cli = (ROOT / "zeroduck").read_text()
    table = (ROOT / "table").read_text()
    require('default) bin="$root/bin/zeroduck"' in table, "SQL default changed")
    require('external) bin="$root/.build/zeroduck-external"' in table, "missing raw SQL control")
    require('adaptive) bin="$root/.build/zeroduck-adaptive"' in table, "missing adaptive reference")
    require('--spill-rows' in cli and 'spill_rows' in cli, "missing direct run-size control")
    require('sparse) bin="$root/.build/zeroduck-sparse"' in table, "missing sparse reference")
    require("--max-replays" in cli and "--direct-limits" in table, "missing budget transport")
    require('text) bin="$root/.build/zeroduck-text"' in table, "missing pre-sparse reference")
    require(f'"${{groups:-{opts.groups}}}"' in cli and '"${groups:-131072}"' in cli, "key limits changed")
    require(f"\nscratch_mib={opts.scratch_mib}\n" in cli, "scratch default changed")
    require(
        f"{opts.reads} data ranges or {opts.data_mib} MiB, {opts.index_gets} pages or {opts.index_mib} MiB, and {opts.result_mib} MiB"
        in cli,
        "stale CLI limits",
    )
    require(
        (pages.RAW, pages.FAN, pages.DEPTH, MAX_FILES) == (262144, 128, 10, 64), "review remote format limits"
    )
    require((DEFAULT.files, DEFAULT.fetch_files) == (65536, 4096), "review inventory admission limits")
    require(
        (writer.MAX_PARENTS, writer.HEADER, writer.AVRO_BLOCK, writer.MAX_RECORDS,
         writer.DEFAULT_DISK, writer.DEFAULT_RESERVE) == (4096, 1 << 20, 16 << 20, 65536, 8192, 28 << 10),
        "review streaming writer limits",
    )
    require(
        (peers.DEFAULT_WINDOW, peers.MAX_WINDOW, peers.MAX_MAP, peers.MAX_HELD, peers.MAX_OWNER, peers.MAX_RANK + 64, peers.MAX_TX)
        == (256, 1024, 8 << 20, 32 << 20, 24 << 20, 64 << 20, 512 << 20),
        "review distributed reducer limits",
    )
    require((peers.MAX_RUNS, peers.MAX_PIECES, peers.MAX_MESSAGE, peers.MAX_META)
            == (128, 1152, 3_000_000, 65_536), "review staged message limits")
    require((pool.readers, pool.batch_files, pool.attempts, pool.partial_mib, pool.exchange_mib,
             MAX_BODY, MAX_TASK_FILES) == (2, 4, 2, 32, 512, 1_000_000, 8), "review scatter limits")
    require((spill.MIN_DISK,spill.MAX_DISK,spill.BLOCK,spill.PAD,spill.WRITE_WINDOW) ==
            (192,3072,65536,262144,16<<20) and "--peer-disk-mib 192..3072" in cli,
            "review private scratch limits")
    require("--local-pin" in cli and "--readers 1..16" in cli, "missing local worker switch")
    require("--stage-tasks 1..1024" in cli and "--peer-replay" in cli and
            "--peer-timeout-s 1..86400" in cli, "missing staged command help")
    require("--worker-pool" in cli and (MAX_REQUEST, MAX_RESPONSE, SCRATCH >> 20)==
            (3000000,5900000,320), "review worker HTTP limits")
    require(all(s in cli for s in ("--worker-job", "--resume-job", "--index-window 1..6", "--readers 1..4")),
            "missing isolated worker options")
    require((guests.readers, guests.batch_files, guests.attempts, guests.partial_mib, guests.exchange_mib,
             isolated.scratch_mib, isolated.result_mib, isolated.data_mib, isolated.index_window, LOG_LIMIT >> 20)
            == (2, 2, 3, 8, 512, 48, 64, 4096, 1, 32), "review isolated worker limits")
    return {
        "default": "native-cli",
        "local_keys": 131072,
        "remote_keys": opts.groups,
        "scratch_mib": opts.scratch_mib,
        "data_reads": opts.reads,
        "data_mib": opts.data_mib,
        "index_gets": opts.index_gets,
        "index_mib": opts.index_mib,
        "result_mib": opts.result_mib,
        "range_workers": opts.workers,
        "scatter_readers": pool.readers,
        "r2_workers": guests.readers,
        "rpc_request_bytes": MAX_REQUEST,
        "rpc_reply_bytes": MAX_RESPONSE,
        "rpc_scratch_mib": SCRATCH >> 20,
        "peer_window": peers.DEFAULT_WINDOW,
        "peer_window_cap": peers.MAX_WINDOW,
        "peer_map_mib": peers.MAX_MAP >> 20,
        "peer_held_mib": peers.MAX_HELD >> 20,
        "peer_owner_mib": peers.MAX_OWNER >> 20,
        "peer_rank_mib": (peers.MAX_RANK + 64) >> 20,
        "peer_tx_mib": peers.MAX_TX >> 20,
        "peer_disk_min_mib": spill.MIN_DISK,
        "peer_disk_max_mib": spill.MAX_DISK,
        "peer_block_bytes": spill.BLOCK,
        "peer_writeback_mib": spill.WRITE_WINDOW >> 20,
        "writer_parents": writer.MAX_PARENTS,
        "writer_block_mib": writer.AVRO_BLOCK >> 20,
        "writer_block_records": writer.MAX_RECORDS,
        "writer_disk_mib": writer.DEFAULT_DISK,
        "writer_reserve_mib": writer.DEFAULT_RESERVE,
        "r2_attempts": guests.attempts,
        "r2_batch_files": guests.batch_files,
        "r2_partial_mib": guests.partial_mib,
        "r2_scratch_mib": isolated.scratch_mib,
        "r2_result_mib": isolated.result_mib,
        "r2_data_mib": isolated.data_mib,
        "r2_log_mib": LOG_LIMIT >> 20,
        "checkpoint_mib": MAX_BYTES >> 20,
        "pool_ledger_mib": DISK_LIMIT >> 20,
        "checkpoint_reserve_mib": RESERVE >> 20,
        "batch_files": pool.batch_files,
        "attempts": pool.attempts,
        "partial_mib": pool.partial_mib,
        "exchange_mib": pool.exchange_mib,
        "task_bytes": MAX_BODY,
        "cache_pages": opts.cache_pages,
        "frame_files": opts.frame,
        "frame_max": MAX_FILES,
        "raw_page_bytes": pages.RAW,
        "depth": pages.DEPTH,
        "fanout": pages.FAN,
        "projection_bytes": pages.DATA_CAP,
        "group_bytes": pages.GROUP_CAP,
        "inventory_files": min(DEFAULT.files, DEFAULT.fetch_files),
        "directory_files": DEFAULT.files,
    }


def binding(key, d, p):
    """Identify the exact executable and instruction interval for an existing claim."""
    if key in ("frontend", "joins", "sparse", "adaptive", "external-sql", "buffer"):
        image = key if key in ("frontend", "sparse", "adaptive", "external-sql") else "shared"
        digest = d["sha256"] if key != "buffer" else p["sha256"]
        if key == "buffer":
            return image, digest, p["file_offset"], p["bytes"]
        start, end = p["pc"]
        offset = 48816 + start * 4 if key == "frontend" else p["file_offset"]
        return image, digest, offset, (end - start) * 4
    label = p["image"]
    image = "remote" if key == "remote" and label == "stream" else label
    digest = d["image"] if key == "selector" else d["images"][label]
    return image, digest.removeprefix("sha256:"), p["offset"], p["bytes"]


def proof_set(key, d, images, expected):
    rows = d.get("proofs", d.get("local"))
    controls = d.get("missing_all_defined_premise", d.get("refuted_specifications", []))
    if "negative_control" in d:
        controls = [d["negative_control"]]
    require(d.get("zerolang", d.get("zero")) == "0.17.0", key + " wrong prover")
    require(
        len({(p.get("image"), p["name"]) for p in rows}) == len(rows) == expected[0], key + " claim count"
    )
    require(
        len(controls) == expected[1] and all(c["verdict"] == "REFUTED" for c in controls),
        key + " negative control",
    )
    if key in ("frontend", "joins", "sparse", "adaptive", "external-sql"):
        elf = d["elf"]
        require(
            elf["ok"] is False and elf["code"] == "elf-inline-data" and elf["offset"] == 976,
            "review whole-reader proof boundary",
        )
    conditions = excluded = 0
    for p in rows:
        label = key + "/" + p["name"]
        # The writer's two frame conditions are outside the second solver's fragment.
        ineligible = int(key == "writer" and p["name"] in ("emit-posting-key", "mark-membership"))
        require(
            p["verdict"] == "PROVED"
            and p["profile"] == "smt-only"
            and 0 < p["conditions"] == p["second_solver_agreed"] + ineligible
            and p["second_solver_ineligible"] == ineligible
            and p["solver"].startswith("Z3 version 5.1.0 ")
            and p["secondary"] == "0.11.1",
            label + " inconsistent solver receipt",
        )
        conditions += p["conditions"]
        excluded += ineligible
        image, digest, off, n = binding(key, d, p)
        require(
            off >= 0 and n > 0 and off % 4 == n % 4 == 0 and re.fullmatch("[a-f0-9]{64}", digest),
            label + " bad instruction bounds",
        )
        for field in ("spec_sha256", "code_sha256"):
            require(re.fullmatch("sha256:[a-f0-9]{64}", p[field]), label + " bad proof hash")
        # The writer, original selector and 64-bit study rebuild and verify their
        # own temporary images inside the proof runners. A planner name is reused.
        if images and key in ("frontend", "joins", "sparse", "adaptive", "external-sql", "buffer", "stream", "remote", "scatter", "exchange", "relations", "disk-merge", "analytics", "native-spill"):
            raw = images[image]
            require(sha256(raw).hexdigest() == digest, label + " wrong executable")
            code = raw[off : off + n]
            require(
                len(code) == n and "sha256:" + sha256(code).hexdigest() == p["code_sha256"],
                label + " changed instructions",
            )
            if key == "frontend":
                require(images["shared"][off : off + n] == code, label + " changed in shared reader")
            if key in ("frontend", "joins", "buffer"):
                require(images["text"][off : off + n] == code, label + " changed in text reader")
                require(images["sparse"][off : off + n] == code, label + " changed in sparse reader")
            if key in ("frontend", "joins", "sparse", "buffer"):
                require(images["adaptive"][off : off + n] == code, label + " changed in adaptive reader")
            if key in ("frontend", "joins", "sparse", "adaptive", "buffer"):
                require(images["external-sql"][off : off + n] == code, label + " changed in direct SQL")
    return {"slices": len(rows), "conditions": conditions, "ineligible": excluded, "refuted": len(controls)}


def audit(images=False):
    require(__debug__, "assertions must be enabled")
    sys.path.insert(0, str(ROOT / "benchmarks"))
    from sql.capabilities import PAGE, checked, markdown

    rows = checked()
    require(PAGE.read_text() == markdown(rows), "engine/sql/CAPABILITIES.md differs from generated page")
    raw = {k: (ROOT / v).read_bytes() for k, v in IMAGES.items()} if images else {}
    proofs = {}
    counts = {
        "frontend": (7, 2),
        "joins": (24, 3),
        "sparse": (27, 3),
        "adaptive": (32, 3),
        "external-sql": (38, 3),
        "buffer": (3, 0),
        "stream": (12, 1),
        "remote": (24, 1),
        "scatter": (19, 1),
        "exchange": (4, 1),
        "relations": (10, 1),
        "disk-merge": (10, 1),
        "analytics": (41, 1),
        "native-spill": (17, 1),
        "writer": (13, 1),
        "selector": (10, 1),
        "wide": (14, 1),
    }
    for key, _, _, ref in PROOFS:
        proofs[key] = proof_set(key, read(RESULTS / ref), raw, counts[key])
    require(set(counts) == set(proofs), "incomplete proof register")
    for key in ("reader", "pairwise"):
        require(
            read(RESULTS / f"verification/{key}.json")["whole_reader_proved"] is False,
            "review reader proof frontier",
        )
    models = {}
    for item in CHECKS:
        if item.key.startswith("model-"):
            cases = read(RESULTS / item.receipt)["conditions"]
            require(
                cases and all(c["expected"] == c["z3"] == c["bitwuzla"] for c in cases),
                item.key + " model disagreement",
            )
            models[item.key] = len(cases)
    io = {}
    for key, ref in (("stream", "stream/io.json"), ("remote", "remote_stream/reader-io.json")):
        receipt = read(RESULTS / ref)
        cases = receipt.get("cases", receipt["checks"])
        io[key] = receipt.get("total", receipt["checks"])
        require(io[key] == sum(cases.values()) > 0, key + " incomplete fault matrix")
        if raw:
            require(
                sha256(raw[key]).hexdigest() == receipt.get("sha", receipt.get("sha256")),
                key + " changed since I/O tests",
            )
    model = read(PILOT / "model.json")
    require(
        model["model_sha256"] == sha256((PILOT / "Retirement.tla").read_bytes()).hexdigest(),
        "stale cleanup model",
    )
    tla = Counter(c["result"] for c in model["checks"].values())
    protocol = ROOT / "verification/scatter"
    delivery = read(protocol / "model.json")
    require(delivery["model_sha256"] == sha256((protocol / "Scatter.tla").read_bytes()).hexdigest(),
            "stale local delivery model")
    states = delivery["checks"]["checked"]
    controls = Counter(c["result"] for c in delivery["checks"].values())
    require(controls == {"checked":1, "witness":1, "counterexample":7} and states["remaining"]==0
            and states["distinct"]==604, "review S13 controls")
    takeover = read(protocol / "recovery.json")
    require(takeover["model_sha256"] == sha256((protocol / "Recovery.tla").read_bytes()).hexdigest(),
            "stale recovery model")
    recovery_states = takeover["checks"]["checked"]
    negative = Counter(c["result"] for c in takeover["checks"].values())
    require(negative == {"checked":1, "witness":1, "counterexample":7} and recovery_states["remaining"]==0
            and recovery_states["distinct"]==200 and takeover["tasks"]==4, "review S12 recovery controls")
    shared = read(protocol / "shared.json")
    require(shared["model_sha256"] == sha256((protocol / "Shared.tla").read_bytes()).hexdigest(),
            "stale shared-pool model")
    trials = shared["checks"]
    overlap = Counter(c["result"] for c in trials.values())
    require(overlap == {"checked":2, "witness":3, "counterexample":8}
            and trials["checked"]["remaining"] == trials["hold"]["remaining"] == 0
            and trials["checked"]["distinct"] == 5996 and trials["hold"]["distinct"] == 828
            and trials["remote"]["violation"] == "RemoteBound", "review shared-pool controls")
    ledger = read(protocol / "ledger.json")
    require(ledger["model_sha256"] == sha256((protocol / "Ledger.tla").read_bytes()).hexdigest(),
            "stale pool ledger model")
    retained = Counter(c["result"] for c in ledger["checks"].values())
    restart = ledger["checks"]["checked"]
    require(retained == {"checked":1, "witness":1, "counterexample":6}
            and restart["remaining"] == 0 and restart["distinct"] == 9060
            and ledger["checks"]["witness"]["violation"] == "NoHandoff", "review ledger controls")
    confirmation = read(protocol / "confirmation.json")
    require(confirmation["model_sha256"] == sha256((protocol / "Confirm.tla").read_bytes()).hexdigest(),
            "stale completion confirmation model")
    confirm_counts = Counter(c["result"] for c in confirmation["checks"].values())
    confirm_cases = confirmation["checks"]
    require(confirm_counts == {"checked":1, "witness":1, "counterexample":6}
            and confirm_cases["checked"]["remaining"] == 0 and confirm_cases["checked"]["distinct"] == 554
            and confirm_cases["witness"]["steps"].count("Restart")==2
            and confirm_cases["redeliver"]["violation"]=="Protected", "review confirmation controls")
    rounds = read(protocol / "rounds.json")
    rx = rounds["checks"]
    round_counts = Counter(v["result"] for v in rx.values())
    require(rounds["model_sha256"] == sha256((protocol / "Rounds.tla").read_bytes()).hexdigest()
            and round_counts == {"checked":1, "counterexample":9, "witness":1}
            and (rounds["owners"],rounds["rounds"],rounds["sessions"]) == (2,3,2)
            and rx["checked"]["remaining"] == 0 and rx["checked"]["distinct"] == 732
            and rx["refund"]["violation"] == "Covered"
            and rx["truncate"]["violation"] == "Exact"
            and {"Retry","Lose","Replay","Publish"} <= set(rx["witness"]["steps"]),
            "review staged exchange controls")
    peer = read(protocol / "exchange.json")
    require(peer["model_sha256"] == sha256((protocol / "Exchange.tla").read_bytes()).hexdigest(),
            "stale two-input exchange model")
    peer_cases = peer["checks"]
    peer_counts = Counter(c["result"] for c in peer_cases.values())
    require(peer_counts == {"checked": 1, "witness": 1, "counterexample": 9}
            and (peer["owners"], peer["tasks"], peer["attempts"], peer["pins"]) == (2, 3, 2, 2)
            and peer_cases["checked"]["remaining"] == 0
            and peer_cases["checked"]["distinct"] == 10576
            and peer_cases["omit_empty"]["violation"] == "Coverage"
            and peer_cases["duplicate_owner"]["violation"] == "Once"
            and {"RetryMap", "RetryOwner", "MoveHead", "Publish"} <= set(peer_cases["witness"]["steps"]),
            "review peer exchange controls")
    require(tla == {"counterexample": 5, "witness": 2, "completed": 2}, "review cleanup safety assumptions")
    replays = [json.loads(x) for x in (PILOT / "replay-results.jsonl").read_text().splitlines()]
    require(len(replays) == 16 and sum(x["missing"] > 0 for x in replays) == 8, "cleanup replay controls")
    return {
        "capability_rows": len(rows),
        "limits": configuration(),
        "proofs": proofs,
        "io": io,
        "models": models,
        "retirement": dict(tla, replays=len(replays)),
        "delivery": dict(controls, distinct=states["distinct"]),
        "recovery": dict(negative, distinct=recovery_states["distinct"]),
        "sharing": dict(overlap, distinct=trials["checked"]["distinct"], held=trials["hold"]["distinct"]),
        "ledger": dict(retained, distinct=restart["distinct"]),
        "confirmation": dict(confirm_counts, distinct=confirm_cases["checked"]["distinct"]),
        "peer": dict(peer_counts, distinct=peer_cases["checked"]["distinct"]),
        "rounds": dict(round_counts, distinct=rx["checked"]["distinct"]),
        "whole_reader_proved": False,
        "binaries": {k: {"bytes": len(v), "sha256": sha256(v).hexdigest()} for k, v in raw.items()},
    }


def validate_record(report):
    """Refuse a partial, edited, out-of-date or skipped check list."""
    require(
        report["profile"] == "full" and report["complete"] is True and not report.get("record_error"),
        "expected a completed full run",
    )
    require(len(report["checks"]) == len(CHECKS), "check list changed")
    for item, row in zip(CHECKS, report["checks"], strict=True):
        require(
            (row["key"], row["group"], row["command"]) == (item.key, item.group, item.command),
            item.key + " changed recipe",
        )
        require(row["state"] == "pass" and row["code"] == 0, item.key + " did not pass")
        if item.key in CHANNEL_TESTS:
            opened, commands = row.get("apple_channels"), row.get("apple_invocations")
            require(
                type(opened) is int and type(commands) is int and 1 <= opened <= commands,
                item.key + " invalid Apple session counts",
            )
        else:
            require("apple_channels" not in row and "apple_invocations" not in row, "unexpected Apple counts")
        if item.receipt:
            require(row["reference"] == item.receipt, item.key + " wrong reference")
    require(report["facts"]["whole_reader_proved"] is False, "unverified reader claim")
    require(set(report["facts"]["binaries"]) == set(IMAGES), "missing image bindings")
    require(
        report["tools"]["duckdb"] == "2.0.1" and report["guest"]["duckdb"].startswith("v2.0.1 "),
        "wrong reference version",
    )


def public_summary(report):
    """Build the read-only dashboard projection. Never forward logs or paths."""
    validate_record(report)
    f = report["facts"]

    def numbers(row, names):
        require(all(type(row[k]) is int and row[k] >= 0 for k in names), "non-numeric record")
        return {k: row[k] for k in names}

    when = report["finished"]
    require(re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\+00:00", when), "bad UTC time")
    require(
        re.fullmatch("[a-f0-9]{40}", report["base"]) and type(report["dirty"]) is bool,
        "missing base revision",
    )
    tests = []
    for job, row in zip(CHECKS, report["checks"], strict=True):
        tests.append(
            dict(
                key=job.key,
                group=job.group,
                what=job.what,
                **numbers(row, ["cases"] if "cases" in row else []),
                **numbers(row, ["apple_channels", "apple_invocations"] if "apple_channels" in row else []),
            )
        )
    limits = numbers(
        f["limits"],
        [
            "local_keys",
            "remote_keys",
            "scatter_readers",
            "r2_workers",
            "rpc_request_bytes",
            "rpc_reply_bytes",
            "rpc_scratch_mib",
            "peer_window",
            "peer_window_cap",
            "peer_map_mib",
            "peer_held_mib",
            "peer_owner_mib",
            "peer_rank_mib",
            "peer_tx_mib",
            "peer_disk_min_mib",
            "peer_disk_max_mib",
            "peer_block_bytes",
            "peer_writeback_mib",
            "writer_parents",
            "writer_block_mib",
            "writer_block_records",
            "writer_disk_mib",
            "writer_reserve_mib",
            "r2_attempts",
            "r2_batch_files",
            "r2_partial_mib",
            "r2_scratch_mib",
            "r2_result_mib",
            "r2_data_mib",
            "r2_log_mib",
            "checkpoint_mib",
            "pool_ledger_mib",
            "checkpoint_reserve_mib",
            "batch_files",
            "attempts",
            "partial_mib",
            "exchange_mib",
            "task_bytes",
            "scratch_mib",
            "inventory_files",
            "directory_files",
            "frame_files",
            "frame_max",
            "data_reads",
            "data_mib",
            "index_gets",
            "index_mib",
            "result_mib",
        ],
    )
    proof = {
        k: numbers(f["proofs"][k], ["slices", "conditions", "ineligible", "refuted"]) for k, *_ in PROOFS
    }
    binaries = {}
    default = f["limits"]["default"]
    require(default in ("native-cli", "external-sql", "adaptive", "sparse", "text", "shared"), "unknown default SQL reader")
    for name in IMAGES:
        image = f["binaries"][name]
        require(re.fullmatch("[a-f0-9]{64}", image["sha256"]), "bad image hash")
        binaries[name] = dict(sha=image["sha256"][:12], **numbers(image, ["bytes"]))
    tools = {
        k: report["tools"][k] for k in ("python", "packer", "prover", "duckdb", "bitwuzla", "z3", "unicorn")
    }
    require(all(re.fullmatch(r"[A-Za-z0-9 ._()+-]{1,58}", v) for v in tools.values()), "bad tool version")
    return {
        "finished": when,
        "base": report["base"][:10],
        "dirty": report["dirty"],
        "tests": tests,
        "limits": limits,
        "tools": tools,
        "proofs": proof,
        "defaultReader": default,
        "binaries": binaries,
        "io": numbers(f["io"], ["stream", "remote"]),
        "retirement": numbers(f["retirement"], ["counterexample", "witness", "completed", "replays"]),
        "delivery": numbers(f["delivery"], ["counterexample", "distinct", "witness"]),
        "recovery": numbers(f["recovery"], ["counterexample", "distinct", "witness"]),
        "sharing": numbers(f["sharing"], ["counterexample", "distinct", "held","witness"]),
        "ledger": numbers(f["ledger"], ["counterexample", "distinct", "witness"]),
        "confirmation": numbers(f["confirmation"], ["counterexample", "distinct", "witness"]),
        "peer": numbers(f["peer"], ["counterexample", "distinct", "witness"]),
        "rounds": numbers(f["rounds"], ["counterexample", "distinct", "witness"]),
    }


def attempts(runs, problems):
    for path in sorted(runs.glob("*/run.json")):
        try:
            run = read(path)
            require(
                isinstance(run["started"], str)
                and run["run"] == path.parent.name
                and isinstance(run["profile"], str)
                and type(run["complete"]) is bool
                and isinstance(run["checks"], list)
                and all(
                    re.fullmatch("[a-z0-9-]+", row["key"]) and row["state"] in ("pass", "failed", "blocked")
                    for row in run["checks"]
                ),
                "invalid run",
            )
        except (OSError, ValueError, KeyError, TypeError):
            problems.append("unreadable run " + path.parent.name)
            continue
        yield run


def diagnosis(row, folder):
    """Explain private diagnostics without changing the recorded outcome."""
    reason = row.get("reason", "")
    if row.get("code") == -4:
        return "signal 4 (illegal instruction)"
    if row.get("code") != 1:
        return reason
    try:
        text = (folder / (row["key"] + ".log")).read_text(errors="replace")
        if "no runtime client exists: container is stopped" in text:
            return "Apple container stopped before returning a status"
        if '"verdict":"UNKNOWN"' in text:
            reason = "prover returned UNKNOWN"
            # The driver records the directory of the exact failed check.
            loc = re.search(r"exited 1 in [^\n]+/\.build/(proof-[\w-]+(?:/[\w-]+)+)\s", text)
            if loc:
                fragment = Path(loc[1]).name
                receipt = read(folder.parent.parent / loc[1] / "receipt.json")
            else:
                # Temporary fragments disappear. Match the launcher's excerpt
                # to a single complete receipt in the log, never a temporary path.
                excerpt = re.search(r"exited 1 in [^\n]+/([\w-]+)  b'(\{[^'\n]+)'", text)
                if not excerpt:
                    return reason
                fragment, prefix = excerpt.groups()
                matching = [line for line in text.splitlines() if line.startswith(prefix)]
                if len(matching) != 1:
                    return reason
                receipt = json.loads(matching[0])
                if (
                    receipt["schema"] != "zerolang-proof-receipt-v2"
                    or receipt["verdict"] != "UNKNOWN"
                    or receipt["ok"] is not False
                ):
                    return reason
            for query in receipt["solved_queries"]:
                if query["status"] == "timeout":
                    return f"{query['solver']} timeout at {fragment} ({query['ms']} ms)"
    except (OSError, ValueError, KeyError, TypeError):
        pass  # Raw receipts can expire independently of the run ledger.
    return reason


def history(runs):
    problems = []
    for run in attempts(runs, problems):
        checks = run["checks"]
        passed = sum(r["state"] == "pass" for r in checks)
        total = run.get("total", len(checks) if run["complete"] else "?")
        label = "finished" if run["complete"] else "incomplete " + run.get("active", "")
        if not run["complete"] and checks and run.get("stopped_after") == checks[-1]["key"]:
            label = "stopped after " + checks[-1]["key"]
        print(run["run"], f"{run['profile']:<16}", f"{passed}/{total} passed", label)
        for row in checks:
            if row["state"] != "pass":
                print("  ", row["key"], row["state"], diagnosis(row, runs / run["run"]))
        if run.get("record_error"):
            print("   No record saved", run["record_error"])
    for problem in problems:
        print("Review", problem)
    return int(bool(problems))


def status(record, runs):
    problems = []
    cutoff = ""
    try:
        saved = read(record)
        public_summary(saved)
        print(
            "Recorded",
            saved["finished"],
            len(saved["checks"]),
            "checks, base",
            str(saved["base"])[:12],
            "with local edits" if saved.get("dirty") else "",
        )
        cutoff = saved["started"]
        current = fingerprints()
        for key in current.keys() | saved["inputs"].keys():
            if current.get(key) != saved["inputs"].get(key):
                problems.append("changed inputs in " + key)
        facts = saved["facts"]
        require({**audit(), "binaries": facts["binaries"]} == facts, "facts have changed")
        present = 0
        for k, path in IMAGES.items():
            file = ROOT / path
            if not file.is_file():
                continue
            present += 1
            if sha256(file.read_bytes()).hexdigest() != facts["binaries"][k]["sha256"]:
                problems.append("local binary differs from record " + path)
        print(
            f"{present}/{len(IMAGES)} SQL binaries available for comparison. Whole-reader proof remains open."
        )
    except (OSError, ValueError, KeyError, TypeError, AssertionError) as exc:
        problems.append("no valid full record" if not record.exists() else f"invalid record ({exc})")
    # A passing subset cannot erase a failure in an unrelated check.
    states = {}
    latest = None
    for run in attempts(runs, problems):
        if run["started"] < cutoff:
            continue
        latest = run
        for row in run["checks"]:
            states[row["key"]] = (row, run["run"])
    if latest:
        print(
            "Latest local run",
            latest["run"],
            latest["profile"],
            "complete" if latest["complete"] else "incomplete",
        )
        if not latest["complete"] or latest.get("record_error"):
            problems.append(latest.get("record_error", "latest local run is not complete"))
    problems.extend(
        f"{row['key']} {row['state']} in {folder} {diagnosis(row, runs / folder)}"
        for row, folder in states.values()
        if row["state"] != "pass"
    )
    for problem in problems:
        print("Review", problem)
    if not problems:
        print("Recorded inputs match. Use full --record to repeat the checks.")
    return int(bool(problems))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", action="store_true", help="Check the built SQL images as well")
    print(json.dumps(audit(parser.parse_args().images), sort_keys=True, indent=2))
