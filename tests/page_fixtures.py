"""Deterministic page boundaries, worker skew and checked failure paths."""
from pathlib import Path
from random import Random
import pyarrow as pa
import pyarrow.parquet as pq
from mixed_pages import move_ids

out = Path('.build/runtime-bin/page-fixtures')
out.mkdir(parents=True,exist_ok=True)
rng = Random(99173)
pool = [b'',None,b'\0',b'\xff',b'k'*32,b'k'*64] + [
    rng.randbytes(19+(i%9)*8) for i in range(4096)]
schema = pa.schema([('gate',pa.int32()),('k',pa.binary()),('n',pa.int32())])

def write(name, rows, gate, k, dictionary, *, version='1.0', crc=False, limit=65536, order=False):
    t = pa.table({'gate':gate,'k':k,'n':[None if i%17==0 else i%5 for i in range(rows)]},schema=schema)
    if order:
        t=t.select(['n','k','gate'])
    target=out/f'{name}.parquet'
    pq.write_table(t,target,row_group_size=rows,data_page_size=32768,
                   data_page_version=version,compression='SNAPPY',
                   write_batch_size=127,use_dictionary=['k'] if dictionary else [],
                   dictionary_pagesize_limit=limit,write_page_checksum=crc)
    c = pq.ParquetFile(target).metadata.row_group(0).column(1)
    print(name,rows,c.encodings,c.total_compressed_size)

n = 126991
values = [rng.choice(pool) if i%19 else None for i in range(n)]
gate = [None if i%47==0 else int(i>=17003 and i%21!=0 and not 50011<=i<70221) for i in range(n)]
write('emptygate',9,[0]*9,pool[:9],False)
write('plain',n,gate,values,False,order=True)
write('checked',n,gate,values,False,crc=True)
write('v2',n,gate,values,False,version='2.0',crc=True)
write('mixed',n,gate,values,True)
write('mixed-live',n,gate[::-1],values,True)

# Leave dictionary bytes at the front, move all ID data pages behind
# PLAIN pages, and let DuckDB independently evaluate the new row order.
# The first selected dictionary page can then belong to a page helper.
rotated=out/'mixed-return.parquet'
plain,ids=move_ids(out/'mixed.parquet',rotated,1)
assert pq.read_table(rotated)['k'].length()==n
print('mixed-return',plain,'plain pages followed by',ids,'ID pages')
write('dict',n,gate,values,True,limit=8<<20)
write('tail',n,[int(i in (52001,n-1)) for i in range(n)],values,False)
write('reject',n,gate,values[:82500]+[b'q'*(2**20+1)]+values[82501:],False)
# Corrupt an interior compressed page with a valid header and stale CRC.
p=out/'checked.parquet'
c=pq.ParquetFile(p).metadata.row_group(0).column(1)
b=bytearray(p.read_bytes())
b[c.data_page_offset+c.total_compressed_size//2] ^= 0x40
(out/'damaged.parquet').write_bytes(b)
