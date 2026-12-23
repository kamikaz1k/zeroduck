"""Expose comparisons of the entire signed value and the full group pointer."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq
from page_rows import pages


def cases():
    a=(b'\0a',7)
    b=(b'\0a',(1<<32)+7)
    c=(b'\0b',7)
    yield 'repeat',[a]*4096
    yield 'singleton',[a]
    yield 'skip',[(b'',8)]*8192+[c]
    yield 'front',[a]*1024+[c]*1024
    yield 'groups',[a,c]*3000
    yield 'high',[a,b]*3001
    yield 'overflow',[c,b,a,b,c]*1200
    yield 'reload',([a]*1024+[b]*1024+[a]*2048+[c]*2048)*3
    yield 'blank',[(b'\0a',None),a,b,c]*128
    yield 'switch',([a]*1024+[(b'\0a',None),a]*512+[a]*1024)*3
    values=[-(1<<63),-1,0,7,(1<<32)+7,(1<<63)-1]
    pairs=[(key,num) for key in (b'',b'x',b'y',b'x\0',b'\0',b'\xff',b'z'*359) for num in values]
    yield 'remap',[pairs[(i*17+i//109)%len(pairs)] for i in range(32771)]


def build(root):
    root.mkdir(exist_ok=True,parents=True)
    data=dict(cases())
    output=[]
    files=set()
    for i,(label,rows) in enumerate(data.items()):
        path=root/f'{label}.parquet'
        names,values=zip(*rows,strict=True)
        schema=pa.schema([pa.field('s',pa.binary(),nullable=False),
                          pa.field('n',pa.int64(),nullable=None in values)])
        table=pa.Table.from_arrays([pa.array(names),pa.array(values,type=pa.int64())],schema=schema)
        split=label in ('reload','switch','front')
        pq.write_table(table,path,use_dictionary=label in ('switch','remap'),
                       row_group_size=8193 if label=='remap' else 1<<20,
                       write_batch_size=1024,compression='snappy' if i%2 else 'none',
                       data_page_size=128 if split else 1<<20,write_statistics=False,
                       write_page_checksum=not split,data_page_version='2.0' if label=='remap' else '1.0')
        assert pq.read_table(path,use_threads=False).equals(table)
        if split:
            g=pq.ParquetFile(path).metadata.row_group(0)
            spans=[p[3] for p in pages(path,g.column(1)) if p[0]==0]
            assert spans==[1024]*(len(rows)//1024),(label,spans)
        files.add(path)
    for label,names in [*((k,[k]) for k in data),('whole',list(data)),
                        ('reverse',list(reversed(data))),('common',['remap']*8)]:
        freq=Counter(row for name in names for row in data[name] if row[0])
        assert 1<=len(freq)<=64
        lines=[('NULL' if n is None else str(n))+',0x'+k.hex().upper()+','+str(total)+'\n'
               for (k,n),total in freq.items()]
        digest=sha256(''.join(sorted(lines)).encode()).hexdigest()
        output.append(f"{label} {len(freq)} {sum(freq.values())} {digest} "+' '.join(names))
    expected=root/'expected'
    expected.write_text('\n'.join(output)+'\n')
    files.add(expected)
    assert set(root.glob('*'))==files
    for f in sorted(files):
        print(sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')


if __name__=='__main__':
    build(Path('.build/vm-input/match'))
