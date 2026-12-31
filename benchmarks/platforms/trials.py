"""Indexed comparisons. Persist counters and digests, never grants, inputs or complete output."""

from contextlib import nullcontext
from hashlib import sha256
from time import monotonic_ns

from attached import Attached
from cases import Case
from design import comparison
from distinct import CASE as MILLION
from endpoints import Indexed, PoolClient
from fixtures_lab import inputs
from lab import LAB, workers
from model import CASES as REPEATED
from query_job import definition, execute_query
from r2_pages import check, encode

CASES = {
    "winner": Case(7, True, 1),
    "complete": Case(7, True),
    "null-keys": Case(8, True),
    "empty": Case(123, True),
    "missing": Case(123, False),
    "sum": Case(7, False),
    "nullable": Case(9, False),
    "all-null": Case(8, False),
    "sum-only": None,
    "count-only": None,
    "limits": Case(-(1 << 31), True, 3),
    "high": Case(10, True, 10),
}
METRICS = [
    "engine",
    "worker",
    "readers",
    "batch",
    "epoch",
    "handoff",
    "restored",
    "launched",
    "longest_ns",
    "waves_ns",
    "feed_ns",
    "finish_ns",
    "ns",
    "selection_ns",
    "partial_sha",
    "plan_sha",
    "tasks",
    "files",
    "groups",
    "data_gets",
    "data_bytes",
    "index_gets",
    "index_bytes",
    "retries",
    "peak_tasks",
    "worker_kib",
    "worker_cpu_us",
    "worker_runs",
    "worker_scratch",
    "charged_gets",
    "charged_bytes",
    "partial_bytes",
    "driver_kib",
]


def scenario(data, query, engine, readers, *, batch=2):
    pin, queries = inputs(data)
    expected = queries[query]
    control = None
    if engine == "duckdb":
        if data == "million":
            control = MILLION
        elif data == "repeated" or data.startswith("directory"):
            control = REPEATED[query]
        elif data.startswith("pin"):
            control = CASES[query]
        else:
            from design import HOLDS

            control = HOLDS[query]
        check(control is not None, "no partial SQL control")
    else:
        check(engine == "zero", "engine")
    spec = definition(
        pin,
        expected["sql"],
        readers=readers,
        batch=batch,
        case=control,
        codec="zlib1",
        index_window=4,
    )
    return spec, expected["answer"]


def once(
    runtime,
    data,
    query,
    spec,
    answer,
    *,
    checkpoint=None,
    resume=False,
    hook=lambda *a: None,
    transport=None,
    **options,
):
    cfg = workers(runtime, spec["pool"]["readers"])
    pool = PoolClient(cfg, controls=True) if transport is None else transport
    store = Indexed(cfg, spec["pin"]["run"])
    with Attached(checkpoint, resume=resume) if checkpoint else nullcontext() as journal:
        kwargs = {"resume": journal.identity()[1]} if resume else {"spec": spec}
        start = monotonic_ns()
        r = execute_query(store, pool, checkpoint=journal, hook=hook, **kwargs, **options)
        end = monotonic_ns()
    check(r["answer"] == answer and not r["scan"], "wrong original-file answer")
    check(0 < r["ns"] <= end - start, "measurement")
    return summarize(runtime, data, query, spec, r, pool.summary())


def summarize(runtime, data, query, spec, r, transfer):
    data_totals = r["traffic"].get("data", {})
    reads = data_totals.get("get", 0)
    body = data_totals.get("rx", 0)
    writes = sum(t["put"] for t in r["traffic"].values())
    check(writes == 0 and r["launched"] == transfer.get("calls", 0), "unexpected traffic")
    check(r["index_bytes"] == r["traffic"]["index"]["rx"], "index payload")
    check(r["charged_bytes"] >= body and reads <= r["charged_gets"], "read metering")
    if not r["restored"] and not r["retries"]:
        check((r["data_gets"], r["data_bytes"]) == (reads, body), "differing ranges")
    return dict(
        runtime=runtime,
        dataset=data,
        query=query,
        **({"sizing": r["sizing"]} if "sizing" in r else {}),
        spec_id=sha256(encode(spec)).hexdigest(),
        result={k: v for k, v in r["answer"].items() if k != "preview"},
        rpc=transfer,
        storage={"known_gets": reads, "known_bytes": body, "puts": writes},
        final_kib=r["gather"]["rss_kib"],
        final_cpu_us=r["gather"]["user_us"] + r["gather"]["system_us"],
        final_user_us=r["gather"]["user_us"],
        final_system_us=r["gather"]["system_us"],
        planner_kib=r["planner"]["rss_kib"],
        final_scratch=r["stats"].get("peak_scratch"),
        final_runs=r["stats"].get("runs"),
        **{k: r[k] for k in METRICS},
    )


def save(name, results):
    path = LAB / (name + ".json")
    check(not path.exists(), "choose a fresh output")
    path.write_bytes(encode(results) + b"\n")


def matrix():
    trials = []
    for index, (data, query) in enumerate(
        [
            *(("pin1", name) for name in CASES),
            ("pin2", "winner"),
            ("repeated", "missing"),
            ("repeated", "one"),
            ("repeated", "long"),
            ("million", "distinct"),
        ]
    ):
        n = (1, 2, 4)[index % 3] if data.startswith("pin") else 4
        batch = 1 if data == "million" else 2
        engines = ["zero", "duckdb"] if index % 2 == 0 else ["duckdb", "zero"]
        rows = []
        common = None
        for engine in engines:
            if engine == "duckdb" and data.startswith("pin") and CASES[query] is None:
                continue
            spec, answer = scenario(data, query, engine, n, batch=batch)
            profile = comparison(spec)
            if common is None:
                common = profile
            check(profile == common, "unmatched scatter/gather query or limits")
            for runtime in ["lambda", "pod"] if index % 2 == 0 else ["pod", "lambda"]:
                row = once(runtime, data, query, spec, answer)
                rows.append(row)
            if engine == "zero":
                check(
                    rows[-1]["partial_sha"] == rows[-2]["partial_sha"],
                    "different ZeroLang partials",
                )
        check(
            len({(x["plan_sha"], x["data_bytes"], x["index_bytes"]) for x in rows}) == 1,
            "unequal indexed access",
        )
        trials.extend(rows)
        print(
            data,
            query,
            n,
            " ".join(f"{r['runtime']}/{r['engine']} {r['ns'] / 1e6:.0f}ms" for r in rows),
            flush=True,
        )
    save("portable", trials)


if __name__ == "__main__":
    matrix()
