"""PLAIN byte strings with an independent expected hash and byte count."""
from hashlib import sha256
from pathlib import Path
import struct
import zlib

import pyarrow as pa
import pyarrow.parquet as pq


def step(x):
    for _ in range(8):
        x=(x>>1)^(0x82f63b78 if x&1 else 0)
    return x


CASTAGNOLI=tuple(map(step,range(256)))


def reference(key):
    n=len(key)
    assert 16<=n<=1<<20
    a=n
    b=0x9e3779b1
    offset=0
    while True:
        a=zlib.crc32(key[offset:offset+8],a^0xffffffff)^0xffffffff
        for x in key[offset+8:offset+16]:
            b=(b>>8)^CASTAGNOLI[(b^x)&255]
        if offset+16==n:
            return (b<<32)|(a^b)
        offset=min(n-16,offset+16)


def keys():
    for n in range(1,130):
        k=bytes((n*19+i*31)%256 for i in range(n))
        yield k
        if n>=16:
            yield b'\0'*n
            yield b'\xff'*n
            yield (b'ab'*((n+1)//2))[:n]
            for i in range(n):
                yield k[:i]+bytes([k[i]^0x81])+k[i+1:]
            yield k
    for n in (255,256,257,511,512,513,4095,4096,4097,65535,65536,65537,
              (1<<20)-1,1<<20):
        yield (bytes(range(256))*((n+255)//256))[:n]


def build(root):
    root.mkdir(exist_ok=True,parents=True)
    c=0xffffffff
    for x in b'123456789':
        c=(c>>8)^CASTAGNOLI[(c^x)&255]
    assert c^0xffffffff==0xe3069283
    rows=list(keys())
    assert len(set(rows))==len(rows)-114
    manifest=[]
    paths=set()
    schema=pa.schema([pa.field('s',pa.binary(),nullable=False)])
    for label,values,codec,version in (
            ('long',rows,'none','1.0'),
            ('packed',list(reversed(rows)),'snappy','2.0'),
            ('short',rows[:15],'snappy','1.0'),
            ('edge',[rows[15]],'none','2.0'),
            ('empty',[b'']*3,'none','2.0')):
        tab=pa.Table.from_arrays([pa.array(values,type=pa.binary())],schema=schema)
        file=root/(label+'.parquet')
        pq.write_table(tab,file,compression=codec,use_dictionary=False,
                       data_page_version=version,write_statistics=False,
                       write_page_checksum=False,write_batch_size=32,
                       row_group_size=389)
        assert pq.read_table(file).equals(tab)
        trace=root/(label+'.pairs')
        pairs=[struct.pack('<QQ',reference(k),len(k)) for k in values if len(k)>=16]
        assert len(set(pairs))==len(set(k for k in values if len(k)>=16))
        trace.write_bytes(b''.join(pairs))
        paths.update((trace,file))
        manifest.append(f'{label} {len(set(values)-{b""})} {len(pairs)}')
    file=root/'expected'
    file.write_text('\n'.join(manifest)+'\n')
    paths.add(file)
    assert paths==set(root.glob('*'))
    for f in sorted(paths):
        print(sha256(f.read_bytes()).hexdigest(),f.name,sep='  ')


if __name__=='__main__':
    build(Path('.build/vm-input/stripe'))
