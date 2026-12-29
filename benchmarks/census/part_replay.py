"""Matched updates. Fresh R2 input every time, every would-be PUT verified."""
from itertools import permutations
from threading import Lock
from common import manifest,read,write,step,now
from guard_private import channel,snapshots,short_masks,oracle
from guard_baseline import inputs
from ice_index import advance
from ice_pages import update
from ice_parts import PartitionReader,DirectoryCache,delta,reconcile,open_directory
from ice_cache import reader,PageCache
from ice_guest import guest,page_session
from ice_study import init
from ice_store import connect,digest,clock
from ice_audit import counts
from part_build import HOME,check,table_at

class Replay:
    def __init__(self,w):
        self.w=w
        self.objects=self.bytes=0
        self.mutex=Lock()
    def __getattr__(self,name):return getattr(self.w,name)
    def put(self,k,b,kind,identical):
        if kind not in ('root','part_root','directory','postings') or not identical:
            raise ValueError('unexpected output')
        obj=self.w.head(k,'would_put')
        if obj.size!=len(b) or obj.sha!=digest(b):raise ValueError('different output from replay')
        with self.mutex:
            self.objects+=1
            self.bytes+=len(b)
        return obj

def schedule():
    # Each of the two rewrite sizes sees all six orders of three layouts.
    for lap,order in enumerate(permutations(('flat','parts','packed'))):
        small=lap%3+2
        for seq in ((small,5) if lap%2 else (5,small)):
            for mode in order:yield lap,seq,mode

def run(n=32):
    dest=HOME/f'replay{n}.json'
    partial=dest.with_suffix('.partial.json')
    if dest.exists():raise FileExistsError(dest)
    rows=read(partial,[])
    _,layouts=inputs()
    key=next(c['key'] for c in manifest()['cases'] if c['name']=='low')
    truth=[oracle(l,[key])[key] for l in layouts]
    with connect(init()) as (w,_),guest('build') as engine,guest('post') as fold,page_session() as proc:
        history=list(snapshots(w))
        cache=DirectoryCache(PageCache(proc))
        for lap,seq,mode in schedule():
            if any((r['lap'],r['seq'],r['mode'])==(lap,seq,mode) for r in rows):continue
            step(f'R2 update comparison · order {lap+1}/6 · change {seq-1} · {mode}')
            packed=mode=='packed'
            target=seq-1
            t,base,files=history[target-1]
            cache.clear()
            if mode=='flat':
                view=reader(w,t,base,files,cache=cache.pages,namespace='pages')
                assert short_masks(view.lookup(key))==truth[target-1]
                prior=view.doc
            else:
                prior=open_directory(w,t,base,n,packed=packed)
                view=PartitionReader(w,t,base,n,cache,prior)
                check(view.lookup(key),layouts[target-1],truth[target-1])
            raw,q=channel(w),channel(w)
            build=Replay(raw)
            start=clock()
            table,s=table_at(raw,seq)
            if mode=='flat':
                live,hops=advance(table,base,files,s)
                discovery=clock()
                update(build,table,s,live,prior,engine,fold,force=True,namespace='pages')
                published=clock()
                loaded=reader(q,table,s,live,cache=cache.pages,namespace='pages')
                res=loaded.lookup(key)
                ready=clock()
                assert live.keys()==history[target][2].keys()
                assert short_masks(res)==truth[target]
            else:
                plus,minus,hops=delta(table,base,s)
                discovery=clock()
                doc,stats=reconcile(build,table,s,n,plus,minus,prior,fold,
                                    engine=engine,packed_layout=packed)
                published=clock()
                loaded=PartitionReader.open(q,table,s,cache,n=n,packed=packed)
                res=loaded.lookup(key)
                ready=clock()
                check(res,layouts[target],truth[target])
            assert hops==1
            spend=counts(raw.stats())
            assert not spend['PUT'] and build.objects==raw.stats()['would_put']['HEAD']-raw.stats()['would_put']['retries']
            row=dict(seq=seq,mode=mode,lap=lap,discover=discovery-start,build=published-discovery,
                     published=published-start,lookup=ready-published,visible=ready-start,
                     outputs=build.objects,output_bytes=build.bytes,stats=raw.stats(),
                     io=spend,reader=counts(q.stats()),at=now())
            rows.append(row)
            print(lap,seq,mode,round(row['visible']/1e9,3),row['io'],row['reader'],flush=True)
            write(partial,rows)
        write(dest,dict(rows=rows,setup=counts(w.stats()),at=now(),n=n))
        step('All matched R2 replays reproduced the published bytes and verified the first lookup')

if __name__=='__main__':run()
