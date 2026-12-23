"""Identical nullable keys with common prefixes in two physical orders."""
from pathlib import Path
import random
import pyarrow as pa
import pyarrow.parquet as pq

folder=Path('.build/real/byte-reuse')
folder.mkdir(exist_ok=True)
for shard in range(8):
    keys=[None if i%59==0 else f'/articles/{i+shard*32768:08d}'.encode() for i in range(32768)]
    data=pa.table({'s':keys})
    order=[i//8 for i in range(len(keys)*8)]
    for name in ('runs','shuffle'):
        if name=='shuffle':
            random.Random(7919+shard).shuffle(order)
        pq.write_table(data.take(pa.array(order)),folder/f'{name}-{shard}.parquet',
                       use_dictionary=False,compression='NONE',row_group_size=65536)
