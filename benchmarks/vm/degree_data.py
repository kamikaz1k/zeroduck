"""Independent grouped DISTINCT cases at fixed row count and varying reuse."""
from hashlib import sha256
from pathlib import Path
from struct import pack

import pyarrow as pa
import pyarrow.parquet as pq


ROWS=1<<17
FANOUT={'single':1,'paired':2,'unique':8,'common':4096}
LIMITS=[None,0,-(1<<63),(1<<63)-1,3,3+(1<<40),3-(1<<40)]
SCHEMA=pa.schema([('s',pa.binary()),('u',pa.int64())])


def key(i):
    return pack('<Q',i*0x9e3779b97f4a7c15 & ((1<<64)-1))


def dense(shape,shard,keys):
    groups=len(keys)
    # A permutation of every index in this shard. Corresponding keys occur
    # at different row positions on different shards.
    indices=[(65537*j+2137*shard)%ROWS for j in range(ROWS)]
    s=[keys[i%groups] for i in indices]
    u=[((i*8+shard%min(FANOUT[shape],8))*0x1a2085b4d93b3125) & ((1<<63)-1)
       for i in indices]
    if shard==0:
        # Give the ten leaders distinct ranks. No ties cross a LIMIT.
        for group in range(10):
            for extra in range(group+1):
                s.append(keys[group])
                u.append(-1-extra)
    return s,u


def edges(shape,shard,seen):
    s,u=[],[]
    for j in range(43):
        for group in range(257):
            word=key(group) if group else b''
            if group==1 or (j+shard)%7==0:
                value=None
            elif shape=='zero' or group==2:
                value=0
            else:
                value=LIMITS[(j+group+shard)%len(LIMITS)]
            s.append(word)
            u.append(value)
            target=seen.setdefault(word,set())
            if value is not None:
                target.add(value)
        s.append(None)
        u.append(j)
    return s,u


def build(folder):
    folder.mkdir(exist_ok=True,parents=True)
    def save(p):
        print(sha256(p.read_bytes()).hexdigest(),p.name,sep='  ')
    report=[]
    for name in [*FANOUT,'zero','edges']:
        keys=[key(i) for i in range(256 if name=='common' else ROWS)] if name in FANOUT else []
        seen={}
        for shard in range(8):
            path=folder/f'{name}-{shard}.parquet'
            s,u=dense(name,shard,keys) if keys else edges(name,shard,seen)
            data=pa.table({'s':s,'u':u},schema=SCHEMA)
            pq.write_table(data,path,compression='snappy' if shard&1 else 'none',
                           use_dictionary=bool(shard&2),row_group_size=32768,
                           data_page_version='2.0' if shard&4 else '1.0')
            save(path)
        counts=({word:FANOUT[name]+(i+1 if i<10 else 0) for i,word in enumerate(keys)}
                if keys else {k:len(v) for k,v in seen.items()})
        lines=sorted(f'0x{k.hex().upper()},{n}\n' for k,n in counts.items())
        digest=sha256(''.join(lines).encode()).hexdigest()
        report.append(f'{name} {len(counts)} {sum(counts.values())} '
                      f'{sum(n>0 for n in counts.values())} {digest}\n')
    path=folder/'expected'
    path.write_text(''.join(report))
    save(path)


if __name__=='__main__':
    build(Path('.build/vm-input/degree'))

