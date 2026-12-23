"""Exact answers for grouped DISTINCT with adjacent runs and damaged repetitions."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import struct

import pyarrow as pa
import pyarrow.parquet as pq


def string(k):
    if k is None:
        return None
    if k==0:
        return b''
    return struct.pack('<q', k)


def examples(part):
    seq=[]
    # For each candidate lane after the first two pairs, make one subtle
    # change. A different measure with identical low bits and a new group
    # must each survive, including at the last row of the span.
    for kind in range(3):
        for lane in range(4):
            index=12*part+4*kind+lane
            key=1000+index
            u=(index+1)<<7
            pairs=[(key,u)]*6
            pairs[2+lane]=[(key,u ^ (1<<56)),(-key,u),(None,u)][kind]
            seq.extend(pairs)
    # End rows deliberately cross page and group boundaries.
    values=[0,1,-1,1<<45,-(1<<45),-(1<<63),(1<<63)-1,0x80000001]
    for i in range(1234):
        k=(i%17)-8
        val=values[i%len(values)]
        size=(1,2,3,4,5,6,7,8,9,10,11,15,16,17,31,33,65)[(i+part)%17]
        seq.extend([(k,val)]*size)
        if i%7==0:
            seq.extend([(None,val),(k, val ^ (1<<48))])
        if part>=4 and i%5==0:
            seq.extend([(50000,None)]*6+[(k,None)]*2)
    seq.extend([(888,part)]*(176+part))
    return seq


def write(path,pairs,seed):
    k,u=zip(*pairs)
    table=pa.table({'k':pa.array(k,pa.int64()),
                    'u':pa.array(u,pa.int64()),
                    's':pa.array(map(string,k),pa.binary())})
    pq.write_table(table,path,row_group_size=521+seed,data_page_size=512,
                   write_batch_size=59+seed,use_dictionary=bool(seed&1),
                   data_page_version='2.0' if seed&2 else '1.0',
                   compression='snappy' if seed in (0,3,5,6) else 'none',
                   write_page_checksum=True)
    print(f'{sha256(path.read_bytes()).hexdigest()}  {path.name}')


def build(root):
    root.mkdir(parents=True,exist_ok=True)
    answers=[]
    for pattern in ('spans','alternating'):
        allrows=[]
        for part in range(8):
            pairs=(examples(part) if pattern=='spans' else
                   [(i%2,((i+1)//2+part*2048)<<32) for i in range(1023+part)])
            write(root/f'{pattern}-{part}.parquet',pairs,part)
            allrows.extend(pairs)
        for key,op in [('k','nn'),('k','lt'),('s','starts_with'),('s','ne')]:
            groups=defaultdict(set)
            for k,u in allrows:
                if k is None or (op=='lt' and k>=1) or (op=='ne' and not k):
                    continue
                label=str(k) if key=='k' else '0x'+string(k).hex().upper()
                seen=groups[label]
                if u is not None:
                    seen.add(u)
            rows=sorted(f'{k},{len(seen)}\n' for k,seen in groups.items())
            digest=sha256(''.join(rows).encode()).hexdigest()
            answers.append(f'{pattern} {key} {op} {len(groups)} {digest}\n')
    oracle=root/'expected'
    oracle.write_text(''.join(answers))
    print(f'{sha256(oracle.read_bytes()).hexdigest()}  expected')


if __name__=='__main__':
    build(Path('.build/vm-input/adjacent'))
