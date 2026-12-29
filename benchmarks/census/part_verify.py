"""Independent, exhaustive check of the small real snapshot indexes on R2.

Read all published bytes into an isolated verifier. Decode ZDI1 with NumPy
rather than the guest reader. Compare every live mask bit with the retained
source lists and the committed Iceberg descriptors. No synthetic SQL.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pyarrow as pa
from common import step,manifest,read,write,now
from guard_baseline import inputs
from guard_private import channel
from ice_audit import counts
from ice_store import connect,digest
from ice_catalog import descriptors
from ice_index import sha
from ice_limits import DEFAULT
from ice_population import membership,inputs as references
from ice_cache import compile_node
from ice_pages import file_id,HEADER
from ice_parts import open_directory,load_child
from ice_study import init
from part_build import HOME,table_at

class Materialized:
    def __init__(self,ch):
        self.w=ch
        self.prefix=ch.prefix
        self.bodies={}
    def capture(self,items):
        def full(k):return self.w.read(k,'verify')
        missing=sorted(set(items)-self.bodies.keys())
        with ThreadPoolExecutor(max_workers=6) as pool:
            for k,row in zip(missing,pool.map(full,missing),strict=True):
                obj,b=row
                assert digest(b)==obj.sha and obj.size==len(b)
                self.bodies[k]=row
    def read(self,k,kind):return self.bodies[k]
    def span(self,obj,a,b,kind):
        seen,body=self.bodies[obj.key]
        assert obj==seen
        return body[a:b]

def verify(m,t,s,doc,files,layout,truth,n):
    from ice_parts import child_key,extent
    parts={int(k):d for k,d in doc['parts'].items()}
    m.capture(extent(m,d,i)[0].key if 'physical' in d else child_key(m,d) for i,d in parts.items())
    children={}
    all_files={}
    objects=set()
    def plan(node):
        _,pages,_,_=compile_node(m,node,None)
        objects.update(obj.key for obj,p in pages)
        return pages
    for i,d in parts.items():
        _,members,child=load_child(m,t,s,n,i,d,DEFAULT)
        assert not all_files.keys()&members.keys()
        all_files.update(members)
        children[i]=child
        for node in child['stripes']+child.get('routes',[]):plan(node)
    assert all_files.keys()==files.keys()
    for p,f in files.items():assert file_id(f)==file_id(all_files[p])
    for node in doc['routes']:plan(node)
    m.capture(objects)
    features=truth.shape[1]
    def block(node):
        masks=np.zeros((features,node['n']),dtype=bool)
        pages=plan(node)
        last=-1
        for obj,p in pages:
            lo,hi,offset,length,size,check=p
            body=m.span(obj,offset,offset+length,'verify')
            assert digest(body)==check and last<lo<=hi<features
            raw=pa.Codec('zstd').decompress(body,size,asbytes=True)
            magic,groups,width,count=HEADER.unpack_from(raw)
            assert magic==b'ZDI1' and groups==node['n'] and width==4+4*((groups+31)//32)
            data=np.frombuffer(raw,offset=16,dtype=np.uint8).reshape(count,width)
            keys=data[:,:4].copy().view('<i4').ravel()
            assert keys[0]==lo and keys[-1]==hi and np.all(np.diff(keys)>0)
            bits=np.unpackbits(data[:,4:],axis=1,bitorder='little')
            assert not np.any(bits[:,groups:]) and np.all(bits[:,:groups].any(axis=1))
            masks[keys,:]=bits[:,:groups]
            last=hi
        return masks
    candidates=np.zeros((features,n),dtype=bool)
    live=np.zeros_like(candidates)
    for node in doc['routes']:
        masks=block(node)
        for slot,i in node['members']:candidates[:,i]|=masks[:,slot]
    records={f['path']:f for f in layout['files']}
    assert len(records)==len(all_files)
    tested=np.zeros(len(truth),dtype=np.uint8)
    for i,child in children.items():
        h=parts[i]
        if h['epochs'] is None:candidates[max(0,h['lo']):min(features,h['hi']+1),i]=True
        routed={}
        for node in child.get('routes',[]):
            masks=block(node)
            for j,slot,_ in node['members']:routed[j]=masks[:,slot]
        for j,node in enumerate(child['stripes']):
            masks=block(node)
            for path,first,slot,count in node['parts']:
                start=records[sha(path)]['first']+first
                tested[start:start+count]+=1
                actual=masks[:,slot:slot+count]
                assert np.array_equal(actual.T,truth[start:start+count])
                present=actual.any(axis=1)
                if j in routed:assert not np.any(present&~routed[j])
                live[:,i]|=present
    assert np.all(tested==1)
    assert not np.any(live&~candidates)
    present=live.any(axis=1)
    matches=live.sum(axis=1)
    opened=candidates.sum(axis=1)
    excess=opened-matches
    return dict(files=len(files),groups=len(tested),features=features,present=int(present.sum()),
                tested=int(truth.size),false_negative=0,wrong=0,parts=len(parts),
                over=int((excess>0).sum()),extra=int(excess.sum()),extra_max=int(excess.max()),
                all=int((matches==len(parts)).sum()),median=float(np.median(matches[present])),
                histogram=[[int(a),int(b),int(c)] for (a,b),c in sorted(Counter(zip(matches,opened)).items())])

def run(n=32):
    path=HOME/f'verify{n}.json'
    if path.exists():raise FileExistsError(path)
    plans,layouts=inputs()
    l=manifest()
    refs=references(plans.parent,l)
    results=[]
    with connect(init()) as (w,_):
        for i,layout in enumerate(layouts,1):
            ch=channel(w)
            t,s=table_at(ch,i)
            files,_=descriptors(t,s)
            truth=membership(plans,layout,refs,l['input']['features'])
            baseline=None
            for packed in (False,True):
                step(f'Checking every live mask bit · snapshot {i} of 5 · '+('packed' if packed else 'separate objects'))
                q=channel(w)
                doc=open_directory(q,t,s,n,packed=packed)
                m=Materialized(q)
                summary=verify(m,t,s,doc,files,layout,truth,n)
                if baseline is None:baseline=summary
                else:assert summary==baseline
                results.append(dict(seq=i,packed=packed,io=counts(q.stats()),data=summary))
                print(i,packed,{k:v for k,v in summary.items() if k!='histogram'},flush=True)
            results[-1]['iceberg']=counts(ch.stats())
        write(path,dict(rows=results,at=now(),n=n))
    step('Exhaustively verified every key and group on both directory layouts')

if __name__=='__main__':run()
