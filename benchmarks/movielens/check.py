"""Independent PyArrow/numpy checks of all membership bits and randomized probe batches."""
import argparse
import hashlib
import json
import struct
import numpy as np
import pyarrow.parquet as pq
from prepare import TARGET
from live import RESULTS, write
from workload import LABELS

def check(path,count,ids,masks,seed):
    assert ids.ndim==1 and masks.shape==(len(ids),(count+31)//32)
    path.mkdir(parents=True,exist_ok=True)
    width=masks.shape[1]
    records=np.column_stack((ids.astype('<i4').view('<u4'),masks)).astype('<u4')
    raw=struct.pack('<4sIII',b'ZDI1',count,4+4*width,len(ids))+records.tobytes()
    catalog=hashlib.sha256(raw).hexdigest()
    (path/'index.sha256').write_text(catalog+'  actual.zdi\n')
    # Exercise all present keys plus missing keys, signed boundaries and 0..16-key unions.
    rows=np.zeros((len(ids)+1030,17),dtype='<i4')
    rows[:len(ids),0]=1
    rows[:len(ids),1]=ids
    out=np.zeros((len(rows),8),dtype='<u4')
    out[:len(ids),:width]=masks
    rng=np.random.default_rng(seed)
    for i in range(1030):
        t=len(ids)+i
        if i<5:
            keys=[-2**31,-1,0,1,2**31-1][i:i+1]
        else:
            n=i%17
            keys=rng.integers(-2**31,2**31,size=n,dtype='i4')
            if n and len(ids):keys[:n//2+1]=rng.choice(ids,n//2+1)
        rows[t,0]=len(keys)
        rows[t,1:1+len(keys)]=keys
        for k in keys:
            j=np.searchsorted(ids,k)
            if j<len(ids) and ids[j]==k:out[t,:width]|=masks[j]
    (path/'frames').write_bytes(rows.tobytes())
    (path/'probe.sha256').write_text(hashlib.sha256(out.tobytes()).hexdigest()+'  actual.out\n')
    return dict(keys=len(ids),requests=len(rows),catalog=catalog,bytes=len(raw))
def real(name):
    files=sorted((TARGET/name).glob('*.parquet'))
    parts=[np.unique(pq.read_table(p,columns=['movie_id'])['movie_id'].to_numpy()) for p in files]
    ids=np.unique(np.concatenate(parts))
    masks=np.zeros((len(ids),(len(parts)+31)//32),dtype='<u4')
    for i,values in enumerate(parts):masks[np.searchsorted(ids,values),i//32]|=1<<(i%32)
    res=check(TARGET/'audit'/name,len(parts),ids,masks,308)
    assert len(ids)==84_432
    print(name,res,flush=True)
    return res
def synthetic(count):
    path=TARGET/'audit'/f"test{count:03}"
    path.mkdir(exist_ok=True,parents=True)
    rng=np.random.default_rng(100+count)
    oracle={}
    for i in range(count):
        keys=list(map(int,rng.integers(-2**31,2**31,100,dtype='i4')))
        keys += [-2**31,2**31-1,0,0,1,-1,42,i,65536,65535,-65536]
        if i%13==7: keys=[]
        if count==1:keys=[]
        for k in keys:
            oracle[k]=oracle.get(k,0)|(1<<i)
        (path/f'{i:03}.keys').write_text(''.join(f'{k},123\n' for k in keys)+('NULL,3\n' if i%2==0 else ''))
    ids=np.array(sorted(oracle),dtype='<i4')
    width=(count+31)//32
    buf=b''.join(oracle[int(k)].to_bytes(4*width,'little') for k in ids)
    return check(path,count,ids,np.frombuffer(buf,dtype='<u4').reshape((-1,width)),count)
if __name__=='__main__':
    real_checks={k:real(k) for k in ['u32','u128','m32','u1']}
    fixtures={k:synthetic(k) for k in [1,2,7,31,32,33,64,65,127,128,129,255,256]}
    write(TARGET/'audit'/'expected.json',dict(real=real_checks,synthetic=fixtures))
