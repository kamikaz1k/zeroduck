"""Repeated-prefix and long-list controls, with and without dictionary encoding."""
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq

out=Path('.build/real/stress')
out.mkdir(exist_ok=True)
for i in range(8):
    # Same match counts, physical lengths, nulls and key cardinality.
    for shape in ('shared','varied'):
        stem='a'*64 if shape=='shared' else 'z'*48+'a'*16
        words=[stem+('b' if j==0 else 'c')+str(j).zfill(4) for j in range(256)]
        t=pa.table({'s':[None if j%101==0 else words[(j+17*i)%256] for j in range(65536)],
                    'v':pa.array(range(65536),type=pa.int32())})
        for enc in ('plain','dict'):
            pq.write_table(t,out/f'{shape}-{enc}-{i}.parquet',use_dictionary=enc=='dict',
                           compression='snappy',row_group_size=32768)
