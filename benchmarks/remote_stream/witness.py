"""Build an empty schema witness. Neither pin admission nor a missing page can use it as data."""

from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

OUT = Path(".build/vm-input/remote")
schema = pa.schema(
    [
        pa.field(name, pa.int32(), metadata={"PARQUET:field_id": str(i)})
        for i, name in enumerate(("cell_id", "feature_id", "value_count"), 1)
    ]
)
OUT.mkdir(parents=True, exist_ok=True)
for size, name in [(0, "empty"), (1, "schema")]:
    pq.write_table(
        pa.table([[1] * size] * 3, schema=schema),
        OUT / (name + ".parquet"),
        compression="snappy",
        use_dictionary=False,
        store_schema=False,
    )
