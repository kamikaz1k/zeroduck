"""Create two synthetic Parquet samples. Never used for timings."""
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def write_shard(label, start):
    # Match the column names, physical types and order of orders.parquet.
    ids = range(start, start + 50_000)
    columns = {
        "amount": pa.array((None if i % 17 == 0 else i % 201 - 100 for i in ids), pa.int64()),
        "region": pa.array((("CA", "US", "GB", "IN", "JP")[i % 5] for i in ids), pa.string()),
        "customer_id": pa.array((None if i % 41 == 0 else i for i in ids), pa.int32()),
    }
    pq.write_table(pa.table(columns), Path(__file__).with_name(f"orders-{label}.parquet"),
                   row_group_size=10_000, compression="SNAPPY", use_dictionary=["region", "amount"],
                   data_page_version="1.0")


if __name__ == "__main__":
    write_shard("a", 0)
    write_shard("b", 50_000)
