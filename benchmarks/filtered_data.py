"""Matched-width PLAIN and dictionary inputs for independent masked byte grouping."""
from pathlib import Path
import random
import pyarrow as pa
import pyarrow.parquet as pq

out=Path('.build/real/filtered')
out.mkdir(exist_ok=True,parents=True)
n=500_000
keys=pa.array([f'key-{i:08d}' for i in range(500_000)])
for shard in range(8):
    rng=random.Random(10465+shard)
    gate=pa.array(rng.choices(range(100),k=n),type=pa.int32())
    draws=rng.choices(range(len(keys)-1),k=n)
    tagged=[rng.random() for _ in range(n)]
    for name,cardinality,skew,encoded in [
        ('hot',1024,.9,False),('spread',1024,.01,False),
        ('dict',1024,.01,True),('many',500_000,.01,False)]:
        k=keys.take([0 if t<skew else 1+d%(cardinality-1) for d,t in zip(draws,tagged)])
        pq.write_table(pa.table({'gate':gate,'k':k}),out/f'{name}-{shard}.parquet',
                       row_group_size=125_000,compression='NONE',use_dictionary=['k'] if encoded else [])
