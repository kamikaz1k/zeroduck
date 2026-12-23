"""Physically matched PLAIN control files, with and without adjacent reuse."""
import random
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

out=Path('.build/real/reuse')
out.mkdir(parents=True,exist_ok=True)
for shard in range(8):
    # Every non-null measure has the same low word, defeating tag rejection.
    # Full 64-bit comparison must still distinguish these signed values.
    ids=range(shard*65536-262144,(shard+1)*65536-262144)
    data=pa.table({
        'k':pa.array([1 if j%13<8 else 2 if j%13<12 else 3 for j in ids],type=pa.int32()),
        'u':pa.array([None if j%59==1 else j<<32 for j in ids],type=pa.int64())})
    order=[j//8 for j in range(len(ids)*8)]
    for kind in ('runs','shuffled'):
        if kind=='shuffled': random.Random(193+shard).shuffle(order)
        pq.write_table(data.take(pa.array(order)),out/f'{kind}-{shard}.parquet',
                       compression='NONE',use_dictionary=False,row_group_size=65536)
