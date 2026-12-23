"""Keep group output exhaustive while making single byte chunks expensive."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import random
import sys
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0,'tests')
from mixed_pages import move_ids


def reference(pairs):
    freq=Counter((k,n) for k,n in pairs if k)
    counts=defaultdict(set)
    for k,n in freq:
        counts[k].add(n)
    assert 0<len(counts)<=len(freq)<=64
    def digest(rows):
        return sha256(''.join(sorted(rows)).encode()).hexdigest()
    a=digest(('NULL' if n is None else str(n))+',0x'+k.hex().upper()+','+str(c)+'\n'
             for (k,n),c in freq.items())
    b=digest('0x'+k.hex().upper()+','+str(len(ns-{None}))+'\n' for k,ns in counts.items())
    return f'{len(freq)} {sum(freq.values())} {len(counts)} {a} {b}'


def build(root):
    root.mkdir(parents=True,exist_ok=True)
    rng=random.Random(9606)
    pool=[b'X\x00\xff'+rng.randbytes(3051+17*j) for j in range(11)]
    pool+=[b'a',b'xy\x00']
    values=[None,0,-7,2**42-7]
    files=set()
    material={}
    output=[]
    def record(name):
        path=root/f'{name}.parquet'
        table=pq.read_table(path,use_threads=False,page_checksum_verification=True)
        rows=list(zip(table['k'].to_pylist(),table['n'].to_pylist(),strict=True))
        files.add(path)
        material[name]=rows
        if name!='pad':
            output.append(f'{name} {reference(rows)} {name}')
        if name not in ('dict','tiny','pad'):
            c=pq.ParquetFile(path).metadata.row_group(0).column(0)
            assert c.total_compressed_size>2**20,(name,c.total_compressed_size)
        return rows
    for shape in ('pad','tiny','plain','sparse','checked','dict','first','v2','raw','many'):
        n={'pad':19,'tiny':73,'sparse':33107,'many':8619}.get(shape,3333)
        keys=[rng.choice(pool) for _ in range(n)]
        if shape=='pad':
            keys=[None]*n
        elif shape=='sparse':
            keys=[k if i%9==0 else (b'' if i%2 else None) for i,k in enumerate(keys)]
        elif shape!='plain':
            keys=[None if i%17==0 else b'' if i%7==0 else k for i,k in enumerate(keys)]
        amounts=[rng.choice(values) if k!=b'a' else None for k in keys]
        schema=pa.schema([pa.field('k',pa.binary(),nullable=shape!='plain'),
                          pa.field('n',pa.int64(),nullable=True)])
        table=pa.Table.from_arrays([pa.array(keys,type=pa.binary()),pa.array(amounts,type=pa.int64())],
                                   schema=schema)
        path=root/f'{shape}.parquet'
        pq.write_table(table,path,row_group_size=2143 if shape=='many' else n,
                       compression='none' if shape in ('pad','raw') else 'snappy',
                       write_statistics=False,use_dictionary={'dict':True,'first':['k','n'],
                           'sparse':['n'],'checked':['n']}.get(shape,False),
                       write_page_checksum=shape in ('checked','first','v2','many'),
                       write_batch_size=5,data_page_size=24901,
                       dictionary_pagesize_limit=(8192 if shape=='first' else 1<<20),
                       data_page_version='2.0' if shape=='v2' else '1.0')
        assert record(shape)==list(zip(keys,amounts,strict=True))
        if shape=='plain':
            # Required keys and optional keys use different metadata.
            pad=root/'required.parquet'
            pq.write_table(pa.Table.from_arrays([pa.array([b'']*19,type=pa.binary()),
                           pa.array([None]*19,type=pa.int64())],schema=schema),pad,
                           compression='none',write_statistics=False,use_dictionary=False)
            files.add(pad)
        if shape=='first':
            for name,split in [('middle',True),('last',False)]:
                dest=root/f'{name}.parquet'
                a,b=move_ids(path,dest,0,split=split)
                assert a>50 and b>0
                rows=record(name)
                assert rows!=material[shape]
                assert Counter(k for k,n in rows)==Counter(keys)
                assert [n for k,n in rows]==amounts
        if shape=='checked':
            c=pq.ParquetFile(path).metadata.row_group(0).column(0)
            data=bytearray(path.read_bytes())
            data[c.data_page_offset+c.total_compressed_size-19]^=1
            bad=root/'damaged.parquet'
            bad.write_bytes(data)
            files.add(bad)
            try:
                pq.read_table(bad,use_threads=False,page_checksum_verification=True)
            except (OSError,pa.ArrowInvalid) as err:
                assert 'checksum' in str(err).lower()
            else:
                raise AssertionError('damaged payload was accepted')
    names=['checked','first','tiny','last','raw','sparse','v2','dict','raw','middle']
    assert all(pq.read_schema(root/(name+'.parquet'))==pq.read_schema(root/'pad.parquet')
               for name in names)
    for tag,order in [('chain',names),('reverse',names[::-1])]:
        output.append(tag+' '+reference(pair for name in order for pair in material[name])
                      +' '+' '.join(order))
    expected=root/'expected'
    expected.write_text('\n'.join(output)+'\n')
    files.add(expected)
    assert set(root.glob('*'))==files
    for f in sorted(files):
        print(sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')


if __name__=='__main__':
    build(Path('.build/vm-input/share'))
