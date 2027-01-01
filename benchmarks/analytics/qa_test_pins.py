"""Create local analytical pins and independent full-file DuckDB answers."""

from __future__ import annotations

import io
import sys
from pathlib import Path
from unittest.mock import patch

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from qa_codes import producer
from qa_boundaries import checked_frame, dimension, labels, separated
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
            "checked_frame": ticket([checked_frame()]),
        }
        # A good index on column one must not authorize a corrupt column two.
        try:
            ticket([checked_frame(corrupt=True)])
        except OSError as exc:
            assert "checksum" in str(exc).lower(), exc
        else:
            raise AssertionError("published a damaged Zstandard frame")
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
        # Two independent tasks each exceed the old one-message limit,
        # sharing every group even though their physical row order differs.
        dense = []
        for ids in (range(43691), reversed(range(43691))):
            raw = io.BytesIO()
            pq.write_table(pa.table({"id": pa.array(ids, type=pa.int32())}), raw,
                           compression="NONE", use_dictionary=False)
            dense.append(raw.getvalue())
        bundle.update(streamed=ticket(dense, max_keys=16))
        texts = []
        for encoded in (False, True):
            entries = labels()
            if encoded:
                entries.reverse()
            entries *= 6
            stream = io.BytesIO()
            pq.write_table(pa.table({"id": range(len(entries)), "s": entries}), stream,
                           compression="snappy", use_dictionary=encoded)
            texts.append(stream.getvalue())
        bundle["labels"] = ticket(texts)
        # A skewed pair crosses a batch boundary inside a label on only
        # one worker. The short key is also present on that worker.
        tail = io.BytesIO()
        pq.write_table(pa.table({"id": [7], "s": [labels()[0]]}), tail, compression="none")
        bundle["uneven"] = ticket([texts[0], tail.getvalue()])
        stream = io.BytesIO()
        names = ["a" * 1021] * 8191 + ["a" * 1022]
        pq.write_table(pa.table({"id": [1] * len(names), "s": names}), stream)
        (folder / "answer.json").write_bytes(encode(ticket([stream.getvalue()])))
        # Reduce the physical thresholds only for this tiny regression.
        # The independent capacity study also uses unmodified real limits.
        stream = io.BytesIO()
        pq.write_table(pa.table({"id": range(129)}), stream, row_group_size=1)
        with patch("qa_publish.DATA_CAP", 4096):
            bundle["segments"] = ticket([stream.getvalue()], force={(0, 64)})
        stream = io.BytesIO()
        pq.write_table(pa.table({"id": range(33), "loc": ["w", None, "x"] * 11}), stream,
                       row_group_size=32, use_dictionary=False, compression="none")
        with patch("qa_layout.GROUP_CAP", 384):
            bundle["mixed"] = ticket([stream.getvalue()], force={(0, 0)})
        lookup = io.BytesIO()
        pq.write_table(pa.table({"fk": pa.array(range(43691), type=pa.int32())}), lookup)
        bundle["lookup"] = publish(lake, [lookup.getvalue()], "keys", 1, codes, folder=folder,
                                   max_keys=16)[0]
        more = folder / "oversize.parquet"
        dimension(more, (64 << 20) + 1)
        bundle["oversize"] = publish(lake, [more], "d", 1, codes, folder=folder)[0]

        def data(values, **options):
            temp = io.BytesIO()
            pq.write_table(pa.table(values), temp, **options)
            return temp.getvalue()

        empty = data({"id": pa.array([], pa.int64())})
        bundle["empty"] = ticket([empty])
        bundle["some_empty"] = ticket([empty, data({"id": [1, 1, 2, None]}), empty])
        # Flush verified windows repeatedly, including bit 63, collisions,
        # NULLs and a routing key that reappears in later flushes.
        with patch("qa_publish.POSTING_WINDOW", 3):
            values = [x for j in range(64) for x in ("Aa", None, f"key{j}", "BB", "Aa")]
            bundle["windowed"] = ticket([data({"s": values}, row_group_size=5)])
        large_keys = data({"id": pa.array(range(131073), type=pa.int64())})
        bundle["exhausted"] = ticket([large_keys, data({"id": [1, -1, None]})], scratch_mib=1)
        # Long field names push the schema itself past 128 KiB.
        columns = {f"c{j}" if j in (5, 2047) else f"field{j:050}": [j, j + 1]
                   for j in range(2048)}
        bundle["paged"] = ticket([data(columns)], field=2048)
        # Even a narrow schema may overflow a discovery packet or a
        # catalog page. The verified index field sits on the last page.
        many = {f"z{i:04999}": [i, i + 1] for i in range(59)}
        bundle["long_names"] = ticket([data({**many, "id": [1, 2]})], field=60)
        bundle["large_cell"] = ticket([data(
            {"id": [3], "s": [b"a" * ((9 << 20) + 17)]},
            compression="NONE", use_dictionary=False, write_statistics=False)])
        bundle["large_text"] = ticket([data(
            {"id": [7], "s": ["a" * ((16 << 20) + 17) + "xyz"]},
            compression="NONE", use_dictionary=True, write_statistics=False)])
        bundle["nested"] = ticket([data(
            {"opaque": [[{"left": 3, "right": 4}], None, []],
             "id": [1, 2, 3], "tail": [7, 8, 9]})], field=2)
        table, sql = separated(205, 5)
        separated_file = pa.BufferOutputStream()
        pq.write_table(table, separated_file, row_group_size=1, use_dictionary=False,
                       compression="NONE", store_schema=False, write_statistics=False)
        bundle["grants"] = ticket([separated_file.getvalue().to_pybytes()])
        bundle["grant_case"] = dict(sql=sql.replace("FROM t", "FROM sales"), types=["HUGEINT"],
                                    rows=[[sum(sum(range(0, 410, 2)) + j * 205 for j in range(5))]])
        # 512 labels of 64 KiB each with repeated keys across physical
        # groups. Include the final spilled value again to check interning.
        items = [f"{i:03}" + "t" * (65536 - 3) for i in range(512)]
        items.extend([items[-1], items[-2]])
        bundle["backed"] = ticket([data({"id": [1] * len(items), "s": items},
                                      row_group_size=64, compression="snappy", use_dictionary=True)])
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
    print("Verified analytical pins, rejected an incorrect native posting")


if __name__ == "__main__":
    pins(Path(sys.argv[1]), Path(sys.argv[2]))
