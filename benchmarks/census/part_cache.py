"""Paired R2 read mixes at equal decoded bytes. Vary the slot count only."""
from random import Random
import argparse
from common import manifest,read,write,step,now
from guard_baseline import inputs
from guard_private import channel,oracle
from ice_audit import counts
from ice_limits import DEFAULT
from ice_parts import DirectoryCache,PartitionReader,open_directory
from ice_store import clock,connect
from ice_guest import page_session
from ice_study import init
from part_build import HOME,check,table_at
from part_scale import T,Blobs,expected,synthetic,PROFILES

def run(mixed=False,adaptive=False):
    dest=HOME/('adaptive32.json' if adaptive else 'mixed32.json' if mixed else 'slots32.json')
    if dest.exists():raise FileExistsError(dest)
    partial=dest.with_suffix('.partial.json')
    trace=read(partial,[])
    _,layouts=inputs()
    cases={c['name']:c['key'] for c in manifest()['cases']}
    sets=['edge','s1','s5','large']
    ref={i:oracle(layouts[i-1],cases.values()) for i in (1,5)}
    with connect(init()) as (w,_),page_session() as proc:
        for lap in range(2):
            for name in (sets if not lap else sets[::-1]):
                j=sets.index(name)
                if any(r['lap']==lap and r['profile']==name for r in trace):continue
                trial=dict(lap=lap,profile=name,rows=[])
                scale=name in ('edge','large')
                if scale:
                    total,n=PROFILES[name]
                    root=read(HOME/('scale-'+name+'.private.json'),{})['root']
                    t,s=T,synthetic(total,n)
                    key_for={'spread':-1 if name=='edge' else -2}
                    want=expected(key_for['spread'],n)
                else:
                    n=32
                    seq=int(name[-1])
                    t,s=table_at(w,seq)
                    key_for=cases
                labels=list(key_for)
                Random(38+lap).shuffle(labels)
                trial['labels']=labels
                modes=(256,'adaptive') if adaptive else (256,'split') if mixed else (64,256)
                for mode in (modes if (lap+j)%2==0 else modes[::-1]):
                    slots=256 if mode in ('adaptive','split') else mode
                    extra=2<<20 if mode=='split' else 0
                    title='adaptive' if mode=='adaptive' else 'compressed + decoded' if extra else f'{slots} page slots'
                    step(f'R2 cache test · {name} · {title} · same 4 MiB')
                    cache=DirectoryCache.for_guest(proc,DEFAULT if slots==64 else None,
                                                   compressed=extra,adaptive=mode=='adaptive')
                    assert cache.budget.pages==slots and cache.budget.cache+extra==4<<20
                    def fresh():
                        ch=channel(w)
                        return ch,Blobs(ch,s,n,root) if scale else ch
                    head,q=fresh()
                    doc=open_directory(q,t,s,n,packed=True)
                    view=PartitionReader(q,t,s,n,cache,doc)
                    results=[]
                    activated=None
                    peak=0
                    # Same order for the first visit and each repeat.
                    for turn in range(9 if scale else 4):
                        for label in labels:
                            raw,view.w=fresh()
                            k=key_for[label]
                            start=clock()
                            item=view.lookup(k)
                            elapsed=clock()-start
                            if cache.adaptive:
                                if not cache.compressed:peak=cache.pages.peak
                                else:
                                    if activated is None:activated=len(results)
                                    # Guest peak before repartitioning and the
                                    # post-change encoded peak are disjoint.
                                    cap=cache.pages.budget.cache
                                    assert cap+cache.compressed.limit==4<<20
                                    peak=max(cache.pages.peak,cap+cache.compressed.peak)
                                assert peak<=4<<20
                            if scale:assert item.masks==want
                            else:check(item,layouts[seq-1],ref[seq][k])
                            io=counts(raw.stats())
                            assert item.reads==io['GET']-io['retries']
                            if not io['retries']:assert item.size==io['rx']
                            results.append(dict(turn=turn,key=label,ns=elapsed,io=io))
                    metrics=dict(slots=slots,root=counts(head.stats()),probes=results,
                                 pages=cache.pages.metrics(),directory=cache.metrics())
                    if extra:
                        metrics['compressed']=cache.compressed.metrics()
                        assert metrics['compressed']['peak']+metrics['pages']['peak']<=4<<20
                    elif cache.adaptive:
                        metrics['adaptive']=dict(activation=activated,upper=peak,
                            encoded=cache.compressed.metrics() if cache.compressed else None)
                    trial['rows'].append(metrics)
                    print(lap,name,title,cache.pages.metrics(),'repeat GETs',
                          sum(r['io']['GET'] for r in results if r['turn']),flush=True)
                    cache.pages.close()
                trace.append(trial)
                write(partial,trace)
        write(dest,dict(rows=trace,setup=counts(w.stats()),at=now()))
    step('Checked repeated and mixed lookups under the same 4 MiB bound')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    opt=p.add_mutually_exclusive_group()
    opt.add_argument('--mixed',action='store_true')
    opt.add_argument('--adaptive',action='store_true')
    run(**vars(p.parse_args()))
