"""Hold physical input bytes and shard sizes fixed. Bias the winner to break ties."""
from pathlib import Path
import random
import pyarrow as pa
import pyarrow.parquet as pq
out=Path('.build/real/skew')
out.mkdir(exist_ok=True)
for i in range(8):
    rng=random.Random(i)
    for name,hot in [('spread',0),('hot',90)]:
        a=rng.choices(range(1,4096),k=1000000)
        if hot: a=[0 if rng.random()<.90 else x for x in a]
        else: a[:10000]=[0]*10000
        for shared in (True,False):
            # Offset keys by worker, keep the global top unique with a small bias.
            b=a.copy()
            if not shared:
                if i: b[:10000]=[j%4095+1 for j in range(10000)]
                b=[x+4096*i for x in b]
            keys=pa.array([f'{j:08d}' for j in range(32768)])
            t=pa.table({'k':keys.take(b)})
            pq.write_table(t,out/f'{name}-{int(shared)}-{i}.parquet',compression='NONE',
                           use_dictionary=False,row_group_size=100000,data_page_version='1.0')
