"""Decoded-column frame properties, including validity, tails and rejection."""
from hashlib import sha256
from struct import pack
import numpy as np
from prepare import TARGET
from live import WORK,write
def check():
    assert __debug__
    directory=TARGET/'ingest-test';directory.mkdir(exist_ok=True)
    rng=np.random.default_rng(48657)
    cases=0;rows=0;out=sha256()
    def encode(a,valid):
        return pack('<II',len(a),len(valid))+a.astype('<i4',copy=False).tobytes()+valid
    with (directory/'requests').open('wb') as req:
        def add(a,flags=None):
            nonlocal cases,rows
            cases+=1;rows+=len(a)
            valid=np.packbits(flags,bitorder='little').tobytes() if flags is not None else b''
            req.write(encode(a,valid))
            values=np.unique(a if flags is None else a[flags])
            assert len(values)<=131072
            z=b'ZDK1'+values.astype('<i4',copy=False).tobytes()
            out.update(pack('<I',len(z))+z)
            return values
        edge=np.array([-2**31,2**31-1,0,-1,1,2**31-1,0,256,-65536],np.int32)
        add(edge)
        for b in range(512):add(edge,np.array([bool((b>>i)&1) for i in range(9)]))
        add(np.arange(131071,-1,-1,dtype=np.int32)-65536)
        for n in (0,1,2,7,8,9,15,16,17,31,32,33,127,255,256,257,1023,1024,1025,65535,65536,65537,131071,131072,1048576):
            a=rng.integers(-2**31,2**31,size=n,dtype=np.int32) if n<131073 else rng.choice(edge,n)
            add(a)
            add(a,np.zeros(n,bool))
            add(a,np.ones(n,bool))
            add(a,rng.integers(0,2,n,dtype=np.int8).astype(bool))
        for _ in range(128):
            n=int(rng.integers(5000))
            add(rng.integers(-500,500,n,dtype=np.int32),rng.integers(0,2,n,dtype=np.int8).astype(bool))
        # Reframe all non-null parent sets as one complete input. Compare
        # the expected result to the original concatenated, nullable rows.
        for i in range(64):
            raw=[];valid=[];parents=[]
            for j in range(1+i%16):
                n=0 if (i+j)%13==0 else int(rng.integers(2049))
                a=rng.choice(edge,n) if i%2 else rng.integers(-100,100,n,dtype=np.int32)
                flags=rng.integers(0,2,n,dtype=np.int8).astype(bool)
                if i%7==0:flags[:]=False
                raw.append(a);valid.append(flags);parents.append(add(a,flags))
            whole=add(np.concatenate(raw),np.concatenate(valid))
            rebuilt=add(np.concatenate(parents))
            assert np.array_equal(whole,rebuilt)
    (directory/'expected').write_text(out.hexdigest()+'  actual\n')
    frame=encode(edge,bytes([255,255]))
    bad=[b'x',frame[:5],frame[:8],frame[:-1],pack('<II',1048577,0),pack('<II',8,2),
         pack('<II',0,1),pack('<II',9,1),pack('<II',1,0xffffffff),pack('<II',0xffffffff,1),
         encode(np.arange(131073,dtype=np.int32),b'')]
    for i,b in enumerate(bad):(directory/f'bad{i:02}').write_bytes(b)
    info=dict(frames=cases,rows=rows,merge_pairs=64,invalid=len(bad),output_sha256=out.hexdigest())
    write(WORK/'ingest-oracle.json',info);print(info)
if __name__=='__main__':check()
