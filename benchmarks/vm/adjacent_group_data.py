"""Equal byte keys with independent signed measures and queue boundaries."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from neighbor_data import cases
from page_rows import pages

SCHEMA = pa.schema([pa.field('s',pa.binary(),nullable=False),pa.field('n',pa.int64())])
VALUES = [None, -(1<<63), -1, 0, 1<<34, (1<<63)-1, None, -1]


def groups():
    for label,keys in cases():
        if label=='maximum':
            # Exercise comparisons with a multi-byte length at the tail.
            for n in (65535,65536,65537,1<<20):
                key=b'a'*(n-1)
                yield 'wide'+str(n),[key+b'x']*2+[key+b'y']*3
        else:
            yield label,keys
    # Each 32-row page has fifteen selected keys. Equal keys are adjacent
    # across pages only. Do not read through a drained queue on refill.
    keys=[]
    for page in range(33):
        keys.extend((14*page+i).to_bytes(32,'little') for i in range(15))
        keys.extend([b'']*17)
    yield 'pages',keys
    # Distinct counts must keep groups with all measures NULL.
    yield 'nullable',([b'only null']*17+[b'']*5+[b'odd',b'',b'odd']*19)*3


def digests(keys,values):
    pairs=Counter()
    bykey=defaultdict(set)
    for k,n in zip(keys,values,strict=True):
        if k:
            text='0x'+k.hex().upper()
            pairs[text,n]+=1
            bucket=bykey[text]
            if n is not None:
                bucket.add(n)
    lines=sorted(f'{s},{len(ns)}\n' for s,ns in bykey.items())
    top=sorted(f"{'NULL' if n is None else n},{s},{v}\n" for (s,n),v in pairs.items())
    return len(bykey),len(pairs),*(sha256(''.join(t).encode()).hexdigest() for t in (lines,top))


def write(folder):
    folder.mkdir(exist_ok=True,parents=True)
    paths=[]
    with (folder/'expected').open('w') as out:
        for label,keys in groups():
            values=[None if key==b'only null' else VALUES[i%len(VALUES)]
                    for i,key in enumerate(keys)]
            expected=digests(keys,values)
            table=pa.Table.from_arrays([pa.array(keys),pa.array(values,type=pa.int64())],schema=SCHEMA)
            for version in ('1.0','2.0'):
                # page_rows checks a V1 header. Other cases exercise V2.
                split=label=='pages'
                if split and version=='2.0':
                    continue
                name=label+'-'+version[0]
                path=folder/(name+'.parquet')
                paths.append(path)
                pq.write_table(table,path,compression='snappy' if version=='2.0' or split else 'none',
                               use_dictionary=False,write_statistics=False,write_page_checksum=not split,
                               data_page_version=version,write_batch_size=32 if split else 1024,
                               data_page_size=128 if split else 8<<20,
                               row_group_size=8193 if label in ('cache','run') else 1<<20)
                assert pq.read_table(path,use_threads=False).equals(table)
                if split:
                    group=pq.ParquetFile(path).metadata.row_group(0)
                    assert [p[3] for p in pages(path,group.column(0))]==[32]*33
                print(name,label,*expected,file=out)
    assert set(paths)==set(folder.glob('*.parquet'))
    for path in [*paths,folder/'expected']:
        print(sha256(path.read_bytes()).hexdigest(),path.name,sep='  ')


if __name__=='__main__':
    write(Path('.build/vm-input/adjacent-group'))
