"""End-to-end wide plan tests, physical Parquet inputs and exact oracles.

The host only writes fixtures and publishes pins. Native workers independently
bind the same SQL. The guest compares the complete outputs, including order
where specified. These are behavior checks. They produce no timing claims.
"""
from collections import Counter
from dataclasses import replace
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path("/inputs/analytics")
FIELDS = 4097
ROWS = ((0, 2, "foo"), (1, 3, "bar"), (None, 7, "qux"), (2, -4, None))
N = 1123
DEEP = 2300
MANY = ["runs.parquet", "deep.parquet"]


def prepare(folder):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from qa_codes import producer
    from qa_publish import publish
    from r2_pages import Local

    pins = {}
    with producer(Path(".build/vm-input/analytics").resolve()) as codes:
        def table(key, data, ordinal=1, name="t"):
            f = folder / (key + ".parquet")
            pq.write_table(pa.table(data), f, compression="zstd", use_dictionary=True,
                           row_group_size=2048, write_statistics=False, store_schema=False)
            pin, _ = publish(Local(folder / "lake"), [f], name, ordinal, codes, folder=folder)
            pins[key] = pin

        table("orders", dict(zip(("k", "v", "s"), zip(*ROWS))))
        table("columns", {f"c{i}": [i+1, 1, None if i == FIELDS-1 else 2]
                          for i in range(FIELDS)}, 1445)
        table("labels", {"fk": [1, 1, 2], **{f"j{i}": [i, i+1, None] for i in range(1024)}}, name="d")
        table("runs", {"k": [i % 17 for i in range(N)], "v": [i - 548 for i in range(N)]})
        table("deep", {"k": [i % 17 for i in reversed(range(DEEP))],
                       "v": [203 - i for i in reversed(range(DEEP))]})
        pins["many"], _ = publish(Local(folder / "lake"), [folder / name for name in MANY],
                                  "t", 1, codes, folder=folder)
        table("one", {"k": [12345]})
        table("text", {"k": [1, 2, 1], "s": ['"' * 56, '"' * 55 + "a", "label" * 17]})
    (folder / "pins.json").write_text(json.dumps(pins))


def balanced(items):
    while len(items) > 1:
        items = ["(" + "+".join(items[i:i+2]) + ")" for i in range(0, len(items), 2)]
    return items[0]


def queries():
    for length in (8191, 8192, 8193, 32_720):
        values = "9," * (length-1) + "1"
        yield f"in-{length}", "orders", "SELECT COUNT(*),SUM(v) FROM t WHERE k IN (" + values + ")", [(1, 3)]
    for tag, condition, result in (
            ("hit", "k IN (" + "3,"*8192 + "NULL,2,2)", 1),
            ("unknown", "k NOT IN (" + "3,"*8193 + "NULL,2)", 0),
            ("string", "s IN (" + "'x',"*8192 + "NULL,'bar')", 1),
            ("overlap", "k IN (" + "3,"*8192 + "2) OR s='foo'", 2),
            ("between", "k BETWEEN 0 AND 1 AND s NOT IN (" + "'q',"*8192 + "'foo')", 1)):
        yield "null-" + tag, "orders", "SELECT COUNT(*) FROM t WHERE " + condition, [(result,)]
    for n in (4095, 4096, 4097, 7201):
        yield f"terms-{n}", "orders", "SELECT SUM(v) FROM t WHERE " + "k>=0 AND "*(n-1) + "k=1", [(3,)]
    for n in (2048, 2049, 4097):
        yield f"ops-{n}", "orders", "SELECT SUM(" + balanced(["v"]*n) + ") FROM t", [(8*n,)]
    for n in (255, 256, 257, 513, 2047, 2048, 2049, 4101):
        sql = "SELECT " + ",".join(["SUM(v)"]*(n-1) + ["COUNT(s)"]) + " FROM t"
        yield f"measures-{n}", "orders", sql, [[8]*(n-1) + [3]]
    for n in (511, 512, 513, 1445, 4095, 4096, 4097):
        # Include the indexed field, so the exact active width is n.
        ids = list(range(n)) if n >= 1445 else [*range(n-1), 1444]
        cols = [f"c{i}" for i in ids]
        total = sum(i+1 for i in ids) + n + (0 if n == FIELDS else 2*n)
        yield f"sum-{n}", "columns", "SELECT SUM(" + balanced(cols) + ") FROM t", [(total,)]
        yield f"filter-{n}", "columns", "SELECT COUNT(*) FROM t WHERE " + \
            " AND ".join(c + ">=1" for c in cols[:-1]) + f" AND {cols[-1]}=1", [(1,)]
    cols = [f"c{i}" for i in range(FIELDS)]
    yield "late-null", "columns", "SELECT " + ",".join(cols) + " FROM t", [
        list(range(1, FIELDS+1)), [1]*FIELDS, [2]*(FIELDS-1)+[None]]
    for left, right in ((256, 256), (1023, 1024), (1024, 1024), (1025, 1024)):
        # A 10-bit split used to share space with a flag for comma joins.
        filters = [f"c{i}>=1" for i in range(1, left-1)] + ["c1444>=1"] + [f"j{i}>=0" for i in range(right)]
        result = [(4, 2*(left-1) + 2 + 4*(right-1)+2)]
        for comma in (False, True):
            base = " FROM t,d WHERE c0=fk AND " if comma else " FROM t JOIN d ON c0=fk WHERE "
            sql = f"SELECT COUNT(*),SUM(c{left-2}+j{right-1})" + base + " AND ".join(filters)
            yield f"join-{left}-{right}-{int(comma)}", "columns", sql, result
    # 16 MiB of cursor buffers. Widths straddle the former indivisible
    # record size. Two resident groups force repeated consolidation.
    for n, many in ((510, False), (2046, False), (2047, False), (2047, True)):
        sql = "SELECT k," + ",".join(["SUM(v)"]*(n-1) + ["COUNT(*)"]) + " FROM t GROUP BY 1 ORDER BY 1"
        rows = []
        for k in range(17):
            values = [i-548 for i in range(k, N, 17)]
            if many:
                # More than eight 16 MiB runs. Consolidate before the
                # final merge and coalesce overlapping keys across tasks.
                values.extend(203-i for i in range(k, DEEP, 17))
            rows.append([k] + [sum(values)]*(n-1) + [len(values)])
        tag, source = ("many", "many") if many else (str(n), "runs")
        yield f"spill-{tag}", source, sql, rows
    for n in (1023, 1024, 1025, 32_750):
        yield f"row-{n}", "one", "SELECT " + ",".join(["k"]*n) + " FROM t", [[12345]*n]
    labels = ['"' * 56, '"' * 55 + "a", "label" * 17]
    for n in (612, 1030):
        yield f"text-{n}", "text", "SELECT " + ",".join(["s"]*n) + " FROM t", [[s]*n for s in labels]


def check(args, report):
    sys.path.extend(("/scripts/analytics", "/scripts/remote_stream", "/scripts/movielens"))
    from cases import duck_args, ice_args, digest, file_hash, relation, require
    from collect import ENV, WORK
    from qa_driver import Budget, run
    from qa_join import join
    from qa_native import IMAGES, verify
    from r2_pages import Local

    os.sched_setaffinity(0, range(4))
    pins = json.loads((WORK / "pins.json").read_bytes())
    lake = Local(WORK / "lake")
    report(images=IMAGES, digest=verify(ROOT), fixtures={k: file_hash(WORK / (k + ".parquet"))
           for k in pins if k != "many"}, cpus=4, memory_mib=1024)
    done, failures, counts = set(), [], Counter()
    for key, source, sql, expected in queries():
        if args.only and key not in args.only:
            continue
        require(0 < len(sql.encode()) < 65536, key)
        paths = MANY if source == "many" else [source + ".parquet"]
        ref = sql.replace("FROM t", "FROM " + relation(paths) + " AS t")
        ref = ref.replace("JOIN d", "JOIN " + relation(["labels.parquet"]) + " AS d")
        ref = ref.replace(" AS t,d ", " AS t," + relation(["labels.parquet"]) + " AS d ")
        ordered = "ORDER BY" in sql

        def check_rows(rows):
            if not ordered:
                rows = sorted(rows, key=repr)
            return rows

        wanted = check_rows([["NULL" if v is None else str(v) for v in row] for row in expected])
        scratch = 1280 if source == "many" else 512
        reference = {"duck": [s.replace("3GiB", "1GiB").replace("2GiB", f"{scratch}MiB")
                              for s in duck_args(WORK, 4)] + ["-c", ref],
                     "ice": [s if s != "3072" else "1024" for s in ice_args(WORK, 4)] + ["--mode", "csv", ref]}
        results = {}
        for engine in ("zero", "duck", "ice"):
            try:
                if engine == "zero":
                    budget = Budget(workers=3, memory_mib=1024, groups=2 if key.startswith("spill-") else 4096,
                                    scratch_mib=scratch, seconds=60)
                    opts = (ROOT, lake, pins[source])
                    data, stats = (join(*opts, pins["labels"], sql, budget, folder=WORK / "tmp")
                                   if key.startswith("join-") else run(*opts, sql, budget, folder=WORK / "tmp"))
                    counters = {n: stats[n] for n in ("pruned", "tasks", "peak_frame", "partial_bytes",
                                "group_slots", "worker_spill", "merge_spill", "data_bytes", "data_gets",
                                "peak_inflight") if n in stats}
                    if key.startswith("in-"):
                        require(not stats["pruned"], "a partial IN posting must never filter a row")
                    if key.startswith("spill-"):
                        require(stats["worker_spill"] > 0 and stats["merge_spill"] > 0, counters)
                    if key == "spill-2047":
                        require(stats["worker_spill"] > (64 << 20) and stats["peak_frame"] == 65568, counters)
                    if key == "spill-many":
                        require(stats["tasks"] >= 2 and stats["peak_inflight"] >= 2 and
                                stats["worker_spill"] > (N + DEEP)*65568, counters)
                    if key.startswith("text-"):
                        # Three ordinary rows, two continuations. The coordinator
                        # adds its own delimiter after receiving the worker bytes.
                        require(stats["partial_bytes"] == 5 * len(expected[0]) * 64, counters)
                    # A hard resource cap must return a specific refusal
                    # with no answer. Recheck the same successful SQL.
                    denial = {
                        "spill-2047": (dict(scratch_mib=0), "local sorted-run scratch"),
                        "row-32750": (dict(partial_mib=1), "output bytes"),
                    }.get(key)
                    if denial:
                        settings, reason = denial
                        try:
                            run(*opts, sql, replace(budget, **settings), folder=WORK / "tmp")
                        except ValueError as error:
                            require(reason in str(error), (reason, str(error)))
                        else:
                            raise ValueError(("missing explicit resource refusal", settings))
                        counters["refused"] = reason
                else:
                    p = subprocess.run(reference[engine], capture_output=True, env=ENV, timeout=60)
                    if p.returncode:
                        results[engine] = {"status": p.returncode, "detail": p.stderr.decode(errors="replace")[:160]}
                        failures.append((key, engine))
                        continue
                    data = p.stdout
                rows = list(csv.reader(io.StringIO(data.decode(), newline=""), strict=True))
                if engine == "ice":
                    rows = rows[1:]
                if engine == "zero":
                    rows = [["NULL" if x == "" else x for x in row] for row in rows]
                rows = check_rows(rows)
                if rows != wanted:
                    first = next((i for i, (row, example) in enumerate(zip(rows, wanted))
                                  if row != example), None)
                    raise ValueError((len(rows), len(wanted), first,
                                      [r[:4] for r in rows[:1]], [r[:4] for r in wanted[:1]]))
                counts[engine] += 1
                results[engine] = "match"
            except (ValueError, RuntimeError, TimeoutError, subprocess.TimeoutExpired) as error:
                results[engine] = {"error": str(error)[:220]}
                failures.append((key, engine))
        done.add(key)
        if not all(r == "match" for r in results.values()):
            print(key, results, file=sys.stderr, flush=True)
        report(key=key, bytes=len(sql), sql=digest(sql.encode()), results=results, rows=len(wanted),
               scratch_mib=scratch, paths=paths,
               sha=hashlib.sha256(repr(wanted).encode()).hexdigest(),
               metrics=counters if results.get("zero") == "match" else None)
    report(end=len(done), matches=dict(counts), failures=failures)
    require(done and (not args.only or done == set(args.only)), "unknown indexed case")
    require(not failures, failures)


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
