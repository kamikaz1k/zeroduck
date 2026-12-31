"""Small reproducible DuckDB oracles for A02. No TPC-H extension needed."""

import io
import json
import random
from datetime import date, timedelta
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from qa_cases import LINEITEM, Q1, Q6
from qa_layout import describe
from qa_oracle import reference
from qa_publish import publish
from qa_wire import field_type, schema
from r2_pages import encode

WIDTHS = (2, 4, 6, 9, 11, 14, 16, 18)


def physical_checks():
    """Pin every signed width including the precision and scale boundaries."""
    for width, precision in enumerate(WIDTHS, 1):
        assert field_type(f"decimal128({precision}, 0):fixed{width}") == (
            32 + (width << 8) + (precision << 16)
        )
    for kind in [
        "decimal128(18, 19):int64",
        "decimal128(19, 0):int64",
        "decimal128(10, 0):int32",
        "decimal128(4, 2):fixed0",
        "decimal128(2, -1):int32",
        "decimal128(7, 2)",
        "decimal128(7, 2):int32x",
        "date64[ms]",
        "timestamp[us]",
        *(f"decimal128({p + 1}, 0):fixed{i}" for i, p in enumerate(WIDTHS, 1)),
    ]:
        try:
            schema("t", [("a", kind)], 1)
        except ValueError:
            continue
        raise AssertionError(f"accepted unsupported Parquet type {kind}")


def values(seed):
    """NULL keys/amounts, negative coefficients, all-NULL measures, leap days."""
    rng = random.Random(seed)
    dates = [
        date.fromisoformat(s)
        for s in (
            "0001-01-01",
            "1900-02-28",
            "1969-12-31",
            "1970-01-01",
            "1993-12-31",
            "1994-01-01",
            "1994-01-02",
            "1994-12-31",
            "1995-01-01",
            "1996-02-29",
            "1998-09-02",
            "1998-09-03",
            "2000-02-29",
            "9999-12-31",
        )
    ]
    for i in range(71):
        dt = dates[i % len(dates)] if i % 17 else None
        later = dt + timedelta(days=1) if dt and dt < date.max else dt
        last = i % 11 == 0
        yield (
            seed * 100 + i,
            None if i % 13 == 0 or last else rng.choice([1, 21, 23, 24, 25, 29]),
            None
            if i % 19 == 0 or last
            else Decimal(rng.randrange(-1500000, 3000001)).scaleb(-2),
            None
            if i % 23 == 0 or last
            else Decimal(rng.choice([-1, 0, 4, 5, 6, 7, 8])).scaleb(-2),
            None if i % 7 == 0 or last else Decimal(rng.randrange(0, 9)).scaleb(-2),
            "Z" if last else rng.choice(["A", "N", "R", None]),
            "F" if last else rng.choice(["F", "O", None]),
            dt,
            later,
            later if i % 2 else dt,
            rng.choice(["MAIL", "SHIP", "TRUCK", None]),
            Decimal("9999999999999999.99") if i % 3 else Decimal("-1234567890123456.78"),
        )


def file(seed, integer):
    measure = pa.decimal128
    fields = pa.schema(
        [
            ("l_orderkey", pa.int64()),
            ("l_quantity", measure(9, 2)),
            ("l_extendedprice", measure(15, 2 if integer else 3)),
            ("l_discount", measure(8, 2 if integer else 3)),
            ("l_tax", measure(7, 2)),
            ("l_returnflag", pa.string()),
            ("l_linestatus", pa.string()),
            ("l_shipdate", pa.date32()),
            ("l_commitdate", pa.date32()),
            ("l_receiptdate", pa.date32()),
            ("l_shipmode", pa.string()),
            ("large", measure(18, 2)),
        ]
    )
    table = pa.Table.from_arrays(
        [pa.array(a, f.type) for a, f in zip(zip(*values(seed)), fields, strict=True)],
        schema=fields,
    )
    if not integer:
        for i, p in enumerate(WIDTHS, 1):
            # Width 8 uses all 18 fractional places. Other columns exercise
            # signed constants, 0 and the most negative allowed coefficient.
            scale = p if i == 8 else i - 1
            limit = 10**p - 1
            choices = [None, -limit, -1, 0, 1, limit, limit]
            vals = [choices[(n + seed) % len(choices)] for n in range(table.num_rows)]
            table = table.append_column(
                f"wide{i}",
                pa.array(
                    [None if v is None else Decimal(v).scaleb(-scale) for v in vals],
                    type=measure(p, scale),
                ),
            )
    buf = io.BytesIO()
    pq.write_table(
        table,
        buf,
        row_group_size=29,
        store_schema=False,
        data_page_version="1.0",
        store_decimal_as_integer=integer,
        compression="snappy" if seed % 2 else "NONE",
        use_dictionary=seed % 2 == 0,
    )
    raw = buf.getvalue()
    fields = dict(describe(raw, "lineitem", 8)[0])
    if integer:
        assert fields["l_quantity"].endswith(":int32")
        assert fields["l_extendedprice"].endswith(":int64")
    else:
        for i in range(1, 9):
            assert fields[f"wide{i}"].endswith(f":fixed{i}")
    return raw


def questions():
    for case in LINEITEM.values():
        yield case.sql
    yield Q1.replace("CAST('1998-09-02' AS date)", "DATE '1998-12-01' - INTERVAL '90' DAY")
    yield Q6.replace("1994", "1967").replace("1995", "1968")
    yield Q6.replace("l_quantity < 24", "l_quantity < 23").replace(
        "0.05\n    AND 0.07", "(0.06 - 0.01) AND (0.06 + 0.01)"
    )
    yield "select count(*),sum(large),avg(large),min(large),max(large) from lineitem"
    yield "select l_returnflag,sum(l_quantity),avg(l_quantity),min(l_tax) from lineitem group by 1 order by 1"
    yield "select l_shipdate,count(*),sum(l_extendedprice),avg(l_discount) from lineitem group by 1 order by 1"
    yield "select min(l_shipdate), max(l_shipdate), count(l_shipdate) from lineitem"
    yield "select l_returnflag, sum(l_extendedprice*l_discount) as net from lineitem group by 1 having net > -0.01 order by 2 desc, 1 limit 4"
    yield "select l_orderkey, l_shipdate, l_discount, l_extendedprice*(1-l_discount)*(1+l_tax) from lineitem order by 1 limit 500"
    yield "select cast(1.005 as decimal(3,2)),cast(-1.005 as decimal(3,2)), cast(-2.5 as integer),cast(2.5 as bigint) from lineitem limit 1"
    yield "select l_orderkey,cast(l_quantity as int),cast(l_discount as decimal(8,6)),cast(l_extendedprice*l_tax as decimal(11,1)) from lineitem order by 1 limit 500"
    yield "select case when l_discount>.05 then 'costly' else 'other' end as band, sum(l_extendedprice) from lineitem group by band order by band"
    yield "select sum(case when l_quantity is not null then l_quantity*(1-l_discount) else 0 end), count(case when l_discount between .05 and .07 then 1 end) from lineitem"
    yield "select sum(case when l_quantity>10 then case when l_discount is null then 4 else 3 end else 2 end) from lineitem"
    yield "select sum(case when l_orderkey>0 then 1 else large*12345 end) from lineitem"
    yield "select sum(case when l_shipmode='SHIP' or l_shipmode='MAIL' then 1 else 0 end), sum(case when l_shipmode<>'SHIP' and l_shipmode<>'MAIL' then 1 else 0 end) from lineitem"
    yield "select l_orderkey,case when l_discount=.05 then l_shipdate else null end,case when l_quantity=23 then 'a,''b' else '' end from lineitem order by 1 limit 500"
    yield "select l_quantity * (1+l_tax) as price, count(*) from lineitem group by l_quantity*(1+l_tax) order by price"
    yield "select sum(l_quantity*(1-l_tax)) from lineitem having sum(l_quantity*(1-l_tax)) >= 3.12"
    yield "select sum(l_extendedprice * (1-l_discount)),max(l_tax),avg(l_quantity) from lineitem where l_returnflag='Z'"
    for p in [
        "l_shipdate = DATE '1969-12-31'",
        "l_shipdate IN (DATE '1995-01-01',DATE '1994-01-01')",
        "l_shipdate=DATE '2000-01-31' + INTERVAL 1 MONTH",
        "l_shipdate=DATE '1996-02-29' + INTERVAL 1 YEAR",
        "l_shipdate=DATE '1900-03-31' - INTERVAL '1' MONTH",
        "l_shipdate=DATE '2001-01-01'",
        "l_shipdate=DATE '1994-01-01' or l_shipdate is null",
        "l_discount = .05",
        "l_discount = -.01",
        "l_discount = .0501",
        "l_discount in (.0501,-.0101)",
        "l_discount between -.0102 and .0499",
        "l_discount < -.0101",
        "l_discount >= .0501",
        "l_orderkey=100.9",
        "l_orderkey<101.1",
        "l_orderkey between 121.2 and 149.9",
        "l_discount in (0,0.05,0.05,NULL)",
        "l_discount not in (0.05,NULL)",
        "l_shipmode not in ('SHIP', 'MAIL')",
        "not (l_quantity is null or l_tax >= l_discount)",
        "l_shipdate < l_commitdate and l_receiptdate > l_shipdate",
        "l_shipmode > l_returnflag",
        "l_discount = null",
    ]:
        yield "select count(*),count(l_discount),sum(l_quantity) from lineitem where " + p


def nested(count=32):
    rng = random.Random(73501)

    def term(depth):
        if depth == 0 or rng.random() < 0.3:
            return rng.choice(
                [
                    "l_discount is null",
                    "l_tax>=.05",
                    "l_quantity is not null",
                    "l_orderkey<140",
                    "l_discount not in (0, .05, null)",
                    "l_returnflag = 'A'",
                    "l_returnflag = null",
                    "l_shipmode in ('SHIP','MAIL')",
                    "l_shipdate=DATE '1994-12-31'",
                    "l_orderkey not between 100 and 160",
                    "l_shipdate<l_receiptdate",
                ]
            )
        if rng.random() < 0.25:
            return "not (" + term(depth - 1) + ")"
        return "(" + term(depth - 1) + rng.choice([" and ", " or "]) + term(depth - 1) + ")"

    for _ in range(count):
        yield "select count(*),sum(l_extendedprice*(1-l_tax)) from lineitem where " + term(4)


def expressions(count=36):
    """Vary scales, NULL propagation and precedence independently of the benchmark."""
    rng = random.Random(60817)
    operands = [
        "l_quantity",
        "l_discount",
        "l_tax",
        "l_extendedprice",
        "-12.345",
        "1",
        "-.01",
        "2.00",
        "0",
    ]
    # Limit the number of products so every generated expression is
    # representable for this fixture, on both sides of the comparison.
    for i in range(count):
        a, b, c, d = rng.choices(operands, k=4)
        x, y = rng.choices(["+", "-"], k=2)
        test = rng.choice(
            [
                "l_discount > l_tax",
                "l_shipdate is null",
                "l_quantity < 24",
                "l_shipmode = 'MAIL' or l_returnflag is null",
            ]
        )
        body = [
            f"({a} {x} {b}) * ({c} {y} {d})",
            f"{a} {x} {b} * {c} {y} {d}",
            f"case when {test} then {a} * {b} else {c} {y} {d} end",
            f"cast({a} {x} {b} * {c} as decimal(16,{i % 5}))",
        ][i % 4]
        yield f"select count({body}), sum({body}), min({body}), max({body}) from lineitem"


FAILURES = [
    "select sum(large * 100) from lineitem",
    "select sum(cast(l_quantity as decimal(1,0))) from lineitem",
    "select max(cast(large as int)) from lineitem",
    "select sum(l_orderkey*9223372036854775807) from lineitem",
    "select count(*) from lineitem where l_shipdate=DATE '1900-02-29'",
    "select count(*) from lineitem where l_shipdate=CAST('2000-02-30' AS DATE)",
]


def prepare(folder, lake, codes):
    physical_checks()
    pin = json.loads(
        (Path(__file__).resolve().parents[1] / "results/tpch/sf1-reference.json").read_text()
    )
    for n, query in ((1, Q1), (6, Q6)):
        assert pin["queries"][n - 1]["sql_sha256"] == sha256(query.encode()).hexdigest()
    suites = []
    for integer in [True, False]:
        blobs = [file(seed, integer) for seed in range(1, 4)]
        fs = []
        for n, blob in enumerate(blobs):
            path = folder / f"boundary-{int(integer)}-{n}.parquet"
            path.write_bytes(blob)
            fs.append(str(path))
        with duckdb.connect(config={"threads": 1, "memory_limit": "128MiB"}) as db:
            db.read_parquet(fs).create_view("lineitem")
            cases = [reference(db, sql) for sql in questions()]
            if integer:
                cases.extend(reference(db, sql) for sql in nested())
            else:
                for i in range(1, 9):
                    cases.append(
                        reference(
                            db,
                            f"select min(wide{i}), max(wide{i}), "
                            f"count(wide{i}), sum(wide{i}) from lineitem",
                        )
                    )
                cases.append(
                    reference(
                        db,
                        "select l_orderkey,wide1,wide7,wide8 from lineitem "
                        "order by 1 limit 500",
                    )
                )
            cases.extend(reference(db, sql) for sql in expressions())
            for sql in FAILURES:
                try:
                    db.execute(sql).fetchall()
                except (duckdb.ConversionException, duckdb.OutOfRangeException):
                    continue
                raise AssertionError("expected DuckDB failure: " + sql)

        def ticket(order, idx):
            return publish(lake, order, "lineitem", idx, codes, folder=folder)[0]

        suites.append(
            {
                "little": integer,
                "forward": ticket(blobs, 8),
                "reverse": ticket(blobs[::-1], 8),
                "decimal": ticket(blobs, 4),
                "cases": cases,
                "failures": FAILURES,
            }
        )
    try:
        ticket([file(1, True), file(2, False)], 8)
    except ValueError as exc:
        assert "mixed physical schemas" in str(exc), exc
    else:
        raise AssertionError("mixed DECIMAL storage accepted as a single pin")
    (folder / "values.json").write_bytes(encode(suites))


if __name__ == "__main__":
    import sys

    for part in range(1, 4):
        (Path(sys.argv[1]) / f"part-{part}.parquet").write_bytes(file(part, True))
