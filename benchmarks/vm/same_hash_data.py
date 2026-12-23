"""Existing equal-hash cases, gathered into a single untimed equality fixture."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from struct import pack
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from vector_report import vector
from vector_data import reference


def collisions(row):
    length,n=int(row['length']),int(row['keys'])
    if 'pattern' in row:
        words=np.arange(n,dtype='<u4').view('u1').reshape(n,4)
        unit=words if row['pattern']=='repeat' else np.hstack([words,words[:,::-1]])
        keys=np.tile(unit,(1,(length+unit.shape[1]-1)//unit.shape[1]))[:,:length]
    else:
        width,pos=int(row['width']),int(row['offset'])
        fixed=(np.arange(length,dtype='<u8')*139+7).astype('u1')
        keys=np.broadcast_to(fixed,(n,length)).copy()
        parts=np.arange(n,dtype='<u2').view('u1').reshape(n,2)
        lanes={2:[0,1],4:[0,1,0,1],8:[0,1,1,0,1,0,0,1]}[width]
        keys[:,pos:pos+width]=parts[:,lanes if row['order']=='little' else lanes[::-1]]
    separate=row['reader']=='twin-wide'
    hashes=vector(keys,separate)
    values,which,counts=np.unique(hashes,return_counts=True,return_inverse=True)
    assert len(values)==int(row['hashes'])
    # Keep every collided key for a moving field. Bound the repeated-word
    # holdout by keeping the largest equal-hash set at each width.
    selected=which.ravel()==counts.argmax() if 'pattern' in row else counts[which.ravel()]>1
    groups=defaultdict(list)
    for idx in np.flatnonzero(selected):
        key=keys[idx].tobytes()
        h=reference(key,separate)
        assert h==int(hashes[idx])
        groups[h].append(key)
    assert min(map(len,groups.values()))>=2
    return groups


def build():
    src=Path('benchmarks/results/goal')
    dest=Path('.build/vm-input/same-hash')
    dest.mkdir(exist_ok=True,parents=True)
    keys={}
    manifest=[]
    for filename in ('twin48-buckets','vector48-buckets','twin48-repeated'):
        with (src/f'{filename}.csv').open() as f:
            for row in csv.DictReader(f):
                if row['keys']==row['hashes']:
                    continue
                groups=collisions(row)
                for group in groups.values():
                    for key in group:
                        keys.setdefault(key,len(keys))
                manifest.append((filename,row['reader'],row['length'],len(groups),sum(map(len,groups.values()))))
    assert sum(filename=='twin48-buckets' for filename,*_ in manifest)==1
    assert sum(filename=='vector48-buckets' for filename,*_ in manifest)==48
    assert sum(filename=='twin48-repeated' for filename,*_ in manifest)==7
    k=list(keys)
    assert len(k)>100 and len(k[0])==len(k[1])==128 and k[0]!=k[1]
    assert reference(k[0],True)==reference(k[1],True)
    paths={dest/'expected'}
    with (dest/'expected').open('w') as f:
        print(len(k),len(manifest),sum(g for _,_,_,g,_ in manifest),file=f)
    schema=pa.schema([pa.field('s',pa.binary(),nullable=False),pa.field('n',pa.int64())])
    for shard in range(8):
        names=k if shard==0 else k[shard:]+k[:shard]+k[:shard*2]
        if shard%2:
            names=names[::-1]
        nums=[None if (keys[key]+shard)%19==0 else (keys[key]%7-4)*(1+(shard%3)) for key in names]
        tab=pa.Table.from_arrays([pa.array(names),pa.array(nums)],schema=schema)
        path=dest/f'case-{shard}.parquet'
        pq.write_table(tab,path,compression='snappy' if shard%2 else 'none',use_dictionary=shard>=4,
                       data_page_version='2.0' if shard%4>=2 else '1.0',write_statistics=False)
        assert pq.read_table(path).equals(tab)
        paths.add(path)
    for family in ('vector','twin'):
        path=dest/f'{family}.pairs'
        path.write_bytes(b''.join(pack('<QQ',reference(key,family=='twin'),len(key)) for key in k))
        paths.add(path)
    assert paths==set(dest.glob('*'))
    for path in sorted(paths):
        print(sha256(path.read_bytes()).hexdigest(),path.name,sep='  ')


if __name__=='__main__':
    assert __debug__
    build()
