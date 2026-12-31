"""Deterministic flat Parquet controls. PyArrow and DuckDB are test-only."""

from __future__ import annotations

import io
import json
import random
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from qa_layout import describe
from test_bind import SALES


def sales_file(file, size=127, groups=3, *, seed=90131, clustered=False, skew=False):
    """Every four-file cycle includes plain and mixed pages with both codecs."""
    rng = random.Random(seed + file)
    regions = ["US", "UK", "EU", "南", "Aa", "BB", "O'K", "", None]
    categories = ["red", "green", "blue", 'x"y', "a,b", "", "南", None, "a\nb"]
    site = []
    category = []
    revenue = []
    quantity = []
    account = []
    extra = []
    price = []
    rid = []
    nulls = []
    for i in range(size * groups):
        record = file * size * groups + i
        g = i // size
        if clustered:
            clusters = [
                ["US", "UK", "EU", None],
                ["FR", "南", "DE"],
                ["AZ", "DE"],
                ["CA", "FR"],
                ["AU", "NZ", None],
                ["JP", "南"],
                ["IN", "ID", "IT"],
                ["Aa", "BB", ""],
            ]
            place = rng.choice(clusters[g % len(clusters)])
        else:
            place = rng.choice(regions)
        site.append(place)
        category.append("hot" if skew and rng.randrange(10) else rng.choice(categories))
        revenue.append(
            None if i % 23 == 0 or g == 1 and not clustered else rng.randrange(-300, 980)
        )
        quantity.append(None if record % 17 == 0 else rng.randrange(-50, 590))
        account.append(
            None
            if record % 29 == 0
            else (1 if skew and rng.randrange(4) else rng.randrange(-80, 3600))
        )
        extra.append(
            None
            if i % 13 == 0
            else rng.choice(["k/alpha", "k/beta", "a\x00b", "a,b", "café", 'a"b', ""])
        )
        price.append(
            None if record % 11 == 0 else ((-1 if record % 3 == 0 else 1) * ((1 << 61) + record))
        )
        rid.append(record)
        nulls.append(None)
    fields = [
        ("region", pa.string()),
        ("product_category", pa.string()),
        ("revenue", pa.int32()),
        ("quantity", pa.int64()),
        ("account", pa.int32()),
        ("extra", pa.string()),
        ("price", pa.int64()),
        ("row_id", pa.int64()),
        ("unpriced", pa.int32()),
    ]
    fields = [pa.field(k, t, nullable=k != "row_id") for k, t in fields]
    table = pa.Table.from_arrays(
        [
            pa.array(x, field.type)
            for field, x in zip(
                fields,
                (site, category, revenue, quantity, account, extra, price, rid, nulls),
                strict=True,
            )
        ],
        schema=pa.schema(fields),
    )
    buf = io.BytesIO()
    pq.write_table(
        table,
        buf,
        row_group_size=size,
        compression=("snappy" if file % 4 < 2 else "NONE"),
        use_dictionary=(file % 2 == 0),
        store_schema=False,
        data_page_version="1.0",
        data_page_size=2048 if clustered else 220,
        write_batch_size=64,
        dictionary_pagesize_limit=8192 if clustered else 192,
    )
    return buf.getvalue()


Q1 = """select region, product_category, count(*), count(quantity), sum(revenue),
 sum(quantity*revenue), min(quantity), max(quantity), avg(quantity), avg(revenue)
 from sales group by 1,2"""
GROUPED = (
    "select region, count(*) as n, sum(revenue) as total, avg(quantity) as meanval from sales "
)


def statements():
    yield SALES.replace("DESC LIMIT", "DESC,1,2 LIMIT")
    yield Q1
    yield Q1 + " having sum(revenue)>500 order by sum(revenue) desc,1,2 limit 15"
    yield Q1 + " order by avg(quantity),1,2 limit 9"
    yield "select count(*), count(unpriced), sum(price), min(price), max(price), avg(price) from sales"
    yield "select unpriced, count(*), sum(unpriced), avg(unpriced), min(unpriced) from sales group by 1"
    yield "select count(*), sum(revenue), avg(quantity),max(quantity) from sales where revenue>1000000"
    yield "select region, count(*) from sales where region='not-present' group by region"
    yield "select row_id, region, product_category, revenue-10 from sales order by 1 limit 7"
    yield "select row_id, quantity*revenue, revenue+2, price from sales order by row_id desc limit 10"
    yield "select region, sum(revenue*quantity) as cost from sales group by 1 order by cost desc,1 limit 5"
    yield "select account, count(*),sum(revenue),avg(quantity) from sales group by 1 order by 2 desc,1 limit 25"
    yield "select region, count(*) from sales group by region order by region desc limit 15"
    yield "select count(*) from sales"
    yield "select region, count(*) from sales where region is null group by region"
    yield "select region, sum(revenue) from sales group by region having sum(revenue)>0"
    yield "select revenue+10, min(account),max(quantity) from sales group by revenue+10"
    yield "select region, product_category from sales where revenue=799"
    yield GROUPED + "group by 1 having meanval > 260 order by meanval desc,1 limit 10"
    # At most 381 rows per worker, 1524 across the four files. Discarding
    # local groups before the global HAVING would lose this entire result.
    yield "select unpriced,count(*),avg(quantity) from sales group by 1 having count(*)>400"
    yield (
        "select region, product_category,extra,unpriced, count(*),sum(price),avg(price) "
        "from sales group by 1,2,3,4 order by 6 desc,1,2,3,4 limit 21"
    )
    yield "select count(*),sum(revenue),avg(quantity) from sales where unpriced=-9 having count(*)=0"
    yield (
        "select region, min(price),max(price),avg(price) from sales "
        "group by 1 having avg(price)<0 order by 4,1 limit 9"
    )
    yield "select region,count(*),avg(unpriced) from sales group by 1 having avg(unpriced)>=0"
    yield "select count(unpriced),sum(unpriced),avg(unpriced) from sales where region='missing'"
    yield (
        "select account,quantity, count(*),min(price),max(price),sum(price),avg(price) "
        "from sales group by 1,2 order by 6,1,2 limit 16"
    )
    yield "select region,product_category,count(*) from sales group by 1,2 order by 3 desc,1,2 limit 4096"
    for pred in [
        "revenue < -55",
        "revenue <= 0",
        "revenue != +5",
        "revenue > 5",
        "revenue = 5",
        "revenue >= 5",
        "revenue between -3 and 20",
        "region is null",
        "region is not null",
        "region = 'US'",
        "region in ('UK','US','US')",
        "region >= 'O''K'",
        "contains(region,'K')",
        "starts_with(region,'O')",
        "starts_with(region,'')",
        "contains(extra,'b') and extra!='a,b'",
        "region = 'UK' and revenue >= 3 or region is null and quantity < -10",
        "revenue > 100 or revenue < -5",
        "quantity in (-5,0,5) and contains(region,'U') and revenue is not null",
        "region='BB'",
        "extra between 'a' and 'd'",
        "starts_with(extra,'k/') and contains(extra,'et')",
        "region < 'UK' or region > 'UK'",
        "row_id in (0,1,2) and region is not null",
        "account=-1 and unpriced is null",
        "quantity is not null or unpriced is not null",
        "extra = ''",
        "extra <> ''",
    ]:
        yield GROUPED + "where " + pred + " group by 1"

    rng = random.Random(813004)
    for _ in range(24):
        regions = [
            rng.choice(("UK", "US", "南", "Aa", "BB", "O''K", "", "missing")) for _ in range(3)
        ]
        cmp = rng.choice(("=", "!=", ">", ">=", "<", "<="))
        sign = rng.choice(("+", "-", "*"))
        a, b = sorted(rng.sample(range(-500, 900), 2))
        pred = "region in ('" + "','".join(regions) + "')"
        pred += f" AND revenue BETWEEN {a} AND {b}"
        if rng.getrandbits(1):
            pred += f" OR region is null AND quantity {cmp} {a}"
        yield (
            f"select region, count(*),sum(quantity{sign}revenue),avg(price),min(account),"
            f"max(price) from sales where {pred} group by 1 "
            f"having sum(quantity{sign}revenue) {cmp} {a} order by 3 desc,1 limit 8"
        )


def prepare(path):
    import duckdb

    path.mkdir(parents=True, exist_ok=True)
    files = []
    for i in range(4):
        raw = sales_file(i, skew=True)
        fields, _, groups = describe(raw, "sales", 1)
        name = f"part-{i}.parquet"
        (path / name).write_bytes(raw)
        files.append({"name": name, "groups": groups})
    db = duckdb.connect(config={"threads": 1, "memory_limit": "128MiB"})
    db.read_parquet([str(path / f["name"]) for f in files]).create_view("sales")
    tests = []
    for sql in statements():
        q = db.execute(sql)
        tests.append(
            {"sql": sql, "types": [str(f[1]) for f in q.description], "rows": q.fetchall()}
        )
    db.close()
    (path / "tests.json").write_text(
        json.dumps({"fields": fields, "files": files, "cases": tests}, separators=(",", ":"))
    )
    print(f"{len(tests)} original DuckDB statements over four physical Parquet files")


if __name__ == "__main__":
    prepare(Path(sys.argv[1]))
