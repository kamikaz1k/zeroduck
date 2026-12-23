"""Project the six report columns without filtering or changing row-group boundaries."""
from pathlib import Path
import pyarrow.parquet as pq
import hashlib

root=Path('.build/real')
out=Path('.build/runtime-bin/projected')
out.mkdir(exist_ok=True,parents=True)
cols=['CounterID','EventDate','DontCountHits','IsRefresh','URL','Title']
for i in range(100):
    src=pq.ParquetFile(root/'hits'/f'{i}.parquet')
    assert src.metadata.num_rows==(1_000_000 if i<99 else 997_497)
    target=out/f'{i}.parquet'
    with pq.ParquetWriter(target,src.schema_arrow.empty_table().select(cols).schema,
                          compression='snappy',data_page_version='1.0') as dst:
        for j in range(src.num_row_groups):
            group=src.read_row_group(j,columns=cols).select(cols)
            dst.write_table(group,row_group_size=len(group))
    check=pq.ParquetFile(target)
    assert check.metadata.num_row_groups==src.num_row_groups
    for j in range(src.num_row_groups):
        assert check.read_row_group(j).equals(src.read_row_group(j,columns=cols).select(cols))
    print(hashlib.sha256(target.read_bytes()).hexdigest(),' projected/'+target.name,flush=True)
