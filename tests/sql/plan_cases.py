"""Independent full-result oracles for plan, selector and IN-list transitions."""
from collections import Counter
import csv
import io
from pathlib import Path
import random
import subprocess
import sys

LOW, HIGH = -(1 << 63), (1 << 63) - 1
ORDERS = ["orders.parquet"]
JOIN = " FROM t JOIN d USING(customer_id)"
DIM = "customer_segments.parquet"


def fixture(permute):
    source = [LOW, HIGH, 0, None, -11, 27, 5, 1, -1, 1 << 52, -(1 << 52)]
    rows = [(k, i % 23 - 11, None if i % 13 == 2 else i - 46)
            for i in range(147) for k in source]
    if permute:
        random.Random(6178231).shuffle(rows)
    return rows


def write(folder):
    import pyarrow as pa
    import pyarrow.parquet as pq
    for shuffle in (False, True):
        columns = dict(zip(("k", "g", "v"), zip(*fixture(shuffle))))
        table = pa.table({k: pa.array(col, type=pa.int64()) for k, col in columns.items()})
        pq.write_table(table, folder / f"p{int(shuffle)}.parquet",
                       compression="zstd" if shuffle else "snappy", use_dictionary=shuffle,
                       data_page_version="2.0" if shuffle else "1.0", row_group_size=512)


def values(items):
    return "(" + ",".join("NULL" if x is None else str(x) for x in items) + ")"


def cases():
    base = "SELECT COUNT(*),SUM(amount) FROM t WHERE "
    for n in (15, 16, 17, 18, 256, 4097, 8192, 8193, 60_000):
        args = [0] * (n-5) + [LOW, HIGH, -7, 0, 999]
        yield f"in-{n}", base + "customer_id IN " + values(args), [(1, 99)], {}
    for name, args, out in (
            ("mixed", [None, 999, None, 1200, 1200, None], (2, 79)),
            ("null", [None] * 22, (0, None)), ("absent", [1] * 41, (0, None)),
            ("late", [None, 0] * 57 + [1050, None], (1, None))):
        yield "nullable-" + name, base + "customer_id IN " + values(args), [out], {}
    for name, args, out in (
            ("string", ["'q'"] * 8192 + ["'US'"], (2, 79)),
            ("string-null", [None, "'CA'", None], (3, 200)),
            ("string-empty", [None], (0, None))):
        yield name, base + "region IN " + values(args), [out], {}
    terms = [42] * 19
    one = "customer_id IN " + values(terms + [999, 1000, None])
    two = "amount IN " + values(terms + [None, 120, 80])
    for tag, expr in (("first", one + " AND " + two), ("second", two + " AND " + one),
                      ("third", "region='CA' AND " + two + " AND " + one)):
        yield "lists-" + tag, base + expr, [(1, 120)], {}
    for side in ("t", "d"):
        expr = side + ".customer_id IN " + values(terms * 315 + [1000, 1000, None])
        yield "join-" + side, "SELECT COUNT(*), SUM(t.amount)" + JOIN + " WHERE " + expr, \
            [(2, 240)], dict(dimension=DIM)
        key = side + ".customer_id"
        query = "SELECT COUNT(*), SUM(t.amount)" + JOIN + " WHERE "
        long_set = key + " IN " + values([999, 1200] + terms * 10 + [1000, None])
        for tag, condition, expected in (
                ("tail", long_set + " AND " + key + ">999", (3, 220)),
                ("lead", key + "<1100 AND " + long_set, (3, 339)),
                ("between", long_set + " AND " + key + " BETWEEN 1000 AND 1199", (2, 240)),
                ("intersect", long_set + " AND " + key + " IN (1050,NULL,1200)", (1, -20)),
                ("disjoint", key + " IN (1050, 1500) AND " + long_set, (0, None)),
                ("empty", long_set + " AND " + key + " IN (NULL, NULL)", (0, None))):
            yield f"join-{side}-{tag}", query + condition, [expected], dict(dimension=DIM)
        for n in (15, 16, 17, 4097):
            cond = " AND ".join([key + ">0"] * (n - 1) + [key + "=999"])
            yield f"join-{side}-{n}", query + cond, [(1, 99)], dict(dimension=DIM)
    yield "join-both", query + "t.customer_id>999 AND t." + one + \
        " AND d." + one + " AND d.customer_id<=1000", [(2, 240)], dict(dimension=DIM)
    for n in (31, 32, 33, 257, 513, 10_000):
        projections = ("COUNT(*)", "SUM(amount)", "MAX(amount)", "MIN(amount)", "COUNT(amount)")
        result = (5, 279, 120, -20, 4)
        out = [result[i % 5] for i in range(n)]
        q = "SELECT " + ",".join(projections[i % 5] for i in range(n)) + " FROM t"
        yield "fields-" + str(n), q, [out], {}
    yield "join-fields", "SELECT " + ",".join(["SUM(t.amount)"] * 4096) + JOIN, \
        [[319] * 4096], dict(dimension=DIM)
    for n in (2045, 2046, 2047, 4097):
        cond = " AND ".join(["customer_id>=0"]*(n-1) + ["customer_id>=1000"])
        yield f"terms-{n}", "SELECT COUNT(customer_id) FROM t WHERE " + cond, [(3,)], {}
    for shuffle in (False, True):
        source = fixture(shuffle)
        options = {"paths": [f"p{int(shuffle)}.parquet"] * 2}
        for length in (16, 17, 4001):
            members = [LOW, HIGH, 0, -11, 1 << 52, -(1 << 52)] + \
                [-(1 << 45) + i * 4294967296 for i in range(length-7)] + [5]
            random.Random(65431 + length).shuffle(members)
            label = f"{'dict' if shuffle else 'plain'}-{length}"
            pred = " WHERE k IN " + values(members)
            keyset = set(members)
            filtered = [(k, g, v) for k, g, v in source * 2 if k in keyset]
            nums = [v for _, _, v in filtered if v is not None]
            yield label, "SELECT COUNT(*),SUM(v) FROM t" + pred, [(len(filtered), sum(nums))], options
            yield label + "-group", "SELECT g,COUNT(*) FROM t" + pred + " GROUP BY 1", \
                list(Counter(g for _, g, _ in filtered).items()), options
            yield label + "-distinct", "SELECT COUNT(DISTINCT k) FROM t" + pred, \
                [(len({k for k, _, _ in filtered}),)], dict(options, replay=True)
            yield label + "-pairs", "SELECT g,COUNT(DISTINCT k) FROM t" + pred + " GROUP BY 1", \
                [(g, len({k for k, group, _ in filtered if group == g})) for g in range(-11, 12)], \
                dict(options, replay=True)


def check_plans(args, report):
    from cases import command, digest, file_hash, relation, require
    from collect import ENV, WORK

    def execute(name, query, paths, dimension=None):
        query_input = b""
        if name == "stream":
            cmd = [WORK / "stream", "--sql", query, "131072", "64", str(WORK / "tmp")]
            query_input = ("\n".join([str(len(paths)), *paths]) + "\n").encode()
        elif name in ("ice", "duck"):
            sql = query.replace("FROM t", "FROM " + relation(paths) + " AS t")
            if dimension:
                sql = sql.replace("JOIN d", "JOIN " + relation([dimension]) + " AS d")
            cmd = command(WORK, {"sql": sql, "paths": paths}, name, 4)
        else:
            cmd = [WORK / "bin/zeroduck"]
            if name == "replay":
                cmd += ["--spill-rows", "101", "--scratch-mib", "64"]
            if dimension:
                cmd += ["--dimension", dimension]
            cmd += ["-q", query, "--", *paths]
        out, err = WORK / "out", WORK / "err"
        p = subprocess.run([WORK / "measure", "4", "-", out, err, *cmd],
                           input=query_input, capture_output=True, env=ENV, timeout=40)
        require(p.returncode == 0, (name, p.stderr[:80]))
        return int(p.stdout.split()[-1]), out.read_bytes(), err.read_text(errors="replace")[:140]

    counts = Counter()
    failures = []
    matched = set()
    report(files={f: file_hash(WORK / f) for f in (*ORDERS, DIM, "p0.parquet", "p1.parquet", "stream")})
    for key, query, expected, options in cases():
        if args.only and key not in args.only:
            continue
        rows = sorted([["NULL" if v is None else str(v) for v in row] for row in expected])
        dim = options.get("dimension")
        paths = options.get("paths", ORDERS)
        local = ["zero"] if dim else ["zero", "replay" if options.get("replay") else "stream"]
        results = {}
        for name in [*local, "duck", "ice"]:
            status, data, detail = execute(name, query, paths, dim)
            actual = list(csv.reader(io.StringIO(data.decode(), newline=""), strict=True))
            if name == "ice":
                actual = actual[1:]
            if status == 0 and sorted(actual) == rows:
                results[name] = "match"
                counts[name] += 1
            else:
                results[name] = dict(status=status, detail=detail,
                                     first=[line[:5] for line in actual[:1]])
                print(key, name, results[name], file=sys.stderr, flush=True)
                failures.append((key, name))
        report(key=key, bytes=len(query), sql=digest(query.encode()), results=results,
               rows=len(rows), sha=digest(repr(rows).encode()))
        matched.add(key)
    require(matched and (not args.only or matched == set(args.only)), "unknown SQL case")
    if not args.only:
        prefix = "SELECT COUNT(*) FROM t WHERE customer_id IN (" + "0," * 49
        for name in ("zero", "stream"):
            for tail in ("999,)", "NULL,)", ")", "9223372036854775808)", "1) junk junk"):
                status, out, _ = execute(name, prefix + tail, ORDERS)
                require(status == 2 and not out, (name, status, tail, out[:80]))
            # The largest single argument on the pinned 4 KiB Linux guest.
            q = prefix + "1," * ((131071 - len(prefix) - 4) // 2) + "999)"
            status, out, _ = execute(name, q.ljust(131071), ORDERS)
            require(status == 0 and out == b"1\n", (name, status, out[:80]))
    report(end=len(matched), matches=dict(counts), failures=failures)
    require(not failures, failures)


if __name__ == "__main__":
    write(Path(sys.argv[1]))
