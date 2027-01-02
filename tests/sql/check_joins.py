"""Differential SQL join tests. The guest only receives the files and SQL."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import random
import shutil
import tempfile

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from check_queries import ROOT, execute
from kernel_offsets import ADAPTIVE, EXTERNAL

LOW, HIGH = -(1 << 63), (1 << 63) - 1
MEASURES = ("count(*), sum(f.amount), count(f.amount), min(f.amount), max(f.amount), "
            "sum(f.amount)::VARCHAR || '/' || count(f.amount)::VARCHAR, "
            "concat(sum(f.amount), '/', count(f.amount))")
JOIN = " FROM t f JOIN d b ON f.fk = b.dk"
GROUP = " GROUP BY b.attr ORDER BY b.attr ASC NULLS LAST"


def key_sets():
    # Equal weights, accidental gaps, endpoint wrap and a filter removing
    # the single outlier. These cases are independent of the scale study.
    return {
        "cross": [1, -1, 0, 1, 0, -1, None],
        "high": [HIGH, HIGH-2, HIGH-1, None],
        "low": [LOW+2, LOW+1, LOW],
        "edge": [LOW, HIGH, LOW, HIGH],
        "hole": [-2, -1, 1, 2, None],
        "repeat_gap": [3, -2, 0, 3, -2, 0, None],
        "weight": [1, -1, 0, -1, 1, None],
        "filtered": [33, 1, -1, 0, 0, 1, -1],
        "point": [0, 0, 0],
    }


def fixtures(root, seed):
    rng = random.Random(seed)

    def put(name, data, *, codec="snappy", dictionary=True, page="1.0", rows=179):
        pq.write_table(pa.table(data), root / name, compression=codec, use_dictionary=dictionary,
                       data_page_version=page, row_group_size=rows)

    def numbers(values, bits=64):
        return pa.array(values, pa.int32() if bits == 32 else pa.int64())

    # The first four keys all hash to the last slot, forcing wraparound
    # and holes in private worker tables. Repeated attributes keep weight.
    keys = [208899 + i * (1 << 26) for i in range(5)]
    dim = [*keys[:4], keys[2], 0, 0, 0, -1, -1, 1, 2, None, HIGH, LOW, 3, 3]
    attrs = [-8, 0, None, 7, 0, -1, -1, None, 1, 0, 42, 42, 999, HIGH, LOW, 42, 42]
    put("dim", {"dk": numbers(dim), "attr": numbers(attrs)})
    fact = [*reversed(keys), 0, 0, -1, -1, 1, 2, None, HIGH, LOW, 3, 4]
    amounts = [None, HIGH, LOW, 9, 1, HIGH, HIGH, LOW, -2, None, None, 88, HIGH, LOW, None, 999]
    put("fact", {"fk": numbers(fact), "amount": numbers(amounts)}, codec="none", dictionary=False)
    put("nulls", {"dk": numbers([None] * 240), "attr": numbers([1] * 240)})
    put("null_fact", {"fk": numbers([None] * 240), "amount": numbers([17] * 240)})
    for dictionary in (False, True):
        put(f"empty_dim{int(dictionary)}", {"dk": numbers([]), "attr": numbers([])}, dictionary=dictionary)
        put(f"empty_fact{int(dictionary)}", {"fk": numbers([]), "amount": numbers([])}, dictionary=dictionary)
    put("unused", {"dk": numbers([4, 4]), "attr": numbers([None, None])})
    put("words", {"dk": ["foo", "x"], "attr": [2, -1]})
    put("bad", {"amount": numbers([1]), "fk": numbers([1], 32)})
    put("ambig", {"dk": numbers([1, 2]), "DK": numbers([3, 4])})
    put("quoted", {'Order "ID"': numbers([1, 1, None, 2], 32), "left": numbers([2, 3, 4, None])})
    put("lines", {"bill total": numbers([10, -90, 30, 40]), 'ORDER "id"': numbers([1, 2, 1, 3])})
    put("only", {"fk": numbers([0, 1, 1, 3, None]), "amount": numbers([1, -5, 8, None, -4])})
    put("shared", {"FK": numbers([1, 2, 1, 3, None], 32), "attr": numbers([0, 2, None, 0, -7])})
    for i in range(9):
        pool = [None, -3, -1, 0, 1, 2, 3, 7, 33, 42, 1 << 26, 1 << 27]
        codec = ["snappy", "zstd", "none"][i % 3]
        dkeys = rng.choices(pool, k=421)
        put(f"d{i}", {"dk": numbers(dkeys, 32 if i % 2 else 64),
                     "attr": numbers(rng.choices([None, -9, 0, 2, 3, 33], k=len(dkeys)), 32)},
            page="2.0" if i % 2 else "1.0", codec=codec, dictionary=i % 4 != 1)
        for j in range(3):
            count = 731 + j
            put(f"f{i}-{j}", {"amount": numbers(rng.choices([None, -90, 3, 4, 5, 27], k=count)),
                              "fk": numbers(rng.choices(pool + [420, 500], k=count), 64 if i % 2 else 32)},
                codec=codec, page="2.0" if j != 1 else "1.0", dictionary=i % 4 != 2)

    # Compact multiplicities put the correct count above 32 bits. A
    # closed-form check avoids expanding 4.9 billion rows in the oracle.
    put("repeat", {"dk": numbers([7] * 70000), "attr": numbers([5] * 70000)}, rows=4096)
    put("negative", {"fk": numbers([7] * 70000), "amount": numbers([LOW] * 70000)}, rows=4096)
    for n in (131072, 131073):
        put(f"keys{n}", {"dk": numbers(range(n))}, rows=4096, dictionary=False, codec="none")
    for n in (1048576, 1048577):
        put(f"rows{n}", {"dk": numbers([0] * n), "attr": numbers([1] * n)}, rows=65536)
    put("split", {"dk": numbers([0] * 65536 + [1] * 65537), "attr": numbers(range(131073))}, rows=4096)
    # The exact group ceiling plus a separate NULL group. Output is
    # compared in full so the last key, ordering and NULL all matter.
    put("full", {"dk": numbers([0] * 65536 + [1] * 65537),
                 "attr": numbers([*range(-65536, 65536), None])}, rows=4096)
    for i in (0, 1):
        put(f"split{i}", {"fk": numbers([i]), "amount": numbers([i])})
    for name, keys in key_sets().items():
        put(name, {"dk": numbers(keys), "attr": numbers(range(len(keys)))}, rows=2)
    # Unique, contiguous keys. Attributes overlap, both NULL and zero
    # appear repeatedly, and four unequal attributes collide at slot -1.
    codes = [208899 + i * (1 << 26) for i in range(4)]
    ranks = [-1, 3, 0, 2, -4, -2, 5, -3, 6, 1, 4, None]
    labels = [codes[0], None, 0, codes[1], LOW, 0, codes[2], HIGH, None, codes[0], codes[3], 98]
    for name, attrs in [("codes", labels), ("unknown", [None]*len(ranks))]:
        put(name, {"dk": numbers(ranks, 32), "attr": numbers(attrs)}, rows=3, page="2.0")
    put("shuffled", {"fk": numbers([*ranks, *reversed(ranks), -5, 7]),
                     "amount": numbers([HIGH, None, -3, 1, 12, LOW, 2, None, 3, 42, -1, 11, 10]*2)},
        dictionary=False, rows=5)
    # The last biased worker reference must still fit in 32 bits.
    put("ranks", {"dk": numbers(range(65535, -65537, -1)), "attr": numbers(range(131072))},
        rows=4096, dictionary=False)
    put("all_ranks", {"fk": numbers(range(-65536, 65536)), "amount": numbers(range(131072))},
        rows=4096, dictionary=False)
    # A bounded map can be very sparse. Cover spans just below, at
    # and above the cutoff at both signed endpoints and across zero.
    sparse_probes = []
    for span in (131071, 131072, 131073):
        keys = [0, span-1, 3, 107, 1638, span//2]
        for i,first in enumerate((LOW,-65536,HIGH+1-span)):
            values = [first+key for key in keys]
            put(f"sparse{span}-{i}", {"dk": numbers(values), "attr": numbers([0, None, LOW, HIGH, None, 0])},
                rows=2, page="2.0", dictionary=False)
            sparse_probes.extend(first+key+off for key in keys for off in (-1,0,1)
                                 if LOW<=first+key+off<=HIGH)
    for i in range(2):
        vals = [*sparse_probes, None] if i else sparse_probes
        put(f"probes{i}", {"fk": numbers(vals), "amount": numbers(rng.choices([LOW, HIGH, -8, 9, None], k=len(vals)))},
            codec=("zstd" if i else "snappy"), dictionary=bool(i), rows=35)
    for name, values in [("extreme", [HIGH, LOW]), ("middle", [12, -99]), ("absent", [None, None])]:
        put(name, {"fk": numbers([0,0]), "amount": numbers(values)})
    probes = [LOW, LOW+1, LOW+2, LOW+3, -4, -3, -2, -1, 0, 1, 2, 3, HIGH-3, HIGH-2, HIGH-1, HIGH]
    for i in range(3):
        data = probes*21
        if i == 1:
            data[::53] = [None]*len(data[::53])
        if i == 2:
            data[75] = None
        put(f"mixed{i}", {"fk": numbers(data),
                           "amount": numbers(([None, LOW, HIGH, -98, -1, 0, 6, 14]*42))},
            rows=48, codec=("none", "snappy", "zstd")[i], dictionary=bool(i), page="2.0" if i==2 else "1.0")


def statements(seed):
    # Each triple is (dimension, ordered facts, SQL). Lists include
    # repeated paths so the reader cannot accidentally deduplicate input.
    for expr in ("", "f.fk IS NULL", "b.dk IS NULL", "f.fk IS NOT NULL"):
        for key in ("", "b.attr, "):
            yield "dim", ["fact"], "SELECT " + key + MEASURES + JOIN + (
                " WHERE " + expr if expr else "") + (GROUP if key else "")
    for predicate in [
        "b.dk > 1000000000 AND f.fk < 0", "b.dk IN (-1, 1, 3) AND f.fk IS NOT NULL",
        "f.fk >= -1 AND b.dk < 5 AND f.fk <> 2 AND b.dk != 0", "b.dk BETWEEN 2 AND 3",
        "f.fk BETWEEN -3 AND 0 AND f.fk <= -1", "b.dk=0", "f.fk IS NULL AND b.dk IS NOT NULL",
        f"f.fk={LOW}", f"b.dk={HIGH}", " AND ".join(["b.dk >= -3"] * 16),
        "f.fk IN (" + ",".join(map(str, range(16))) + ")",
    ]:
        for key in ("", "b.attr, "):
            yield "dim", ["fact"] * 9, "SELECT " + key + MEASURES + JOIN + " WHERE " + predicate + (
                GROUP if key else "")
    for dim in ("dim", "nulls", "unused"):
        yield dim, ["fact", "fact"], "SELECT count(*), sum(amount) FROM d INNER JOIN t ON dk=fk"
        yield dim, ["fact"], "SELECT count(*),attr,sum(amount) FROM t JOIN d ON dk=fk GROUP BY 2 ORDER BY 2"
    for sql in [
        "SELECT max(f.amount), count(b.dk), count(f.fk), count(f.amount), sum(f.amount), min(f.amount), sum(f.amount)" + JOIN,
        "select sum(amount), attr, min(amount) from d as b join t as f on dk=fk group by attr order by 2 limit 4;",
        "SELECT count(*)" + JOIN + " AND b.dk>=0 AND f.fk<=5 WHERE f.fk<>1",
        "SELECT count(*), min(b.dk), max(f.fk)" + JOIN,
        "SELECT f.fk,count(*),sum(amount)" + JOIN + " GROUP BY f.fk ORDER BY 1",
        "SELECT count(*),sum(amount)" + JOIN + " GROUP BY b.attr ORDER BY b.attr LIMIT 1",
        "SELECT count(*)" + JOIN + " LIMIT 0",
        "SELECT count(*)" + JOIN + " LIMIT 131072",
        "SELECT " + ",".join(["sum(amount)"] * 31 + ["attr"]) + JOIN + " GROUP BY 32 ORDER BY 32",
        "SELECT " + ",".join(["count(*)"] * 32) + JOIN,
    ]:
        yield "dim", ["fact"], sql
    for sql in [
        'SELECT "left", SUM("bill total") FROM t JOIN d USING ("order ""id""") GROUP BY 1 ORDER BY 1',
        'SELECT count(*) FROM t "on" JOIN d "join" ON "JOIN"."Order ""ID"""="on"."Order ""id"""',
    ]:
        yield "quoted", ["lines"], sql
    for sql in [
        "SELECT fk, SUM(amount), count(fk) FROM d JOIN t USING (fK) GROUP BY fk ORDER BY 1",
        "SELECT sum(fk),count(*) FROM t JOIN d USING (fk) WHERE fk >= 0",
        "select count(*), sum(amount) from t a inner join d b using (fk) where a.fk=1 and b.fk=1",
        "SELECT count(*) FROM t",
    ]:
        yield "shared", ["only"], sql
    for sql in [
        "SELECT count(*),sum(a.amount) FROM t a JOIN t b ON a.fk=b.fk",
        "SELECT b.amount, count(*),sum(a.amount) FROM t a INNER JOIN t b USING(fk) GROUP BY b.amount ORDER BY 1",
    ]:
        yield "-", ["only"], sql
    rng = random.Random(seed + 1)
    for i in range(9):
        files = [f"f{i}-{j}" for j in (2, 0, 1, 1)]
        for j in range(12):
            sql = rng.choice([" FROM t f JOIN d b ON f.fk=b.dk", " FROM d b JOIN t f ON b.dk=f.fk",
                              " FROM t AS f INNER JOIN d AS b ON b.dk=f.fk"])
            filters = []
            for ref in ["f.fk", "b.dk"]:
                term = rng.choice(["", "IS NULL", "IS NOT NULL", "IN (3,7,-1,3)", "BETWEEN -1 AND 7",
                                   rng.choice(["=", "<>", "!=", "<", ">", ">=", "<="]) + " " + str(rng.randint(-4, 9))])
                if term:
                    filters.append(ref + " " + term)
            if filters:
                sql += " WHERE " + " AND ".join(filters)
            key = "b.attr, " if j % 2 else ""
            yield f"d{i}", files, "SELECT " + key + MEASURES + sql + (GROUP if key else "")
    yield "keys131072", ["fact"], "SELECT count(*),sum(amount)" + JOIN
    yield "rows1048576", ["split0"], "SELECT b.attr,count(*),sum(amount)" + JOIN + GROUP
    yield "full", ["split0", "split1"], "SELECT b.attr,count(*),sum(amount)" + JOIN + GROUP
    yield "full", ["split0", "split1"], "SELECT b.attr,count(*),sum(amount)" + JOIN + GROUP + " LIMIT 131072"
    yield "full", ["split1", "split0"], "SELECT count(*),b.attr" + JOIN + " GROUP BY 2 ORDER BY 2 LIMIT 1"
    yield "keys131073", ["fact"], "SELECT count(*),sum(amount)" + JOIN + " WHERE b.dk < 131072"
    for cols in ("", "b.attr, "):
        yield "dim", ["null_fact"], "SELECT " + cols + MEASURES + JOIN + (GROUP if cols else "")
        for i in (0, 1):
            for dim, shards in [(f"empty_dim{i}", ["fact"]), ("dim", [f"empty_fact{i}"]),
                                (f"empty_dim{i}", [f"empty_fact{i}"]),
                                ("dim", [f"empty_fact{i}", "fact", f"empty_fact{i}"])]:
                yield dim, shards, "SELECT " + cols + MEASURES + JOIN + (GROUP if cols else "")
    for dim in key_sets():
        shards = ["mixed0", "mixed1", "mixed2", "mixed0"]
        query = "SELECT " + MEASURES + JOIN
        for where in ("", "f.fk < 1", "b.dk < 15", "f.fk > 6 AND f.fk < 9",
                      "f.fk IN (1, -1, 0)", "b.dk IS NULL", "f.fk IS NULL",
                      f"f.fk BETWEEN {LOW} AND {HIGH}", f"f.fk = {HIGH}", f"b.dk = {LOW}"):
            yield dim, shards, query + (" WHERE " + where if where else "")
        yield dim, ["mixed2"], query
        yield dim, shards, "SELECT b.attr, " + MEASURES + JOIN + GROUP
    # Many more files than workers. Only the first file has the extremes.
    for shards in (["extreme"]+["middle"]*39, ["extreme"]+["absent"]*39):
        yield "point", shards, "SELECT " + MEASURES + JOIN
        yield "codes", shards, "SELECT b.attr, " + MEASURES + JOIN + GROUP
        yield "repeat_gap", shards, "SELECT " + MEASURES + JOIN
    for dim in ("codes", "unknown", "high", "low"):
        for clause in ("", " AND b.dk>=-3", " WHERE f.fk >= 0", " WHERE f.fk IN (-1,2,3)",
                       " WHERE f.fk BETWEEN -4 AND 3", " WHERE b.dk<>2", " WHERE f.fk IS NULL"):
            yield dim, ["shuffled", "mixed0", "mixed1", "mixed2"], "SELECT b.attr, " + MEASURES + JOIN + clause + GROUP
        yield dim, ["shuffled"], "SELECT b.dk, " + MEASURES + JOIN + " GROUP BY b.dk ORDER BY 1"
    yield "ranks", ["all_ranks"], "SELECT b.attr,count(*),sum(amount)" + JOIN + GROUP
    yield "ranks", ["all_ranks"], "SELECT b.attr,count(*),sum(amount)" + JOIN + " WHERE f.fk=-65536" + GROUP
    for span in (131071,131072,131073):
        for i in range(3):
            for cols in ("", "b.attr, "):
                for clause in ("", " WHERE f.fk>=0", " WHERE b.dk<>0 AND f.fk IS NOT NULL"):
                    sql = "SELECT "+cols+MEASURES+JOIN+clause+(GROUP if cols else "")
                    yield f"sparse{span}-{i}", ["probes0","probes1","probes0"], sql
    for cols in ("", "b.attr, "):
        for filter_ in ("b.dk<>1", "b.dk BETWEEN -65534 AND 65535 AND b.dk<>20",
                        "b.dk IN (-65536,-24,131,256,1024,65535)"):
            yield "ranks", ["all_ranks"], "SELECT "+cols+MEASURES+JOIN+" WHERE "+filter_+(GROUP if cols else "")
    for sql in [
        "SELECT b.attr,COUNT(f.amount),SUM(f.amount)" + JOIN + " WHERE f.fk IN (0,1,2) AND b.dk IN (1,2,3)" + GROUP,
        "SELECT b.attr,COUNT(f.fk),COUNT(b.dk),SUM(b.dk)" + JOIN + " GROUP BY 1 ORDER BY b.attr",
        "SELECT b.dk,count(*),sum(f.amount)" + JOIN + " GROUP BY b.dk ORDER BY b.dk",
        "SELECT COUNT(*),SUM(amount)" + JOIN + " WHERE b.dk BETWEEN -1 AND 3 AND b.dk <> 0 AND f.fk >= 0",
        "SELECT count(*) AS matches, max(f.amount) AS highest FROM d AS b JOIN t AS f ON b.dk=f.fk",
        "SELECT count(*),sum(f.amount) FROM fact f JOIN dimension b ON f.fk=b.dk",
        "SELECT sum(t.amount) FROM dim JOIN t ON t.fk=dim.dk",
    ]:
        yield "dim", ["fact"], sql


def beyond_capacity():
    yield "keys131073", ["fact"], "SELECT count(*)" + JOIN
    yield "split", ["split0", "split1"], "SELECT b.attr,count(*)" + JOIN + GROUP
    yield "split", ["split1", "split0"], "SELECT b.attr,count(*)" + JOIN + GROUP + " LIMIT 0"
    yield "rows1048577", ["split0"], "SELECT b.attr,count(*)" + JOIN + GROUP


def rejected(adaptive=False):
    one = "SELECT count(*)" + JOIN
    for kind in ("LEFT", "RIGHT", "FULL OUTER", "SEMI", "ANTI", "NATURAL", "CROSS", "ASOF", "POSITIONAL"):
        yield "dim", ["fact"], one.replace("JOIN", kind + " JOIN")
    for suffix in [
        " WHERE fk=9223372036854775808", " WHERE dk=-9223372036854775809", " WHERE dk IS",
        " AND f.amount>0", " WHERE d.dk=0", " WHERE b.attr=1", " WHERE x.dk=0",
        " WHERE fk=1 OR dk IS NULL", " WHERE fk IN (1,2) AND fk>0", " WHERE fk>0 AND fk IN (1,2)",
        " WHERE dk IN (" + ",".join(map(str, range(17))) + ")", " WHERE " + " AND ".join(["fk>0"]*17),
        " WHERE fk='1'", " WHERE fk LIKE '%'", " WHERE dk=1 AND", " WHERE dk <> NULL",
        " JOIN d b2 ON b2.dk=f.fk", " GROUP BY 1", " GROUP BY f.amount", " ORDER BY 1",
        " LIMIT 131073", " LIMIT -1", " LIMIT 2 OFFSET 1", " HAVING count(*) > 1",
        "; SELECT count(*) FROM t", ";;", " extra", " --foo",
    ]:
        yield "dim", ["fact"], one + suffix
    for tail in ["f.fk=f.fk", "b.dk=b.dk", "f.fk=b.dk AND b.attr=f.amount", "b.dk", "f.fk<>b.dk",
                 "f.fk IS NOT DISTINCT FROM b.dk", "f.fk=unknown", "f.fk=b.", "f.fk=b.dk=f.fk"]:
        yield "dim", ["fact"], "SELECT count(*) FROM t f JOIN d b ON " + tail
    for sel in ["*", "b.attr", "b.attr,count(*)", "sum(b.attr)", "sum(f.fk),min(f.amount)",
                "sum(f.amount),count(b.attr)", "sum(typo)", "count(distinct f.fk)", "avg(amount)",
                "count(*) as", "count(*) as \"\"", ",".join(["count(*)"] * 33)]:
        yield "dim", ["fact"], "SELECT " + sel + JOIN
    for group in ["1,2", "2", "b.dk", "b.attr ORDER BY 2", "1 ORDER BY 1 DESC", "1 ORDER BY 1 NULLS FIRST"]:
        yield "dim", ["fact"], "SELECT b.attr, count(*)" + JOIN + " GROUP BY " + group
    for sql in [
        "SELECT count(*) FROM t JOIN d USING (fk)", "SELECT count(*) FROM t JOIN z ON fk=dk",
        "SELECT count(*) FROM t a JOIN d A ON a.fk=A.dk", "SELECT count(*) FROM t a JOIN d b ON t.fk=d.dk",
        "SELECT count(*) FROM t \"join\" d ON fk=dk", "SELECT count(*) FROM t JOIN d \"on\" fk=dk",
        "SELECT count(*) FROM d a JOIN d b ON a.dk=b.dk",
        "SELECT count(*) FROM read_parquet('other') f JOIN d b ON f.fk=b.dk",
    ]:
        yield "dim", ["fact"], sql
    for dim in ("-", "words", "ambig", "missing"):
        yield dim, ["fact"], one
    if not adaptive:
        yield from beyond_capacity()
    yield "dim", ["fact", "bad"], one
    yield "dim", ["fact", "missing"], one
    yield "shared", ["only"], "SELECT sum(fk) FROM t JOIN d ON t.fk=d.fk"
    yield "shared", ["only"], "SELECT count(*) FROM t JOIN d USING (fk) AND fk=1"
    yield "shared", ["only"], "SELECT count(*) FROM t JOIN d USING (fk,amount)"
    yield "-", ["only"], "SELECT sum(amount) FROM t a JOIN t b USING (fk)"
    yield "-", ["only", "only"], "SELECT count(*) FROM t a JOIN t b ON a.fk=b.fk"


def run(root, args):
    root.chmod(0o755)
    shutil.copyfile(args.reader, root / "reader")
    (root / "reader").chmod(0o755)
    shutil.copyfile(Path(__file__).with_name("join_worker.sh"), root / "worker.sh")
    fixtures(root, args.seed)
    cases = list(statements(args.seed))
    adaptive = sha256(args.reader.read_bytes()).hexdigest() in (ADAPTIVE, EXTERNAL)
    if adaptive:
        cases.extend(beyond_capacity())
    expected = []
    with duckdb.connect(config={"threads": 1}) as db:
        for dim, files, sql in cases:
            db.read_parquet([str(root / name) for name in files]).create_view("t", replace=True)
            if dim != "-":
                db.read_parquet(str(root / dim)).create_view("d", replace=True)
            if "FROM fact " in sql or "FROM dim " in sql:
                db.execute("CREATE OR REPLACE TEMP VIEW fact AS SELECT * FROM t")
                db.execute("CREATE OR REPLACE TEMP VIEW dim AS SELECT * FROM d")
                db.execute("CREATE OR REPLACE TEMP VIEW dimension AS SELECT * FROM d")
            rows = db.execute(sql).fetchall()
            expected.append("".join(",".join("NULL" if v is None else str(v) for v in row) + "\n"
                                    for row in rows).encode())
    valid = len(expected)
    n = 70000**2
    for key in ("", "b.attr, "):
        cases.append(("repeat", ["negative"], "SELECT " + key + MEASURES + JOIN + (GROUP if key else "")))
        expected.append((("5," if key else "") + f"{n},{LOW*n},{n},{LOW},{LOW},{LOW*n}/{n},{LOW*n}/{n}\n").encode())
    invalid = list(rejected(adaptive))
    cases.extend(invalid)
    expected.extend([None] * len(invalid))
    (root / "cases.tsv").write_text("".join(f"{dim}\t{','.join(files)}\t{sql}\n" for dim, files, sql in cases))
    results = execute(root, args.apple)
    failures = []
    for i, (case, want, result) in enumerate(zip(cases, expected, results, strict=True)):
        code, data = result.decode().split(":", 1)
        got = bytes.fromhex(data)
        if (code, got) != (("2", b"") if want is None else ("0", want)):
            failures.append(i)
            if len(failures) <= 12:
                other = want or b""
                at = next((j for j,(a,b) in enumerate(zip(got, other)) if a != b), min(len(got), len(other)))
                window = slice(max(0, at-64), at+128)
                print(i, str(case)[:260], "status", code, "first difference", at, "lengths", len(got), len(other),
                      "got", got[window], "expected", other[window] if want is not None else "rejection")
    report = dict(duckdb=duckdb.__version__, pyarrow=pa.__version__, seed=args.seed,
                  reader_sha256=sha256(args.reader.read_bytes()).hexdigest(), duckdb_queries=valid,
                  joins=sum(" JOIN " in sql.upper() for _,_,sql in cases[:valid]),
                  closed_form=2, expected_rejections=len(invalid), failures=failures)
    print(json.dumps(report, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apple", action="store_true")
    parser.add_argument("--reader", type=Path, default=ROOT / ".build/zeroduck-shared")
    parser.add_argument("--seed", type=int, default=93811)
    args = parser.parse_args()
    base = ROOT / (".build/vm-input" if args.apple else ".build")
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sql-joins-", dir=base) as tmp:
        run(Path(tmp), args)
