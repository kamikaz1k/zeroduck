"""One-row differences after runs of blank group keys and explicit tails."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq


def digest(rows):
    return sha256(''.join(sorted(rows)).encode('ascii')).hexdigest()


def build(folder):
    folder.mkdir(exist_ok=True,parents=True)
    def record(f):
        print(sha256(f.read_bytes()).hexdigest(), f.name, sep='  ')
    manifest=[]
    def emit(label, rows, *, rg=None, optional=False, dictionary=False, compressed=False,
             newer=False, wide=-1, full=-1):
        key=pa.field('s',pa.binary(),nullable=optional)
        measure=pa.field('n',pa.int64(),nullable=optional)
        table=pa.Table.from_arrays([pa.array(a,type=t.type) for t,a in
                                    zip([key,measure],zip(*rows),strict=True)],
                                    schema=pa.schema([key,measure]))
        f=folder/(label+'.parquet')
        pq.write_table(table,f,compression='SNAPPY' if compressed else 'NONE',
                       row_group_size=rg,data_page_size=1536,write_batch_size=127,
                       use_dictionary=dictionary,data_page_version='2.0' if newer else '1.0',
                       write_page_checksum=True)
        assert pq.read_table(f,use_threads=False,page_checksum_verification=True).equals(table)
        record(f)
        pairs=Counter()
        distinct=defaultdict(set)
        for s,n in rows:
            if not s:
                continue
            k='0x'+s.hex().upper()
            pairs[k,n]+=1
            distinct[k]
            if n is not None:
                distinct[k].add(n)
        assert 0<len(pairs)<=64
        cardinality=digest(f'{k},{len(v)}\n' for k,v in distinct.items())
        frequency=digest(f"{'NULL' if n is None else n},{k},{c}\n" for (k,n),c in pairs.items())
        manifest.append(f'{label} {wide} {full} {cardinality} {frequency}\n')
    keys=[b'g',b'\0a',b'\x80'*17]
    values=[0,1,-1,(1<<63)-1,-(1<<63),1<<43,-(1<<38)]
    for n in [*range(19),31,32,33,64,65]:
        blanks=[(b'',0)]*n
        emit(f'end-{n}',[(b'L',-1),*blanks],wide=int(n>=9),full=int(n>=9))
        emit(f'near-{n}',[(b'L',42),*blanks,(b'R',1<<43)],
             wide=int(n>=8),full=int(n>=9))
    for optional in (True,False):
        for invert in (True,False):
            rows=[]
            for mask in range(256):
                # A rejected value before all 256 eight-lane patterns.
                rows.append((b'',19))
                for lane in range(8):
                    k=keys[(mask+lane)%len(keys)]
                    v=values[(mask*3+lane)%len(values)]
                    if mask>>lane&1==invert:
                        k=None if optional and lane%3==1 else b''
                    if optional and (mask+lane)%7==1:
                        v=None
                    rows.append((k,v))
                rows.append((keys[0],values[0]))
            if optional:
                rows.append((b'only-null',None))
            for rg in (127,1021):
                emit(f'mixed-{int(optional)}-{int(invert)}-{rg}',rows,
                     rg=rg,optional=optional,dictionary=rg==127,
                     compressed=invert,newer=rg==1021)
    f=folder/'expected'
    f.write_text(''.join(manifest))
    record(f)


if __name__=='__main__':
    build(Path('.build/vm-input/absent'))
