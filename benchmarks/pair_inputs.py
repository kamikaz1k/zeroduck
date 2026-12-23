"""Independent controls for grouped DISTINCT and composite frequency."""
from pathlib import Path
import random
import pyarrow as pa
import pyarrow.parquet as pq

out=Path('.build/vm-input/holdout/fanout')
out.mkdir(parents=True,exist_ok=True)
extremes=[None,0,-1,1,-2**63,2**63-1,-2**32,2**32,2**62,-2**62]
# A nearly deterministic dependency, high fanout, a hot key and a selective
# predicate. Vary the layout and physical order across shards of the same table.
for layout in ('one','wide','hot','sparse'):
    for shard in range(8):
        rows=[]
        for j in range(131072):
            r=131072*shard+j
            if layout in ('one','sparse'):
                group=(r*157)%256003
                v=(group-128000)<<32
            elif layout=='wide':
                group=(r*101)%37
                v=None if j%89==0 else ((r%262139)-131069)<<32
            else:
                group=0 if j%5 else 1+r%233
                v=0 if not group else (-group if r%7 else None)
            key=b'key/'+group.to_bytes(4,'big')
            if layout=='sparse' and j%97: key=b''
            if j%103==0: key=None
            rows.append((key,v,None if j%47==0 else r))
        # Define a unique cutoff. Each of these groups has a different
        # cardinality and frequency. On 'wide' the top pairs share one key.
        for i,n in enumerate(extremes):
            key=b'lead\0'+bytes([0 if layout=='wide' else i])
            rows.extend((key,n,-(i+1)*1000-k) for k in range(140+19*i))
        random.Random(5003+shard).shuffle(rows)
        table=pa.table(dict(zip(('s','n','u'),zip(*rows))))
        pq.write_table(table,out/f'{layout}-{shard}.parquet',
                       use_dictionary=bool(shard&1),compression='snappy' if shard&2 else 'none',
                       data_page_version='2.0' if shard&4 else '1.0',row_group_size=32767+shard,
                       write_page_checksum=True,write_batch_size=513,data_page_size=16384)

# Damage only a checked byte in the final group of each target column.
# These copies stay out of the measured globs.
src=out/'hot-3.parquet'
meta=pq.ParquetFile(src).metadata
for i,name in enumerate(('s','n','u')):
    chunk=meta.row_group(meta.num_row_groups-1).column(i)
    data=bytearray(src.read_bytes())
    start=chunk.dictionary_page_offset if chunk.has_dictionary_page else chunk.data_page_offset
    data[start+chunk.total_compressed_size-1]^=1
    (out/f'bad-{name}.parquet').write_bytes(data)
