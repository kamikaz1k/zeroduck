"""Repeated binary keys to isolate complete string comparison outside ClickBench."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from random import Random

import pyarrow as pa
import pyarrow.parquet as pq


# Use the same row indices in all columns. Include keys on both sides
# of the 16, 32, 64, 128 and 256 byte boundaries.
WIDTHS = {
    'small':(8,9,11,12,14,15),
    'border':(15,16,17,30,31,32,33),
    'medium':(32,33,47,48,49,63,64,65,79,80,81,95,96,97),
    'longer':(96,103,127,128,129,174,255,256,257,383,512),
}


def keys(widths):
    pool=Random(14571)
    rows=[]
    for index in range(4099):
        size=widths[index%len(widths)]
        prefix=b'/products/section/items/' if size>=32 else b''
        raw=prefix+pool.randbytes(size-len(prefix)-4)+index.to_bytes(4,'little')
        assert len(raw)==size
        rows.append(raw)
    assert len(rows)==len(set(rows))
    return rows


def output(path):
    print(f'{sha256(path.read_bytes()).hexdigest()}  {path.name}')


def build(root):
    root.mkdir(parents=True,exist_ok=True)
    columns={name:keys(widths) for name,widths in WIDTHS.items()}
    dist=Random(174313)
    counts=Counter()
    for part in range(8):
        indices=[0 if i%23==0 else dist.randrange(1,4099) for i in range(32768)]
        counts.update(indices)
        table=pa.table({name:pa.array([items[i] for i in indices],pa.binary())
                        for name,items in columns.items()})
        for codec in ('none','snappy'):
            file=root/f'compare-{codec}-{part}.parquet'
            pq.write_table(table,file,use_dictionary=False,compression=codec,
                           row_group_size=16381,data_page_size=128<<10,
                           data_page_version='2.0' if part%2 else '1.0',
                           write_page_checksum=True)
            output(file)
    assert set(counts)==set(range(4099))
    first,second=counts.most_common(2)
    assert first[0]==0 and first[1]>second[1]
    expected=root/'expected'
    with expected.open('w') as f:
        for name,values in columns.items():
            lines=sorted(f'0x{k.hex().upper()},{counts[i]}\n' for i,k in enumerate(values))
            digest=sha256(''.join(lines).encode()).hexdigest()
            size=sum(counts[i]*len(k) for i,k in enumerate(values))
            print(name,len(counts),sum(counts.values()),size,digest,file=f)
    output(expected)


if __name__=='__main__':
    build(Path('.build/vm-input/equality'))
