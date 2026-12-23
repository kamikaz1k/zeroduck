"""Exact byte-key pairs and count checks for the selected PLAIN queue."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import struct

import pyarrow.parquet as pq
from plain_data import make


def mutated(value,i):
    return value[:i]+bytes([value[i]^128])+value[i+1:]


def cases():
    # Each length includes an unequal pair at every possible byte. Check
    # repeated keys after a rejected empty value as well as immediate pairs.
    different=[]
    same=[]
    for length in [*range(1,35),47,48,49,63,64,65,127,128,129,257]:
        k=bytes((j*163+length)%256 for j in range(length))
        for i in range(length):
            other=mutated(k,i)
            different.extend([k,other])
            same.extend([other,b'',other,k,k])
    yield 'different',different
    yield 'mixed',same
    yield 'short',[b'x',b'',b'x',b'xy',b'xy',b'a'*15,b'a'*15]
    yield 'long',[b'x'*16,b'',b'x'*16,b'x'*16,b'q'*17,b'q'*17]
    yield 'empty',[b'']*8193
    for n in (15,16,17):
        # The 16th entry drains the whole queue. The 17th can repeat.
        batch=[i.to_bytes(16,'little') for i in range(n)]
        yield 'queue'+str(n),batch+[batch[-1]]
    # More distinct counters than the 8,192 private cache lines.
    yield 'cache',[i.to_bytes(16,'little') for i in range(9401) for _ in range(3)]
    # The occurrence count must not wrap a 16-bit field.
    yield 'run',[b'\x00\xffabc'*4]*65539+[b'y']*131074
    value=b'\x00\xff'*524288
    yield 'maximum',[value,value,mutated(value,0),mutated(value,len(value)-1),value]


def binary(values):
    return b''.join(struct.pack('<I',len(k))+k for k in values)


def write(root):
    root.mkdir(exist_ok=True,parents=True)
    expected=root/'expected'
    files=set()
    with expected.open('w') as stream:
        for label,values in cases():
            body=binary(values)
            for compression in (0,1):
                name=label+'-'+str(compression)
                path=root/(name+'.parquet')
                path.write_bytes(make(body,len(values),compression))
                files.add(path)
                actual=pq.read_table(path,use_threads=False)['k'].combine_chunks()
                assert len(actual)==len(values)
                assert actual.to_pylist()==values
                hist=Counter(k for k in values if k)
                lines=sorted('0x'+k.hex().upper()+','+str(n)+'\n' for k,n in hist.items())
                digest=sha256(''.join(lines).encode()).hexdigest()
                print(name,label,len(hist),len(set(values)),digest,file=stream)
        # Valid neighboring repeats, followed by a damaged or over-limit value.
        prefix=binary([b'x'*64]*33)
        bad=[b'\x01',struct.pack('<I',64)+b'x'*63,
             struct.pack('<I',65537)+b'q'*65536,
             struct.pack('<I',0xffffffff),binary([b'x'*(1048576+1)])]
        for n,tail in enumerate(bad):
            for how in (0,1):
                path=root/f'bad-{n}-{how}.parquet'
                path.write_bytes(make(prefix+tail,34,how))
                files.add(path)
    assert files==set(root.glob('*.parquet'))
    for f in sorted([expected,*files]):
        print(sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')


if __name__=='__main__':
    write(Path('.build/vm-input/neighbor'))
