"""Reader role. Reuse only verified immutable files in the active snapshot."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import numpy as np
from ice_index import lists
from ice_store import clock,digest
from storage import decode
from ice_limits import DEFAULT,SLOTS,windowed,resident_size

@dataclass
class Resident:
    slot:int
    info:dict
    raw:bytes

def retrieve(w,info):
    key=w.prefix+'index/'+info['hash']+'.idx'
    obj,body=w.read(key,'segment')
    assert obj.sha==info['hash'] and len(body)==info['packed']
    raw=decode(0,info,body,True)
    assert len(list(lists(raw,info['rows'])))==len(info['rows'])
    return raw

def install(w,reader,old,index,epoch,*,budget=DEFAULT):
    resident_size(index,budget)
    if not 0<epoch<1<<46:raise ValueError('invalid install epoch')
    if old and getattr(reader,'active',old) is not old:
        raise ValueError('resident generation is no longer active')
    if epoch<=getattr(reader,'last_epoch',0):raise ValueError('expected a newer generation')
    kept={p:old[p] for p in index.keys()&old.keys()}
    for p,rec in kept.items():
        if rec.info!=index[p]:raise ValueError('changed immutable entry')
    free=sorted(set(range(SLOTS))-{rec.slot for rec in kept.values()})
    paths=sorted(set(index)-kept.keys())
    if len(paths)>len(free):raise ValueError('reader capacity exceeded')
    total=0
    started=clock()
    with ThreadPoolExecutor(max_workers=8) as pool:
        def get(p):return retrieve(w,index[p])
        for slot,path,raw in zip(free[:len(paths)],paths,windowed(pool,get,paths,8),strict=True):
            info=index[path]
            # Any mid-install failure requires recovery. Old slots may
            # already have changed, so do not let a stale handle use them.
            reader.active=None
            reader.last_epoch=epoch
            reader.install(len(info['rows']),raw,slot*32,epoch)
            kept[path]=Resident(slot,info,raw)
            total+=len(raw)
    assert kept.keys()==index.keys()
    reader.active=kept
    reader.last_epoch=epoch
    return kept,dict(loaded=len(paths),resident=len(index)-len(paths),
                     unpacked=total,start=started,end=clock())

def masks(reader,resident,keys):
    if getattr(reader,'active',resident) is not resident:
        raise ValueError('resident generation is no longer active')
    out={}
    for k in keys:
        if not -(1<<31)<=k<1<<31:raise ValueError('expected signed INT32')
        raw=reader.lookup(k)
        out[k]={p:(raw>>(r.slot*32))&((1<<len(r.info['rows']))-1) for p,r in resident.items()}
    return out

def check_probes(resident,masks):
    # Independent lookup check. Compare each ZeroLang hit or miss with
    # the actual set of keys, including the empty result for absent keys.
    result={}
    keys=np.array(list(masks),dtype='<i4')
    for path,rec in resident.items():
        proof=[]
        hits=np.zeros(len(keys),dtype=np.uint64)
        for j,frame in enumerate(lists(rec.raw,rec.info['rows'])):
            ar=np.frombuffer(frame,dtype='<i4',offset=4)
            assert len(ar)>0 and np.all(ar[1:]>ar[:-1])
            pos=np.searchsorted(ar,keys)
            good=(pos<len(ar)) & (ar[np.minimum(pos,len(ar)-1)]==keys)
            hits+=good.astype(np.uint64)<<j
            proof.append(dict(sha=digest(frame),rows=rec.info['rows'][j],count=len(ar)))
        for key,mask in zip(keys,hits,strict=True):
            assert masks[key][path]==int(mask)
        result[path]=proof
    return result
