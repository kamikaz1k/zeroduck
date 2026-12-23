"""Small composite frequency inputs with known hot pairs and exact answers."""
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def source():
    # Single-page controls. All addresses collide in the test-only map.
    first=(b'x',0)
    second=(b'x',None)
    third=(b'y',-1)
    yield 'one',[first]*4097
    yield 'two',[first,second]*2049+[second]*37
    yield 'three',[first,second,third,second,third]*2049
    # A page boundary must flush, clear and reuse the two cells exactly once.
    yield 'pages',([first]*1024+[(b'x',1)]*1024+[third]*1024)*5
    values=[None,-(1<<63),-1,0,1,1<<32,(1<<63)-1]
    keys=[b'',b'x',b'y',b'x\0',b'\x02',b'\xff',b'abc'*22,b'abcdefghijklm']
    pairs=[(k,v) for k in keys for v in values]
    assert len(pairs)==56
    yield 'permuted',[pairs[(i*13+i//197)%56] for i in range(32773)]
    yield 'skew',[first if i%7 else pairs[(i//7)%56] for i in range(262145)]
    yield 'reverse',list(reversed(pairs))*37+[second]*45
    yield 'tail',[third,first,first,second,second,first,first]


def generate(root):
    root.mkdir(exist_ok=True,parents=True)
    schema=pa.schema([pa.field('s',pa.binary(),nullable=False),pa.field('n',pa.int64())])
    paths=[]
    data={}
    for i,(label,rows) in enumerate(source()):
        data[label]=rows
        path=root/(label+'.parquet')
        paths.append(path)
        keys,values=zip(*rows,strict=True)
        table=pa.Table.from_arrays([pa.array(keys),pa.array(values,type=pa.int64())],schema=schema)
        split=label=='pages'
        pq.write_table(table,path,compression='snappy' if i%2 else 'none',
                       use_dictionary=i>=4 and i%2==0,write_statistics=False,
                       write_page_checksum=not split,data_page_version='2.0' if i>=4 else '1.0',
                       write_batch_size=1024,data_page_size=128 if split else 1<<20,
                       row_group_size=8193 if i>=4 else 1<<20)
        assert pq.read_table(path,use_threads=False).equals(table)
        if split:
            from page_rows import pages
            g=pq.ParquetFile(path).metadata.row_group(0)
            spans=[p[3] for p in pages(path,g.column(1)) if p[0]==0]
            assert spans==[1024]*15
    with (root/'expected').open('w') as f:
        for label,names in [*((k,[k]) for k in data),('all',list(data)),('back',list(data)[::-1]),
                            ('same',['permuted']*8)]:
            hist=Counter(r for name in names for r in data[name] if r[0])
            assert 1<=len(hist)<=64
            rows=[('NULL' if n is None else str(n))+',0x'+k.hex().upper()+','+str(total)+'\n'
                  for (k,n),total in hist.items()]
            digest=sha256(''.join(sorted(rows)).encode()).hexdigest()
            print(label,len(hist),sum(hist.values()),digest,*names,file=f)
    assert set(paths)==set(root.glob('*.parquet'))
    for p in [*paths,root/'expected']:
        print(sha256(p.read_bytes()).hexdigest(),p.name,sep='  ')


if __name__=='__main__':
    generate(Path('.build/vm-input/counter'))
