"""Independent scalar reference for the 32-byte vector trial on byte arrays."""
from hashlib import sha256
from pathlib import Path
from struct import pack,unpack
import sys

import pyarrow as pa
import pyarrow.parquet as pq

from stripe_data import keys
from hash_widths import MASK,MUL


def reference(value, separate=False):
    n=len(value)
    assert 32<=n<=2**20
    left=pack('<4I',*([n]*4))
    right=pack('<4I',*([MUL]*4))
    i=0
    while True:
        w=unpack('<8I',value[i:i+32])
        l=[((x^y)*MUL)&0xffffffff for x,y in zip(unpack('<4I',left),w[:4])]
        r=[((x+y)*MUL)&0xffffffff for x,y in zip(unpack('<4I',right),w[4:])]
        a,b=pack('<4I',*l),pack('<4I',*r)
        left=a[7:]+a[:7]
        right=b[11:]+b[:11]
        if i+32==n:
            break
        i=min(i+32,n-32)
    v=n
    blocks=(left,right) if separate else (bytes(x^y for x,y in zip(left,right)),)
    for block in blocks:
        low,high=unpack('<QQ',block)
        v=(((low+v)^((high>>23)|(high<<41)))*MUL)&MASK
        v^=v>>29
    return v^(v>>8)


def build(root, separate=False):
    root.mkdir(exist_ok=True,parents=True)
    rows=list(keys())
    repeated=[pack('<I',x)*width for width in (8,16,32,33,128) for x in range(256)]
    manifest=[]
    paths=set()
    for label,values,codec,version in (
            ('flat',rows,'none','1.0'),('reversed',rows[::-1],'snappy','2.0'),
            ('repeated',repeated,'snappy','1.0'),('before',[b'x'*31],'none','2.0'),
            ('at',[b'Y'*32],'snappy','1.0'),('past',[b'Z'*33],'none','1.0'),
            ('empty',[b'']*3,'none','2.0')):
        path=root/(label+'.parquet')
        tab=pa.Table.from_arrays([pa.array(values,type=pa.binary())],
            schema=pa.schema([pa.field('s',pa.binary(),nullable=False)]))
        pq.write_table(tab,path,compression=codec,use_dictionary=False,
                       data_page_version=version,write_statistics=False,
                       write_batch_size=32,row_group_size=389)
        assert pq.read_table(path).equals(tab)
        trace=root/(label+'.pairs')
        pairs=[pack('<QQ',reference(k,separate),len(k)) for k in values if len(k)>=32]
        trace.write_bytes(b''.join(pairs))
        paths.update((path,trace))
        manifest.append(f'{label} {len(set(values)-{b""})} {len(pairs)}')
    expected=root/'expected'
    expected.write_text('\n'.join(manifest)+'\n')
    paths.add(expected)
    assert paths==set(root.glob('*'))
    for path in sorted(paths):
        print(sha256(path.read_bytes()).hexdigest(),path.name,sep='  ')


if __name__=='__main__':
    assert sys.argv[1:] in ([],['--twin'])
    twin=bool(sys.argv[1:])
    build(Path('.build/vm-input')/('twin' if twin else 'vector'),twin)
