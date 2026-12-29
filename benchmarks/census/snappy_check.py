"""Local checks for the optional compressed ZeroLang producer input."""
from hashlib import sha256
from struct import pack
import subprocess,tempfile
import numpy as np
import pyarrow as pa
from common import SHARED,ROOT
from guest import COMMAND
from remote_data import natural

IMAGE='fd9e5aa27a54da95593d9ca7f377acc34ddb2bc252a0b07fc91f9d31654c3d77'

def static():
    img=(SHARED/'ingest-snappy').read_bytes()
    assert len(img)==1412 and sha256(img).hexdigest()==IMAGE
    # Compare the actual packed words with the pinned decompressor. Each
    # relocated branch must still reach the same instruction or failure.
    def source(path):
        return bytes.fromhex(''.join(row.split(';')[0] for row in (ROOT/'engine'/path).read_text().splitlines()))
    def word(blob,k):return int.from_bytes(blob[k*4:k*4+4],'little')
    a=source('index/ingest.hex')
    table=source('table-v1.hex')[120:]
    assert img[:96]==a[:96] and img[96:112]==pack('<QQ',len(img),len(img)) and img[112:176]==a[112:176]
    old,new=a[176:],img[176:]
    assert new[:24*4]==old[:24*4] and new[46*4:51*4]==old[46*4:51*4] and new[52*4:156*4]==old[52*4:]
    loc={73:16,1243:16}
    regions=(*range(76,90),*range(1244,1351),*range(1664,1696))
    loc.update({q:156+i for i,q in enumerate(regions)})
    branches=0
    for q in regions:
        k=loc[q]
        x=word(table,q)
        y=word(new,k)
        if q in (1244,1333):
            # Save the link in the consumed header slot.
            assert x-y==29<<10
            continue
        if x&0x7c000000==0x14000000:n,shift=26,0
        elif x&0x7e000000==0x36000000:n,shift=14,5
        elif x&0xff000010==0x54000000 or x&0x7e000000==0x34000000:n,shift=19,5
        else:
            assert x==y
            continue
        def signed(v):
            r=v>>shift&((1<<n)-1)
            return r-(1<<n) if r>>(n-1) else r
        assert (x^y)&~(((1<<n)-1)<<shift)==0 and loc[q+signed(x)]==k+signed(y)
        branches+=1
    assert loc[1695]+1==len(new)//4
    print('Verified',len(regions),'source instructions including',branches,'branch targets')

def run():
    static()
    # File input avoids a duplex pipe stall when the guest emits a large
    # answer before the host has finished sending the following frames.
    def check(data,expected=b'',code=2):
        with tempfile.TemporaryDirectory(dir=SHARED,prefix='frames-test-') as root:
            from pathlib import Path
            base=Path(root)
            (base/'in').write_bytes(data)
            (base/'expected').write_bytes(expected)
            cli=[a for a in COMMAND[:COMMAND.index('bash')] if a!='-i']
            cli+=['bash','-c','''set -eu
                out=$(mktemp)
                trap 'unlink "$out"' EXIT
                status=0
                /tmp/ml32/ingest-snappy < "$1/in" > "$out" || status=$?
                test "$status" = "$2"
                cmp "$out" "$1/expected"''','check','/inputs/census/'+base.name,str(code)]
            subprocess.run(cli,check=True,timeout=30)
    rng=np.random.default_rng(2863)
    codec=pa.Codec('snappy')
    rows=bytearray()
    output=bytearray()
    tests=0
    def add(a,b=None):
        nonlocal tests
        vals=np.asarray(a,dtype='<i4')
        if b is None:b=codec.compress(vals.tobytes(),asbytes=True)
        rows.extend(pack('<II',len(vals),len(b))+b)
        expected=b'ZDK1'+np.unique(vals).astype('<i4').tobytes()
        output.extend(pack('<I',len(expected))+expected)
        tests+=1
    for n in [1,2,3,4,7,8,15,16,17,63,64,65,127,128,129,1024,4095,4096,4097,16384,65537,131072]:
        add(rng.integers(-(1<<31),1<<31,n,dtype=np.int32))
        add(rng.integers(-9,10,n,dtype=np.int32))
        add([-(1<<31)]*n)
    add(np.arange(-65536,65536)[::-1])
    add([0,2**31-1,-2**31,0,-1,1,-2**31])
    # Hand-encoded single-byte history with overlap. The output length
    # must match the caller's count. Also test a four-byte copy offset.
    add([0,0],bytes([8,0,0,13,1]))
    src=np.arange(16385,dtype='<i4').tobytes()
    add(np.r_[np.arange(16385),0],natural(len(src)+4)+bytes([248,3,0,1])+src+bytes([15])+pack('<I',len(src)))
    check(rows,output,0)
    # Empty, incomplete and inconsistent frames must never emit a result.
    for bad in [b'abc',pack('<II',0,1)+b'x',pack('<II',131073,1)+b'x',pack('<II',1,0),
                pack('<II',1,1048577),pack('<II',1,7)+b'x',pack('<II',1,3)+bytes([4,0,0]),
                pack('<II',1,3)+bytes([4,1,1]),pack('<II',1,3)+bytes([7,1,0])]:
        check(bad)
    print(tests,'valid dictionaries matched, 9 invalid frames rejected')

if __name__=='__main__':run()
