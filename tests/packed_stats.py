"""Numeric filter and exact aggregate boundaries for all-present batches."""
from random import Random
import pyarrow as pa
import pyarrow.parquet as pq


def packed_stats(out,check):
    rng = Random(93474)
    limit = 1<<63
    words = [-limit,limit-1,-1,0,1,-(1<<32),(1<<32)-1,1<<32]
    # All 256 bit patterns. Vary the sign, mask alignment, nullability,
    # dictionary width and partial final batch. Use independent page sizes.
    for tail in range(8):
        name = f'carry-{tail}'
        count = 8192+tail
        gate = [(i//8 >> (i%8))&1 for i in range(count)]
        m = [rng.choice(words) if i%3 else rng.randrange(-limit,limit) for i in range(count)]
        first = [limit-1 if i%2 else limit-3 for i in range(count)]
        neg = [-limit if i%5 else -limit+1 for i in range(count)]
        mixed = [None if i>=4096 and i%17==0 else m[i] for i in range(count)]
        schema = pa.schema([pa.field('gate',pa.int32(),False),pa.field('v',pa.int64(),False),
                            pa.field('pos',pa.int64(),False),pa.field('neg',pa.int64(),False),
                            pa.field('mix',pa.int64(),True)])
        table = pa.Table.from_arrays([gate,m,first,neg,mixed],schema=schema)
        pq.write_table(table,out/(name+'.parquet'),row_group_size=4096+tail,
                       compression=['NONE','SNAPPY','ZSTD','SNAPPY'][tail%4],
                       use_dictionary=['gate','neg','pos'],write_batch_size=131,
                       data_page_version='2.0' if tail%2 else '1.0',data_page_size=4095)
        for mode in ('@','+@','^@'):
            names = ' '.join([name]*(1 if mode=='@' else 3))
            check(names,'gate','eq',1,'v',mode,'$=1')
            check(names,'gate','eq',0,'neg',mode,'$=0',prefix='--also pos')
            check(names,'gate','nn',0,'mix',mode,'true')
            check(names,'gate','eq',1,'mix',mode,'$=1 AND v<0',prefix='--and v lt 0')
