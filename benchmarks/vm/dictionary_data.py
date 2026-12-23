"""Generate paired logical inputs while varying dictionary and page boundaries."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import argparse
import random
import sys

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'tests'))
from mixed_pages import DataHeader


ROOT=Path('.build/vm-input/dictionaries')
# The first three layouts contain the same (key, n) pairs. All runs use
# a different permutation of the index-to-byte map for every row group.
SHAPES={
    'one':255, 'pages':255, 'runs':255, 'sparse':255,
    'medium':4096, 'many':32768, 'limit':65536, 'over':65537,
    'nulls':255, 'chunks':255, 'alternating':255,
}


def key(i):
    if not i:
        return b''
    return b'K\x00'+(i*0x9e3779b97f4a7c15 & ((1<<64)-1)).to_bytes(8,'little')


def build_rows(shape,size,part):
    count=1<<17
    rng=random.Random(710021+part)
    keys=[rng.randrange(11,size) for _ in range(count)]
    # Keep some unused dictionary entries and occasional repeated values.
    if shape=='sparse':
        keys=[k if i%25==0 else 0 for i,k in enumerate(keys)]
    else:
        keys[::67]=[0]*len(keys[::67])
    values=[(rng.randrange(257)-128)*0x100000001 for _ in keys]
    if shape=='nulls':
        keys[::31]=[None]*len(keys[::31])
        values[::37]=[None]*len(values[::37])
    if shape=='alternating':
        for i in range(0,count,41):
            if i//4096%2:
                keys[i]=None
    # The ten leaders have unique counts in both rankings. A regular
    # key has at most 257 distinct integer values across all input files.
    for i in range(10):
        unique=64+i
        hot=32+i
        keys.extend([1+i]*(unique+hot))
        values.extend([part*1024+j for j in range(unique)]+[-1-i]*hot)
    if shape=='nulls':
        keys.append(None)
        values.append(None)
    if shape=='runs':
        order=sorted(range(len(keys)),key=keys.__getitem__)
        keys=[keys[j] for j in order]
        values=[values[j] for j in order]
    return keys,values


def describe(dest,expected_groups):
    raw=dest.read_bytes()
    pf=pq.ParquetFile(dest)
    assert pf.num_row_groups==expected_groups
    data_pages=[]
    for i in range(expected_groups):
        col=pf.metadata.row_group(i).column(0)
        assert col.dictionary_page_offset is not None
        cursor=DataHeader(raw,set())
        cursor.i=col.data_page_offset
        end=col.dictionary_page_offset+col.total_compressed_size
        pages=0
        while cursor.i<end:
            cursor.fields={}
            cursor.value(12,())
            cursor.i+=cursor.fields[3,]
            assert cursor.fields.get((5,2),cursor.fields.get((8,4))) in (2,8)
            pages+=1
        assert cursor.i==end and pages
        data_pages.append(pages)
    return data_pages


def write_shard(shape,size,part,keys,values,payloads):
    path=ROOT/f'{shape}-{part}.parquet'
    typ=pa.dictionary(pa.int32(),pa.binary())
    schema=pa.schema([('s',typ),('n',pa.int64())])
    page_size=(1<<20) if shape in ('one','chunks') else 4096
    chunks=4 if shape=='chunks' else 1
    version='1.0' if part%2 else '2.0'
    codec='snappy' if part%4<2 else 'NONE'
    with pq.ParquetWriter(path,schema,use_dictionary=['s'],compression=codec,
                          data_page_size=page_size,data_page_version=version,
                          max_rows_per_page=(1<<18) if shape in ('one','chunks') else 4096,
                          dictionary_pagesize_limit=8<<20,write_batch_size=1024,
                          write_page_checksum=True) as writer:
        for chunk in range(chunks):
            order=list(range(size))
            random.Random(2791+13*part+chunk).shuffle(order)
            inverse=[0]*size
            for j,k in enumerate(order):
                inverse[k]=j
            span=slice(len(keys)*chunk//chunks,len(keys)*(chunk+1)//chunks)
            ids=pa.array([inverse[i] if i is not None else None for i in keys[span]],type=pa.int32())
            s=pa.DictionaryArray.from_arrays(ids,pa.array([payloads[i] for i in order]))
            writer.write_table(pa.Table.from_arrays([s,pa.array(values[span],type=pa.int64())],schema=schema))
    rows=pq.read_table(path,page_checksum_verification=True)
    assert rows.column('s').cast(pa.binary()).equals(pa.chunked_array([
        pa.array([None if i is None else payloads[i] for i in keys],type=pa.binary())]))
    assert rows.column('n').equals(pa.chunked_array([pa.array(values,type=pa.int64())]))
    pages=describe(path,chunks)
    if shape in ('one','chunks'):
        assert set(pages)=={1},(shape,pages)
    if shape=='pages':
        assert min(pages)>1
    return pages


def digest(lines):
    return sha256(''.join(sorted(lines)).encode('ascii')).hexdigest()


def generate(shape):
    size=SHAPES[shape]
    payloads=[key(i) for i in range(size)]
    pairs=Counter()
    seen=set()
    page_counts=[]
    for part in range(8):
        keys,values=build_rows(shape,size,part)
        page_counts.extend(write_shard(shape,size,part,keys,values,payloads))
        pairs.update((s,n) for s,n in zip(keys,values) if s)
        seen.update(s for s in keys if s)
    distinct=Counter(s for s,n in pairs if n is not None)
    winners=pairs.most_common(11)
    distinct_top=distinct.most_common(11)
    assert winners[9][1]>winners[10][1]
    assert distinct_top[9][1]>distinct_top[10][1]
    def hexa(i):
        return '0x'+payloads[i].hex().upper()
    def dline(i):
        return f'{hexa(i)},{distinct[i]}\n'
    complete=digest(dline(i) for i in seen)
    top=digest(dline(i) for i,n in distinct_top[:10])
    composite=digest(f'{n if n is not None else "NULL"},{hexa(s)},{count}\n'
                     for (s,n),count in winners[:10])
    return (shape,size,len(page_counts),sum(page_counts),len(seen),complete,top,composite)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--probe',choices=list(SHAPES))
    opts=ap.parse_args()
    ROOT.mkdir(exist_ok=True,parents=True)
    if opts.probe:
        print(*generate(opts.probe))
    else:
        results=[]
        for shape in SHAPES:
            info=generate(shape)
            results.append(info)
            print(*info[:5],flush=True)
        assert len({row[4:] for row in results[:3]})==1
        (ROOT/'expected').write_text(''.join(' '.join(map(str,r))+'\n' for r in results))
        paths=[ROOT/'expected',*(ROOT/f'{s}-{i}.parquet' for s in SHAPES for i in range(8))]
        ROOT.with_suffix('.sha256').write_text(''.join(
            f'{sha256(path.read_bytes()).hexdigest()}  {path.name}\n' for path in paths))
