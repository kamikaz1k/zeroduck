"""Real index probes on synthetic file inventories. No invented data-file reads.

Use four synthetic groups per descriptor. Three keys each have exactly n
matches. One hits one bucket, another hits eight, a third hits them all.
A unique extra key per group prevents identical masks from making the
whole experiment collapse to one cached page. Never register synthetic
files with the Iceberg catalog. Only immutable .idx blobs reach storage.
"""
from hashlib import sha256
from statistics import median
from struct import pack
from types import SimpleNamespace as S
from contextlib import nullcontext
import argparse,resource
from common import step,now,read,write
from ice_limits import DEFAULT,CapacityError
from ice_parts import (reconcile,bucket,File,PartitionReader,DirectoryCache,
                       key_for,open_directory)
from ice_guest import guest,page_session
from ice_cache import PageCache
from ice_store import connect,clock,digest
from ice_study import init
from ice_audit import counts
from guard_private import channel
from guard_scale import Store
from part_build import HOME

FILE_BYTES=512_000_000
OFFSETS=(4,128000004,256000004,384000004)
PROFILES={'smoke':(2048,32),'edge':(65536,32),'large':(1953125,512)}
T=S(metadata=S(table_uuid='synthetic-directory-only-v1'))

def filename(i,j,n):
    # Stable, noncompressible surrogate digests with a chosen high prefix.
    base=i*(2**256//n)
    h=int.from_bytes(sha256(pack('<III',i,j,n)).digest(),'big')
    return f'{base+((h%(2**256//n))&~65535)+j:064x}.parquet'

def inventory(total,n):
    for i in range(n):
        names=(filename(i,j,n) for j in range(total//n+int(i<total%n)))
        yield i,{p:File(p,FILE_BYTES,4*4_000_000,OFFSETS) for p in names}

def synthetic(total,n):
    return S(sequence_number=1,snapshot_id=total,manifest_list=f'simulation-{total}-{n}',
             summary={'total-data-files':total,'total-records':total*4*4_000_000,
                      'total-files-size':total*FILE_BYTES})

def batches(paths,n):
    for p in paths:
        i=bucket(p,n)
        j=int(p[-12:-8],16)
        group=(i*65536+j)*4
        buf=bytearray()
        for g in range(4):
            keys=[]
            if not g:
                if i==0 and j<n:keys.append(-3)
                if i%(n//8)==0 and j<n//8:keys.append(-2)
                if not j:keys.append(-1)
            keys.extend((0,group+g+1))
            buf.extend(pack('<I4s'+'i'*len(keys),4+4*len(keys),b'ZDK1',*keys))
        yield p,0,[4_000_000]*4,buf

def expected(key,n):
    if key==-3:items=((0,j) for j in range(n))
    elif key==-2:items=((i,j) for i in range(0,n,n//8) for j in range(n//8))
    elif key==-1:items=((i,0) for i in range(n))
    elif key==1:items=[(0,0)]
    elif key==-4:items=[]
    else:raise ValueError('unknown test case')
    return {filename(i,j,n):1 for i,j in items}

class Blobs:
    """Pin the fake root by content digest outside every real snapshot namespace."""
    def __init__(self,w,s,n,root=None):
        self.w=w
        self.prefix=w.prefix
        self.name=key_for(w,s,n,True)
        self.root=root
        self.span=w.span
    def read(self,k,kind):
        if k==self.name:
            if not self.root:raise FileNotFoundError('no published test root')
            k=self.prefix+'index/'+self.root+'.idx'
            obj,data=self.w.read(k,kind)
            self.length=len(data)
            return obj,data
        return self.w.read(k,kind)
    def put(self,k,data,kind,identical):
        h=digest(data)
        target=self.prefix+'index/'+h+'.idx'
        if not identical or k not in (self.name,target):
            raise ValueError('unexpected synthetic storage request')
        obj=self.w.put(target,data,kind,identical=True)
        if k==self.name:self.root=h
        return obj

def test(w,s,n,root,cache,key):
    q=channel(w) if hasattr(w,'ep') else w
    client=Blobs(q,s,n,root)
    cache.clear()
    before=clock()
    doc=open_directory(client,T,s,n,packed=True)
    view=PartitionReader(client,T,s,n,cache,doc)
    opened=clock()
    warm=[]
    try:hit=view.lookup(key,spent=[1,client.length])
    except CapacityError as exc:
        if not (key==-1 and s.snapshot_id>DEFAULT.files and 'inventory' in str(exc)):raise
        elapsed=clock()-before
        stats=q.stats() if hasattr(q,'stats') else {}
        assert not stats.get('directory')
        return dict(key=key,rejected=True,reason=str(exc),io=counts(stats),stats=stats,ns=elapsed)
    end=clock()
    want=expected(key,n)
    assert hit.masks==want and hit.files.keys()==want.keys()
    assert len(hit.candidates)==len({bucket(p,n) for p in want})
    stats=q.stats() if hasattr(q,'stats') else {}
    io=counts(stats)
    if stats:
        assert io['GET']-io['retries']==hit.reads
        if not io['retries']:assert io['rx']==hit.size
    probe=channel(w) if hasattr(w,'ep') else w
    view.w=Blobs(probe,s,n,root)
    for i in range(12):
        start=clock()
        current=view.lookup(key)
        warm.append(clock()-start)
        assert current.masks==want
        if current.reads and i>=2:break
    return dict(key=key,ns=end-before,open=opened-before,lookup=end-opened,io=io,stats=stats,
                limit=hit.reads,size=hit.size,matches=len(want),parts=len(hit.candidates),
                warm=warm,warm_io=counts(probe.stats()) if hasattr(probe,'stats') else {},
                directories=cache.metrics(),pages=cache.pages.metrics(),rejected=False)

def run(profile,remote):
    total,n=PROFILES[profile]
    s=synthetic(total,n)
    tag='scale-'+profile+('' if remote else '-local')
    out=HOME/(tag+'.json')
    state=HOME/(tag+'.private.json')
    if out.exists():raise FileExistsError(out)
    trial=read(state,{}) if remote else {}
    with (connect(init()) if remote else nullcontext((Store(),None))) as (w,_),guest('post') as fold:
        if not trial:
            client=Blobs(w,s,n)
            last=0
            def progress(done):
                nonlocal last
                if done==total*4 or done>=last+max(1,total//12):
                    step(f'Synthetic index · {done//4:,} of {total:,} descriptors · {n} buckets')
                    last=done
            start=clock()
            doc,metrics=reconcile(client,T,s,n,{}, {},None,fold,initial=inventory(total,n),
                                  source=lambda names:batches(names,n),progress=progress,packed_layout=True)
            elapsed=clock()-start
            assert metrics['added']==total and metrics['rebuilt']==4*total
            assert metrics['fallback']==0 and len(doc['parts'])==n
            stats=w.stats() if remote else {}
            trial=dict(profile=profile,n=n,total=total,groups=total*4,remote=remote,
                       build=elapsed,writer=counts(stats),stats=stats,metrics=metrics,at=now(),
                       root=client.root,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            if remote:write(state,trial)
        root=trial.pop('root')
        rows=[]
        with page_session() as proc:
            cache=DirectoryCache(PageCache(proc))
            for key in (-3,-2,-1,1,-4):
                step(f'Synthetic index · {total:,} descriptors · check key {key}')
                row=test(w,s,n,root,cache,key)
                rows.append(row)
                print(key,'blocked' if row['rejected'] else str(row['parts'])+' partitions',row['io'],
                      round(row['ns']/1e6,1),'ms',round(median(row.get('warm',[0]))/1e6,2),'warm',flush=True)
            if total<=DEFAULT.files:assert not any(r['rejected'] for r in rows)
            else:assert rows[2]['rejected']
            trial['rows']=rows
            trial['rss']=max(trial['rss'],resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
            write(out,trial)
            print('Directory metrics',trial['metrics'],'writer',trial['writer'],flush=True)
    step(f'Validated synthetic keys against {total:,} descriptors')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('profile',choices=list(PROFILES))
    p.add_argument('--remote',action='store_true')
    args=p.parse_args()
    run(args.profile,args.remote)
