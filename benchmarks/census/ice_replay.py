"""Read-only network controls. Never update the live catalog or publish during replays."""
import os
from ice_index import publish,read_index,root_key,advance
from ice_catalog import OneTable,descriptors
from ice_guest import guest
from ice_store import BASE,Wire,connect,digest
from common import read,write,now,step
from ice_study import init

ORDER=((1,10),(1,20),(2,20),(2,10),(3,10),(3,20),
       (3,20),(3,10),(2,10),(2,20),(1,20),(1,10),
       (4,10),(4,20),(4,20),(4,10))

class CompareOnly(Wire):
    # Same file and dictionary reads and same packing as the writer.
    # The expected root and every payload must be reproduced exactly.
    def __init__(self,source,expected,snapshot):
        super().__init__(source.ep,source.run,os.environ['ZERODUCK_R2_BUCKET'])
        self.root_key=root_key(self,snapshot)
        self.expected=expected
    def put(self,path,body,kind,previous=None,identical=False):
        if kind=='root':
            assert path==self.root_key and body==self.expected
        elif kind=='segment':
            assert path==self.prefix+'index/'+digest(body)+'.idx'
        else:raise ValueError('not a read-only comparison')

def plan(w):
    t=OneTable(w).load_table()
    snapshots=sorted(t.metadata.snapshots,key=lambda s:s.sequence_number)
    assert [s.sequence_number for s in snapshots]==[1,2,3,4,5]
    orig=descriptors(t,snapshots[0])[0]
    current=orig
    test={}
    for i,s in enumerate(snapshots[1:],1):
        old=read_index(w,t,snapshots[i-1],current)
        current,n=advance(t,snapshots[i-1],current,s)
        assert n==1 and set(current)==set(descriptors(t,s)[0])
        _,root=w.read(root_key(w,s),'root')
        test[i]=(t,s,current,old,root)
    # Skip notifications for the first three replacements. Reconciling
    # from S1 must find exactly the same files as the last snapshot.
    for s in snapshots[2:]:
        latest,hops=advance(t,snapshots[0],orig,s)
        assert hops==s.sequence_number-1
        assert set(latest)==set(test[hops][2])
    return test

def compare(run):
    folder=BASE/run
    path=folder/'concurrency.json'
    if path.exists():raise FileExistsError(path)
    partial=folder/'controls.partial.json'
    trials=read(partial,[])
    with connect(run) as (w,_),guest('build') as builder:
        test=plan(w)
        print('Verified chronological and catch-up snapshot reconstruction')
        for j,(k,fan) in enumerate(ORDER):
            if j<len(trials):
                assert trials[j]['job']==k and trials[j]['fan']==fan
                continue
            t,s,files,old,expected=test[k]
            stage=CompareOnly(w,expected,s)
            step(f'Iceberg · read-only concurrency test {j+1}/{len(ORDER)} · job {k}, {fan} dictionary requests at once')
            result=publish(stage,t,s,files,old,builder,fan=fan)
            r=dict(job=k,fan=fan,elapsed=result['published']-result['start'],stats=stage.stats(),
                   files=result['added'],groups=result['groups'],checked=True,at=now())
            print(j+1,k,fan,round(r['elapsed']/1e9,3),r['stats']['dictionary']['retries'],flush=True)
            trials.append(r)
            write(partial,trials)
        write(path,dict(trials=trials,preparation=w.stats(),hops=[2,3,4]))
        step('Iceberg · all replayed updates matched the original snapshots byte for byte')

if __name__=='__main__':compare(init())
