"""Write a deterministic overflow fixture and inspect the original row-group bounds."""
import csv
from itertools import product
from pathlib import Path
import random
import sys
import pyarrow as pa
import pyarrow.parquet as pq

# Each pair has the same effect on v32's running byte accumulator at
# its position. All variants must distinguish the bytes on a tag hit.
keys = [''.join(p)+'!' for p in product(('!!','.N','/o'),('!!','#c','$D'),('!!','"B','#c'))]
def accumulator(key):
    h = len(key)
    for b in key.encode():
        h = h*33 ^ b
    return h
assert len(set(keys)) == 27 and len(set(map(accumulator,keys))) == 1
for shard in range(8):
    rows = [key for i,key in enumerate(keys,1) for _ in range(i)] + [None,'']
    random.Random(41+shard).shuffle(rows)
    pq.write_table(pa.table({'k':rows}), f'.build/runtime-bin/probes-{shard}.parquet',
                   row_group_size=95, use_dictionary=bool(shard%2), compression='snappy')

out = csv.writer(sys.stdout,lineterminator='\n')
out.writerow(['file','row_group','rows','min_id','max_id','possible'])
paths = sorted(Path('.build/real/hits').glob('*.parquet'))
assert len(paths)==100
total = 0
for path in paths:
    parquet = pq.ParquetFile(path)
    column = parquet.schema.names.index('CounterID')
    for i in range(parquet.num_row_groups):
        g = parquet.metadata.row_group(i)
        stats = g.column(column).statistics
        assert stats.has_min_max
        total += g.num_rows
        out.writerow([path.name,i,g.num_rows,stats.min,stats.max,int(stats.min<=62<=stats.max)])
assert total==99_997_497
