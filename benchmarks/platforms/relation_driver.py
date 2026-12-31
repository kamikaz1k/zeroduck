"""Sealed map barriers, split budgets and one common peer session per SQL query."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from hashlib import file_digest
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory, TemporaryFile
from time import monotonic
from time import monotonic_ns as clock
from types import SimpleNamespace

from exchange_driver import Exchange
from query import Options, rss
from peer_spill import configuration, location, paced, run_limit, scratch_mib
from query_job import execute_query, program
from r2_pages import MIB, check, digest, encode, hexword, integer
from ranged import time_left
from relation_ops import bind
from round_driver import job_timeout
from route_wire import MAX_TX, ROUTE_SHA
from runtime import Result
from scatter_limits import Pool


def lower(spec, shape, control, engine):
    """Lower native field bindings into the existing checked per-input plans.

    Signed input keys are the complete predicates. Only an explicit JOIN u
    binds the second pin. Each physical side gets its own share of each cap.
    """
    inputs = []
    keys = shape.sources
    check(
        shape.two_tables == ("right_pin" in spec),
        "right pin and joined table must match",
    )
    if shape.two_tables:
        pin = spec["right_pin"]
        check(
            type(pin) is dict
            and pin["mode"] == spec["pin"]["mode"]
            and pin["format"] == "ZDR1",
            "invalid right pin",
        )
        hexword(pin["run"], 16)
    for side, key in enumerate(keys):
        child = deepcopy(spec)
        right = child.pop("right_pin", None)
        if side and shape.two_tables:
            child["pin"] = right
        case = shape.case(side)
        child.update(
            sql=case.sql,
            case=case.control if control else None,
            image=engine.image,
            nonce=digest(encode([spec["nonce"], side])),
        )
        child["options"]["engine"] = engine.name
        # Only the final stage accepts extended output. Each child still
        # uses the original planner and bounded eight-MiB map protocol.
        if "peer_disk_mib" in child:
            child["options"]["result_mib"] = min(64, child["options"]["result_mib"])
        for section, item in (
            ("options", "data_mib"),
            ("options", "reads"),
            ("options", "index_mib"),
            ("options", "index_gets"),
            ("pool", "exchange_mib"),
        ):
            budget = integer(spec[section][item], len(keys))
            child[section][item] = (budget + len(keys) - 1 - side) // len(keys)
        inputs.append(child)
    return inputs


class Collect(Exchange):
    parts_only = True

    def run(
        self,
        store,
        fleet,
        spec,
        engine,
        tasks,
        window,
        key,
        result,
        work,
        timeout,
        space,
    ):
        op = self.plan["relation"]
        check(
            self.side == len(self.counts)
            and op["jobs"][self.side] == digest(encode(spec))
            and op["keys"][self.side] == key
            and engine.name == self.plan["engine"]
            and engine.image == self.plan["image"]
            and self.store is store
            and fleet is self.fleet,
            "wrong relational input",
        )
        self.spec = spec
        _, details = self.maps(tasks, window, self.workers, space)
        self.counts.append(window.accepted)
        check(self.completed == sum(self.counts), "incomplete map")
        return details, None, None


def execute(
    store,
    fleet,
    spec,
    installed,
    scratch,
    fan,
    *,
    control=False,
    fault=None,
    timeout=86400,
    output=None,
    ledger=None,
):
    start = clock()
    deadline = min(
        monotonic() + job_timeout(spec, timeout),
        getattr(store, "read_deadline", float("inf")),
    )
    opts = Options(**spec["options"])
    pool = Pool(**spec["pool"])
    folder = installed.binaries
    check(
        type(control) is bool and (not control or installed.duck and fleet.controls),
        "control disabled",
    )
    check(
        fault is None
        or (
            store.mode == "emulator"
            and fault
            in (
                "owner",
                "map",
                "right-map",
                "fold",
                "advance",
                "forget-prefix",
                "forget-map",
            )
        ),
        "fault control",
    )
    check(
        store.ranges_only
        and not opts.scan
        and opts.engine == "zero"
        and getattr(fleet, "allocation", None) is None
        and pool.readers == fleet.width == 4
        and len({e.netloc for e in fleet.channels}) == 4
        and all(getattr(e, "tls", {}).get("context") for e in fleet.channels),
        "four dedicated read-only TLS slots required",
    )
    program(spec, opts, folder, installed)
    shape = bind(folder, spec["sql"], scratch)
    engine = installed.duck if control else installed.zero
    inputs = lower(spec, shape, control, engine)
    exchange = Collect(fan, fault, ledger=ledger)
    if spec.get("retry_reader"):
        from reader_retry import Rescue

        check(len(inputs) == 1, "reader replay supports a single input")
        exchange.rescue = Rescue()
    exchange.store, exchange.fleet, exchange.end = store, fleet, deadline
    exchange.binary = engine.name == "zero"
    exchange.codec = spec["codec"]
    exchange.plan = dict(
        job=digest(encode(spec)),
        session=token_hex(32),
        batch_ranges=spec.get("batch_ranges", True),
        route=ROUTE_SHA,
        fan=fan,
        budget=min(MAX_TX, pool.exchange_mib * MIB),
        engine=engine.name,
        image=engine.image,
        groups=opts.groups,
        scratch=opts.scratch_mib,
        case=[shape.left, True, shape.limit],
        codec=exchange.codec,
        relation=shape.plan([digest(encode(child)) for child in inputs]),
    )
    dest = scratch
    disk_mode = "peer_disk_mib" in spec
    result_mib = integer(
        opts.result_mib,
        1,
        64 if not disk_mode else min(512, spec["peer_disk_mib"] // 2),
    )
    if disk_mode:
        exchange.plan["disk"] = configuration(spec["peer_disk_mib"])
        dest = location(exchange.plan)
        exchange.stats.update(
            spill_mib=spec["peer_disk_mib"],
            run_limit=run_limit(exchange.plan),
            sql_scratch_mib=scratch_mib(exchange.plan),
        )
    exchange.scope = digest(encode(exchange.plan))
    prepared = clock()
    sides = []
    with (
        TemporaryDirectory(dir=dest, prefix="rel-") as tmp,
        paced(TemporaryFile(dir=dest), disk_mode) as spool,
    ):
        result = Result(spool, result_mib * MIB)
        with ThreadPoolExecutor(4) as workers:
            exchange.workers = workers
            try:
                for i, child in enumerate(inputs):
                    exchange.side = i
                    exchange.store = (
                        store.at_run(child["pin"]["run"])
                        if i and shape.two_tables
                        else store
                    )
                    row = execute_query(
                        exchange.store,
                        fleet,
                        spec=child,
                        installed=installed,
                        scratch=scratch,
                        exchange=exchange,
                        timeout=time_left(deadline),
                    )
                    check(
                        "answer" not in row and row["tasks"] == exchange.counts[i],
                        "map barrier",
                    )
                    sides.append(row)
                window = SimpleNamespace(pool=pool, accepted=sum(exchange.counts))
                owners, stats, gather = exchange.owners(
                    workers, exchange.outputs, window, folder, Path(tmp), result
                )
                time_left(deadline)
            finally:
                exchange.cleanup(workers)
        ans = result.summary()
        check(spool.tell() == ans["bytes"], "result length")
        spool.seek(0)
        check(
            file_digest(spool, "sha256").hexdigest() == ans["sha"], "result integrity"
        )
        traffic = store.stats()
        check(
            set(traffic) <= {"index", "data"}
            and all(not v["put"] and not v["tx"] for v in traffic.values()),
            "unexpected remote write",
        )
        counters = {
            k: sum(s[k] for s in sides)
            for k in (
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
        }
        check(
            counters["charged_bytes"] <= opts.data_mib * MIB
            and counters["charged_gets"] <= opts.reads
            and counters["index_bytes"] <= opts.index_mib * MIB
            and counters["index_gets"] <= opts.index_gets
            and counters["partial_bytes"] <= pool.exchange_mib * MIB,
            "combined job budget",
        )
        # Cleanup has its own short timeout. It cannot extend the query's
        # budget or authorize publication of a late result.
        time_left(deadline)
        if output is not None:
            spool.seek(0)
            while raw := spool.read(65536):
                check(output.write(raw) == len(raw), "short output")
        return dict(
            engine=engine.name,
            worker=engine.image,
            answer=ans,
            traffic=traffic,
            readers=4,
            batch=pool.batch_files,
            inventory=sides[0]["inventory"],
            scan=False,
            handoff="direct",
            binding=vars(shape),
            input_pins=[digest(encode(child["pin"])) for child in inputs],
            kernel=exchange.plan["relation"]["kernel"],
            **({"external": exchange.plan["disk"]["image"]} if disk_mode else {}),
            ordered=exchange.plan["relation"]["ordered"],
            prepare_ns=prepared - start,
            plan_sha=digest(encode([s["plan_sha"] for s in sides])),
            inputs=sides,
            shared_input=shape.shared,
            gather=gather,
            stats=stats,
            driver_kib=rss(),
            ns=clock() - start,
            exchange=dict(
                fan=fan, owners=owners, charged=exchange.stage_bytes, **exchange.stats
            ),
            **counters,
        )
