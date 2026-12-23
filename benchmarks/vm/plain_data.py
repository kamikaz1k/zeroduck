"""Write required byte-key pages with an exact payload size, including bad tails."""
from hashlib import sha256
from pathlib import Path
import struct
import sys

import pyarrow.parquet as pq

sys.path.insert(0,'tests')
from snappy_commands import num,literal,uint


def make(body,count,snappy):
    physical=num(6)
    rows=num(count)
    data=uint(len(body))+literal(body) if snappy else body
    h=b'\x15\x00\x15'+num(len(body))+b'\x15'+num(len(data))
    h+=b'\x2c\x15'+rows+b'\x15\x00\x15\x06\x15\x06\x00\x00'
    stored=num(len(h)+len(data))
    raw=num(len(h)+len(body))
    schema=b'\x48\x04root\x15\x02\x00\x15'+physical+b'\x25\x00\x18\x01k\x00'
    meta=b'\x15'+physical+b'\x19\x25\x00\x06\x19\x18\x01k\x15'+num(int(snappy))
    meta+=b'\x16'+rows+b'\x16'+raw+b'\x16'+stored+b'\x26\x08\x00'
    chunk=b'\x26\x00\x1c'+meta+b'\x00'
    group=b'\x19\x1c'+chunk+b'\x16'+raw+b'\x16'+rows+b'\x00'
    footer=b'\x15\x02\x19\x2c'+schema+b'\x16'+rows+b'\x19\x1c'+group+b'\x00'
    return b'PAR1'+h+data+footer+struct.pack('<I',len(footer))+b'PAR1'


def build(root):
    root.mkdir(exist_ok=True,parents=True)
    paths=[]
    for snappy in (False,True):
        for count in (1,2,15,16,17,33,8193):
            def emit(tag,body):
                p=root/f'{tag}-{count}-{int(snappy)}.parquet'
                p.write_bytes(make(body,count,snappy))
                paths.append(p)
                return p
            values=[bytes([i%256])*((i*29)%43) for i in range(count)]
            body=b''.join(struct.pack('<I',len(x))+x for x in values)
            assert pq.read_table(emit('good',body))['k'].to_pylist()==values
            blanks=bytes(4*count)
            assert pq.read_table(emit('good-empty',blanks))['k'].to_pylist()==[b'']*count
            # The first four variants cannot contain even the required length fields.
            for n in range(1,5):
                if len(blanks)>n:
                    emit(f'bad-few{n}',blanks[:-n])
            for size in (1,2,3,4,0xffffffff):
                emit(f'bad-cross{size}',struct.pack('<I',size)+blanks[4:])
            emit('bad-extra',body+b'\x00')
            emit('bad-last',body[:-1])
            emit('bad-wide',body[:len(body)-len(values[-1])-4]+b'\xff'*4+values[-1])
    assert set(root.glob('*.parquet'))==set(paths)
    for p in paths:
        print(sha256(p.read_bytes()).hexdigest(),p.name,sep='  ')


if __name__=='__main__':
    build(Path('.build/vm-input/plain-audit'))
