"""Create local analytical pins and independent full-file DuckDB answers."""

from __future__ import annotations

import io
import sys
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from qa_codes import producer
from qa_fixtures import prepare, sales_file
from qa_join_fixtures import prepare as prepare_joins
from qa_publish import publish
from qa_value_fixtures import prepare as prepare_values
from r2_pages import Local, encode

QUERIES = [
    "select count(*) from sales where region in ('US','UK','US')",
    "select region, count(*), sum(revenue) from sales where region='Aa' group by 1",
    "select count(*), sum(revenue) from sales where region='does not exist'",
    "select count(*) from sales where region='UK' or region is null",
    "select count(*) from sales where region = 'US' and region = 'UK'",
    (
        "select account, count(*), sum(revenue), avg(price) from sales "
        "where region in ('UK','US','IN') and starts_with(extra,'k/') group by 1 "
        "having sum(revenue) > 10 order by 2 desc,1 limit 12"
    ),
    (
        "select price, count(*) from sales where price in (2305843009213693953, -2305843009213693954) "
        "group by 1"
    ),
    (
        "select region, sum(quantity * revenue) from sales where "
        "account in (-1,0,1,19) and contains(extra,'a') group by region"
    ),
    "select count(*) from sales where unpriced is null",
    "select count(*) from sales where unpriced=0",
]


def pins(folder, root):
    prepare(folder)
    lake = Local(folder / "objects")
    extras = []
    with producer(root) as codes:

        def ticket(table, field=1, **kwargs):
            pin, _ = publish(lake, table, "sales", field, codes, folder=folder, **kwargs)
            return pin

        tiny = sorted(folder.glob("part-*.parquet"))
        primary = ticket(tiny, force={(2, 1)}, page_cap=3, fan=3)
        (folder / "pin.json").write_bytes(encode(primary))

        files = []
        for i in range(3):
            path = folder / f"cluster-{i}.parquet"
            path.write_bytes(sales_file(i, 129, 8, clustered=True))
            files.append(path)
        db = duckdb.connect(config={"threads": 1, "memory_limit": "128MiB"})
        db.read_parquet([str(p) for p in files]).create_view("sales")
        for sql in QUERIES:
            cursor = db.execute(sql)
            extras.append(
                {
                    "sql": sql,
                    "types": [str(c[1]) for c in cursor.description],
                    "rows": cursor.fetchall(),
                }
            )
        db.close()
        bundle = {
            "cases": extras,
            "clean": ticket(files, page_cap=2, fan=3),
            "forced": ticket(files, force={(0, 4)}),
            "number": ticket(files, 5),
            "wide": ticket(files, 7),
            "unknown": ticket(files, max_keys=1),
            "nulls": ticket(files, 9),
        }
        # Reach group 63 and cross 64 KiB spill blocks. Repeated primary
        # keys span the two files, with different NULLs and signed measures.
        large = []
        for i in (0, 1):
            # The 16-group task cap gives 4864 distinct keys at 224
            # bytes each. One partial exceeds 1 MiB even after splitting.
            group_rows = 304
            count = 64 * group_rows
            values = pa.table(
                {
                    "bucket": pa.array([n // group_rows for n in range(count)], pa.int32()),
                    "key_id": pa.array(range(count), pa.int64()),
                    "value": pa.array(
                        [
                            None if (n + i) % 17 == 0 else (i + 1) * (n - 1000)
                            for n in range(count)
                        ],
                        pa.int64(),
                    ),
                }
            )
            stream = io.BytesIO()
            pq.write_table(
                values,
                stream,
                row_group_size=group_rows,
                compression="snappy",
                use_dictionary=bool(i),
                store_schema=False,
            )
            raw = stream.getvalue()
            large.append(raw)
            (folder / f"refill-{i}.parquet").write_bytes(raw)
        with duckdb.connect(config={"threads": 1, "memory_limit": "128MiB"}) as db:
            db.read_parquet([str(folder / f"refill-{i}.parquet") for i in (0, 1)]).create_view(
                "sales"
            )
            cases = []
            for sql in (
                (
                    "select key_id,count(*),sum(value),avg(value),min(value),max(value) from sales "
                    "group by 1 having count(*)=2"
                ),
                (
                    "select bucket,key_id,count(value),avg(value) from sales group by 1,2 "
                    "order by 4 desc,1,2 limit 4096"
                ),
                "select bucket,sum(value) from sales where bucket in (1,63,1) group by 1",
            ):
                cursor = db.execute(sql)
                cases.append(
                    {
                        "sql": sql,
                        "types": [str(c[1]) for c in cursor.description],
                        "rows": cursor.fetchall(),
                    }
                )
        bundle.update(refill=ticket(large), refill_cases=cases)
        (folder / "pins.json").write_bytes(encode(bundle))
        prepare_values(folder, lake, codes)
        prepare_joins(folder, lake, codes)

        def broken(header, sql, frame):
            result = codes(header, sql, frame)
            return result[:-4] + b"\x01\x00\xff\xff"

        try:
            publish(lake, tiny, "sales", 1, broken, folder=folder)
        except ValueError as exc:
            assert "witness" in str(exc), exc
        else:
            raise AssertionError("damaged posting accepted")
    print("eight verified pins, rejected an incorrect native posting")


if __name__ == "__main__":
    pins(Path(sys.argv[1]), Path(sys.argv[2]))
