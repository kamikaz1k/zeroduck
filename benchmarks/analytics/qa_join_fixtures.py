"""Full-file DuckDB oracle for the local two-inventory reader. Test data only."""

from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path
from random import Random

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from qa_cases import Q12
from qa_oracle import reference
from qa_publish import publish
from r2_pages import encode

KEYS = [None, -(2**63), 2**63 - 1, 1, 2, 0, -1, 2**20 + 1, 2**32, -(2**32), 42, -19, 1]
MODES = ["MAIL", "SHIP", "TRUCK", "Aa", "BB", "", None]
PRIORITIES = ["1-URGENT", "2-HIGH", "5-LOW", None, "", 'a,"β"\nquoted label', "雪"]
ON = " from lineitem inner join orders on l_orderkey = o_orderkey"
COMMA = " from orders,lineitem where o_orderkey=l_orderkey"


def tables(folder):
    """Repeated, missing, NULL, extreme and colliding keys, including cross-file matches."""
    rng = Random(12713)
    base = date(1994, 1, 1)
    fields = {
        "lineitem": [
            ("l_orderkey", pa.int64()),
            ("l_shipmode", pa.string()),
            ("qty", pa.int32()),
            ("l_shipdate", pa.date32()),
            ("l_commitdate", pa.date32()),
            ("l_receiptdate", pa.date32()),
            ("item", pa.int64()),
            ("l_small", pa.int32()),
            ("unused", pa.string()),
        ],
        "orders": [
            ("o_orderkey", pa.int64()),
            ("o_orderpriority", pa.string()),
            ("o_price", pa.decimal128(11, 2)),
            ("o_date", pa.date32()),
            ("units", pa.int32()),
            ("o_small", pa.int32()),
            ("memo", pa.string()),
        ],
    }
    paths = {}
    for table, cols in fields.items():
        paths[table] = []
        for part in range(3):
            rows = []
            for i in range(35 if table == "lineitem" else 18):
                j = 35 * part + i
                k = KEYS[i] if i < len(KEYS) else rng.choice(KEYS)
                small = None if i % 9 == 0 else rng.choice([-(2**31), 1, -1, 2**31 - 1])
                day = base + timedelta(days=rng.randrange(-14, 380))
                if table == "lineitem":
                    rows.append(
                        (
                            33 if i == 14 else k,
                            MODES[(part + i // 5) % len(MODES)],
                            None if i % 11 == 0 else j - 24,
                            day,
                            day + timedelta(days=i % 3),
                            day + timedelta(days=3) if i % 13 else None,
                            j,
                            small,
                            "ignore" * 40,
                        )
                    )
                else:
                    rows.append(
                        (
                            71 if i == 14 else k,
                            PRIORITIES[(i + part) % len(PRIORITIES)],
                            Decimal(j - 41).scaleb(-2) if j % 4 else None,
                            day if i % 7 else None,
                            None if i % 5 == 0 else i - 6,
                            small,
                            "unselected" * 50,
                        )
                    )
            values = pa.Table.from_arrays(
                [pa.array(a, t) for a, (_, t) in zip(zip(*rows), cols, strict=True)],
                schema=pa.schema(cols),
            )
            path = folder / f"{table}-{part}.parquet"
            pq.write_table(
                values,
                path,
                row_group_size=5,
                use_dictionary=bool(part % 2),
                compression=("snappy", "none", "zstd")[part],
                store_schema=False,
            )
            paths[table].append(path)
    return paths


def statements():
    yield Q12
    yield Q12.replace("'MAIL', 'SHIP'", "'TRUCK', 'BB', 'TRUCK'")
    yield "select count(*)" + ON
    yield "select count(*)" + COMMA
    yield "select count(*)" + COMMA + " and (qty < 1 or units >= 0)"
    yield "select count(*)" + ON + " where qty < 1 or units >= 0"
    yield "select item,l_orderkey,o_orderkey,o_orderpriority" + ON
    yield "select o_price,o_date,units,o_orderpriority" + ON
    yield "select count(*), count(o_price), sum(o_price * qty), avg(o_price)" + ON
    yield (
        "select l_shipmode,count(*),sum(units),sum(qty*units)"
        + ON
        + " group by 1 order by 1"
    )
    yield "select l_orderkey,count(*),min(o_date),max(o_price)" + COMMA + " group by 1"
    yield (
        "select o_orderpriority,sum(qty),count(*)"
        + ON
        + " group by 1 order by 3 desc,1 limit 4"
    )
    yield "select count(*),sum(units)" + ON + " where l_shipmode='absent'"
    yield "select count(*),sum(o_price)" + ON + " where l_orderkey=33"
    yield "select count(*)" + ON + " where l_orderkey is null or o_orderkey is null"
    yield "select count(*)" + ON + " where qty=units or l_shipdate<o_date"
    yield "select sum(case when units>1 then qty else 1 end)" + ON
    yield "select count(*) from orders join lineitem on o_orderkey=l_small"
    yield "select count(*) from orders,lineitem where l_orderkey=o_small"
    yield "select count(*) from orders join lineitem on o_small=l_small"
    yield "select o_orderpriority,l_shipmode,count(*)" + ON + " group by 1,2 order by 1,2"
    for mode in MODES[:-1]:
        yield "select count(*),sum(qty)" + ON + f" where l_shipmode='{mode}'"
        yield (
            "select count(*),sum(units)"
            + COMMA
            + f" and l_shipmode='{mode}' and (o_price is null or units<=2)"
        )
    # Fixed-seed changes to filters, projection, key direction and NULL handling.
    rng = Random(541177)
    for _ in range(28):
        table = rng.choice(
            [ON, COMMA, " from orders join lineitem on o_orderkey=l_orderkey"]
        )
        where = " and " if table == COMMA else " where "
        price = rng.randrange(30)
        n = rng.randrange(-24, 30)
        condition = rng.choice(
            [
                f"qty < {n}",
                f"units >= {n}",
                f"o_price <= .{price:02d}",
                f"qty between {n} and {n + 16}",
                f"o_price >= -.{price:02d}",
            ]
        )
        mode = rng.choice(MODES[:-1])
        yield (
            "select count(*),sum(units*qty),sum(o_price),count(o_orderpriority)"
            + table
            + where
            + f"l_shipmode = '{mode}' and ({condition} or units is null)"
        )


def prepare(folder, lake, codes):
    files = tables(folder)
    data = {}
    with duckdb.connect(config={"threads": 1, "memory_limit": "128MiB"}) as db:
        for name, paths in files.items():
            db.read_parquet([str(p) for p in paths]).create_view(name)
            data[name], _ = publish(
                lake,
                paths,
                name,
                2,
                codes,
                folder=folder,
                page_cap=3,
                fan=3,
                force={(1, 6)} if name == "lineitem" else set(),
            )
            (folder / f"{name}.json").write_bytes(encode(data[name]))
        data["cases"] = [reference(db, s) for s in dict.fromkeys(statements())]
    (folder / "joins.json").write_bytes(encode(data))


if __name__ == "__main__":
    import sys

    tables(Path(sys.argv[1]))
