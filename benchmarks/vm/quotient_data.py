"""Choose ordinary 5-byte values with known primary and secondary starts."""
from pathlib import Path
from hashlib import sha256
import sys

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0,'tests')
from check_quotient import code,recover


def colliding(start,bits,count):
    values=[]
    for q in range(1<<(43-bits)):
        target=(q<<bits)|start
        key=recover(target)
        if key is None:
            continue
        assert len(key)<=5 and code(key)==target
        values.append(key)
        if len(values)==count:
            return values
    raise AssertionError('insufficient valid short keys')


def adjacent():
    # The second and third keys have the very same quotient. If the
    # ordinal is omitted, the third is mistaken for the second at slot i+1.
    for start in range(256):
        at_i=colliding(start,22,4)
        for q in range(1<<16):
            a,b=(recover((q<<22)|i) for i in (start,start+1))
            if a is not None and b is not None:
                other=next(k for k in at_i if k!=a)
                return [other,b,a]
    raise AssertionError('no adjacent starting positions')


def generate(out):
    out.mkdir(exist_ok=True,parents=True)
    index=out/'counts'
    def emit(label,items,mode='plain'):
        seen=set()
        for i in range(8):
            # Keep the insertion order fixed on the all-plain adjacent
            # controls. Other shapes reverse it in half the files.
            order=items if label=='neighbors' or i%2==0 else items[::-1]
            values=order*7
            if mode!='plain':
                values+=([None,b'',None,b'\\',b'A\0',b'A',b'abcdef',b'A\0\0\0\0']*29)
            seen.update(k for k in values if k is not None)
            use=mode=='dict' or (mode=='mixed' and i%2==1)
            if use:
                unique=list(dict.fromkeys(x for x in values if x is not None))
                positions={k:j for j,k in enumerate(unique)}
                ghosts=[b'!',b'ghost',b'not seen']
                assert set(ghosts).isdisjoint(unique)
                col=pa.DictionaryArray.from_arrays(pa.array([positions.get(k) for k in values],pa.int32()),
                        pa.array([*unique,*ghosts],pa.binary()))
            else:
                col=pa.array(values,type=pa.binary())
            path=out/f'{label}-{i}.parquet'
            pq.write_table(pa.table({'k':col}),path,use_dictionary=use,
                           compression='NONE' if i%4<2 else 'SNAPPY',
                           row_group_size=1021,data_page_size=3072,write_batch_size=31,
                           data_page_version='1.0' if i<4 else '2.0',
                           write_page_checksum=True)
            back=pq.read_table(path,read_dictionary=['k'] if use else None)['k']
            assert back.to_pylist()==values
            if use:
                assert set(ghosts)<=set(back.chunk(0).dictionary.to_pylist())
        print(label,len(seen),sum(bool(v) for v in seen),file=manifest)
    with index.open('w') as manifest:
        emit('neighbors',adjacent())
        for bits in (20,22):
            last=colliding((1<<bits)-1,bits,230)
            for n in (4,5,132,133,230):
                emit(f'last{bits}x{n}',last[:n])
        emit('start',colliding(0,22,134))
        emit('dict',colliding(17,22,150),'dict')
        emit('mixed',colliding(16,22,150)+colliding(17,22,150),'mixed')
    for p in sorted(out.iterdir()):
        print(sha256(p.read_bytes()).hexdigest(),p.name,sep='  ')


if __name__=='__main__':
    generate(Path('.build/vm-input/quotient'))
