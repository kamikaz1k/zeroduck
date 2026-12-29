"""Measure shared bandwidth and SQL latency on the pinned private table.

One read stream, one independent writer, six orders of the three conditions.
Both engines receive the same fresh ranges within a trial. The replay uses
only GET and HEAD against existing data and verifies the would-be uploads.
"""
from concurrent.futures import ThreadPoolExecutor
from itertools import permutations
from threading import Event,Lock
from contextlib import nullcontext
from unittest.mock import patch
from random import Random
from statistics import median
import argparse
from guard_baseline import HOME,clock,inputs,timed_sql
from guard_private import snapshots,channel,oracle
from guard_load import Repeat
from ice_audit import counts
from ice_guest import guest,page_session
from ice_traffic import ReadPriority
from ice_index import sha
from ice_store import connect
from ice_pages import open_root,build_pages
from ice_cache import PageCache,reader
from ice_study import init
from common import manifest,step,write,now,read
from guest import server
import ice_sql

def run(fan=10,priority=False,repeat=False):
    if repeat and not priority:raise ValueError('repeat requires the priority comparison')
    name='priorityRepeat' if repeat else 'priority' if priority else 'shared'+str(fan)
    path=HOME/(name+'.json')
    partial=HOME/(name+'.partial.json')
    if path.exists():raise FileExistsError(path)
    blocks=read(partial,[])
    layout=manifest()
    cases={c['name']:c for c in layout['cases']}
    _,versions=inputs()
    step('Shared R2 link · warming both indexes on snapshot 1')
    with connect(init()) as (w,_),guest('read') as resident,page_session() as pages,guest('build') as build, \
            guest('post') as fold,server(layout) as db,ThreadPoolExecutor(max_workers=1) as writer:
        chain=list(snapshots(w))
        t,s,files=chain[0]
        root=open_root(w,t,s,files,namespace='pages')
        wanted=open_root(w,*chain[-1],namespace='pages')
        with ThreadPoolExecutor(max_workers=8) as pool:
            meta=ice_sql.Pinned(dict(zip(files,pool.map(lambda p:ice_sql.metadata(w,files[p]),files),strict=True)),files)
        keys=[cases[k]['key'] for k in ('rare','new','low')]
        truth=oracle(versions[0],keys)
        expected={k:{p:d[sha(p)] for p in files} for k,d in truth.items()}
        cache=PageCache(pages)
        views={m:reader(w,t,s,files,resident=resident,cache=cache,namespace=ns)
               for m,ns in [('resident','index'),('paged','pages')]}
        for v in views.values():
            for k in keys:assert v.lookup(k)==expected[k]
        warm=channel(w)
        views['paged'].w=warm
        for k in keys:assert views['paged'].lookup(k)==expected[k]
        assert not warm.stats()
        def get_data(mode,label,epoch):
            q=channel(w)
            with patch.object(ice_sql,'step',lambda _:None):
                start=clock()
                r=timed_sql(ice_sql,views[mode].lookup,cases[label],meta.layout,expected,q,db,meta,epoch=epoch)
                end=clock()
            assert not warm.stats()
            return dict(mode=mode,epoch=epoch,start=start,end=end,io=counts(q.stats()),**r)
        primes=[get_data('paged','rare',1),get_data('resident','rare',2)]
        def rebuild(q,signal,gate):
            start=clock()
            replay=Repeat(q)
            if priority:
                # Start both paired SQL arms on the tenth dictionary request,
                # after the writer is already using the shared connection.
                lock=Lock()
                seen=0
                send=replay.span
                def announce(obj,a,b,kind):
                    nonlocal seen
                    if kind=='dictionary' and not signal.is_set():
                        with lock:
                            seen+=1
                            if seen>=fan:signal.set()
                    return send(obj,a,b,kind)
                replay.span=announce
                if gate:replay=gate.wrap(replay)
            else:signal.set()
            doc,m=build_pages(replay,*chain[-1],root,fold,engine=build,fan=fan)
            end=clock()
            assert doc==wanted
            return dict(start=start,end=end,ns=end-start,groups=m['rebuilt'],io=counts(q.stats()))
        rng=Random(21179 if repeat else 3198)
        configs=list(permutations(('read','both','priority' if priority else 'write')))
        rng.shuffle(configs)
        for lap,order in enumerate(configs):
            # Match SQL order, ID, index and position between paired arms.
            tasks=[(m,k,1+(i+lap)%2) for m in views for k in ('rare','new') for i in range(4)]
            rng.shuffle(tasks)
            tasks.insert(4,('paged' if lap%2 else 'resident','low',1+lap%2))
            if lap<len(blocks):continue
            arms={}
            for phase in order:
                step(('Repeat' if repeat else 'Shared link')+f' · round {lap+1} of 6 · '+dict(read='SQL alone',write='writer alone',
                     both='SQL and writer together',priority='SQL with priority over background reads')[phase])
                rows=[]
                gate=ReadPriority() if phase=='priority' else None
                if phase!='read':
                    start=Event()
                    handle=writer.submit(rebuild,channel(w),start,gate)
                    if not start.wait(30):
                        if handle.done():handle.result()
                        raise TimeoutError('writer did not start')
                if phase!='write':
                    with gate.reading() if gate else nullcontext():
                        for task in tasks:rows.append(get_data(*task))
                work=handle.result() if phase!='read' else None
                arms[phase]=dict(queries=rows,work=work)
                if gate:arms[phase]['admission']=gate.metrics()
                print(lap,phase,'queries',len(rows),'fully concurrent',sum(r['end']<=work['end'] for r in rows) if work else 0,
                      'short median ms',round(median(r['prepare'] for r in rows if r['key']!='low')/1e6,1) if rows else 0,
                      'writer s',round(work['ns']/1e9,3) if work else 0,flush=True)
            blocks.append(dict(lap=lap,order=order,arms=arms))
            write(partial,blocks)
        write(path,dict(fan=fan,blocks=blocks,at=now(),setup=counts(w.stats()),primed=primes,
                        warm=counts(warm.stats()),cache=cache.metrics()))
    step('Completed all six orders of the shared network and SQL checks')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--priority',action='store_true')
    parser.add_argument('--repeat',action='store_true',help='second balanced ordering of the unchanged priority policy')
    args=parser.parse_args()
    run(priority=args.priority,repeat=args.repeat)
