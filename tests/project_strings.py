"""Build two byte-identical logical projections, preserving each row group."""
from pathlib import Path
from time import perf_counter
import pyarrow as pa
import pyarrow.parquet as pq

root = Path('.build/real')
cols = ['URL', 'Title', 'ResolutionWidth', 'MobilePhoneModel']
for codec in ['snappy','none']:
    dest = root / ('projected-' + codec)
    dest.mkdir(exist_ok=True)
    total = source = 0
    elapsed = 0.
    for i in range(8):
        start = perf_counter()
        src = pq.ParquetFile(root/'hits'/f'{i}.parquet')
        path = dest/f'{i}.parquet'
        schema = src.schema_arrow
        with pq.ParquetWriter(path, pa.schema([schema.field(c) for c in cols]),
                              compression=codec, use_dictionary=True,
                              dictionary_pagesize_limit=1<<20, data_page_size=1<<20) as writer:
            for j in range(src.num_row_groups):
                group = src.read_row_group(j,columns=cols)
                writer.write_table(group,row_group_size=len(group))
        elapsed += perf_counter()-start
        projected = pq.ParquetFile(path)
        assert projected.num_row_groups == src.num_row_groups
        for j in range(src.num_row_groups):
            assert projected.read_row_group(j).equals(src.read_row_group(j,columns=cols))
            rg = src.metadata.row_group(j)
            source += sum(rg.column(k).total_compressed_size for k in range(rg.num_columns)
                          if rg.column(k).path_in_schema in cols)
        total += path.stat().st_size
    print(codec, 'seconds', round(elapsed,3), 'bytes', total, 'source chunks',source, flush=True)
