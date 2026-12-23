"""Hold values, ordering, row groups and gate chunks fixed across codecs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tests'))
from metadata_order import Footer
import pyarrow as pa
import pyarrow.parquet as pq

root=Path('.build/real')
out=root/'decode'
out.mkdir(exist_ok=True)
print('shape,codec,shard,rows,bytes,key_bytes,uncompressed_key_bytes')
def pair(shape,i,t):
    reference=None
    for codec in ('NONE','SNAPPY'):
        path=out/f'{shape}-{codec}-{i}.parquet'
        pq.write_table(t,path,compression={'gate':'NONE','k':codec},use_dictionary=False,
                       row_group_size=125000,write_statistics=True)
        f=pq.ParquetFile(path)
        assert f.read().equals(t)
        m=f.metadata
        gates=[]
        pages=[]
        chunks=[]
        with path.open('rb') as fp:
            for j in range(m.num_row_groups):
                g=m.row_group(j).column(0)
                fp.seek(g.data_page_offset)
                gates.append(fp.read(g.total_compressed_size))
                k=m.row_group(j).column(1)
                assert k.dictionary_page_offset is None
                chunks.append(k)
                # The compressed-size varint can change the page header length.
                fp.seek(k.data_page_offset)
                raw=fp.read(k.total_compressed_size)
                cursor=Footer(raw,set())
                sizes=[]
                while cursor.i<len(raw):
                    start=cursor.i
                    assert cursor.byte()==0x15 and cursor.number()==0
                    assert cursor.byte()==0x15
                    size=cursor.number()//2
                    assert cursor.byte()==0x15
                    stored=cursor.number()//2
                    cursor.i=start
                    cursor.value(12,())
                    cursor.i+=stored
                    sizes.append(size)
                assert cursor.i==len(raw)
                pages.append(sizes)
        layout=(gates,pages)
        if reference is None: reference=layout
        else: assert layout==reference
        print(shape,codec,i,len(t),path.stat().st_size,sum(c.total_compressed_size for c in chunks),sum(c.total_uncompressed_size for c in chunks),sep=',',flush=True)
for shape in ('spread','many'):
    for i in range(8):
        pair(shape,i,pq.read_table(root/f'filtered/{shape}-{i}.parquet'))
for i in range(4):
    t=pq.read_table(root/f'hits/{i}.parquet',columns=['IsRefresh','URL','Title'])
    for shape in ('URL','Title'):
        pair(shape,i,pa.table({'gate':t['IsRefresh'].cast(pa.int32()),'k':t[shape]}))
