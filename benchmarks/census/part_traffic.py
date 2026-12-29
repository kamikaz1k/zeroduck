"""A real S4 reader on the same link as a checked S4 to S5 writer replay.

Workload fixed in advance. Each of the six positions is balanced across the
three traffic policies. Never give an S4 answer to an S5 read. S5 fallback
and unindexed controls are measured separately in part_sql.py.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack,nullcontext
from itertools import permutations
from random import Random
from statistics import median
from threading import Event,Lock
from unittest.mock import patch
from common import step,manifest,read,write,now
from guard_baseline import inputs,timed_sql
from guard_private import channel,oracle
from ice_audit import counts
from ice_cache import PageCache,reader
from ice_catalog import descriptors
from ice_guest import guest,page_session
from ice_index import sha
from ice_parts import DirectoryCache,PartitionReader,delta,reconcile,open_directory
from ice_store import clock,connect
from ice_study import init
from ice_traffic import ReadPriority
from part_build import HOME,table_at
from part_replay import Replay
from guest import server
import ice_sql

MODES=('resident','flat','packed')

def run(n=32):
    dest=HOME/f'traffic{n}.json'
    if dest.exists():raise FileExistsError(dest)
    partial=dest.with_suffix('.partial.json')
    blocks=read(partial,[])
    table=manifest()
    cases={c['name']:c for c in table['cases']}
    labels=('rare','new','low')
    keys=[cases[k]['key'] for k in labels]
    _,layouts=inputs()
    truth=oracle(layouts[3],keys)
    step('Shared R2 connection · pinning snapshot 4 for the reader')
    with ExitStack() as stack:
        enter=stack.enter_context
        w,_=enter(connect(init()))
        engine=enter(guest('build'))
        fold=enter(guest('post'))
        resident=enter(guest('read'))
        pages=PageCache(enter(page_session()))
        directory=DirectoryCache.for_guest(enter(page_session()),adaptive=True)
        db=enter(server(table,reuse='move'))
        worker=enter(ThreadPoolExecutor(max_workers=1))
        t,s=table_at(w,4)
        files,_=descriptors(t,s)
        with ThreadPoolExecutor(max_workers=8) as pool:
            items=pool.map(lambda p:ice_sql.metadata(w,files[p]),files)
            meta=ice_sql.Pinned(dict(zip(files,items,strict=True)),files)
        expected={k:{p:truth[k][sha(p)] for p in files} for k in keys}
        views={m:reader(w,t,s,files,resident=resident,cache=pages,namespace=ns)
               for m,ns in [('resident','index'),('flat','pages')]}
        views['packed']=PartitionReader.open(w,t,s,directory,n=n,packed=True)
        prior=open_directory(w,t,s,n,packed=True)
        def lookup(mode,k):
            q=views[mode].lookup(k)
            if mode!='packed':return q
            assert q.snapshot==s.snapshot_id
            return {p:q.masks.get(p,0) for p in files}
        for mode in MODES:
            for k in keys:assert lookup(mode,k)==expected[k]
        def measure(mode,label,epoch):
            q,idx=channel(w),channel(w)
            if mode!='resident':views[mode].w=idx
            a=clock()
            with patch.object(ice_sql,'step',lambda _:None):
                row=timed_sql(ice_sql,lambda k:lookup(mode,k),cases[label],meta.layout,
                              expected,q,db,meta,epoch=epoch)
            b=clock()
            return dict(start=a,end=b,io=counts(q.stats()),index=counts(idx.stats()),
                        mode=mode,epoch=epoch,**row)
        primed=[measure(m,'rare',1+i%2) for i,m in enumerate(MODES)]
        print('Warm index GETs at startup',[(q['mode'],q['index']['GET']) for q in primed],flush=True)
        def rebuild(started,gate):
            raw=channel(w)
            wire=Replay(raw)
            seen=0
            lock=Lock()
            def send(obj,a,b,kind):
                nonlocal seen
                if kind=='dictionary' and not started.is_set():
                    with lock:
                        seen+=1
                        if seen==10:started.set()
                return raw.span(obj,a,b,kind)
            wire.span=send
            tx=gate.wrap(wire) if gate else wire
            a=clock()
            table,target=table_at(tx,5)
            plus,minus,hops=delta(table,s,target)
            assert hops==1
            _,r=reconcile(tx,table,target,n,plus,minus,prior,fold,engine=engine,packed_layout=True)
            b=clock()
            assert r['rebuilt']==1439
            return dict(start=a,end=b,ns=b-a,stats=raw.stats(),io=counts(raw.stats()),
                        groups=r['rebuilt'],outputs=wire.objects,output_bytes=wire.bytes)
        rng=Random(1137)
        orders=list(permutations(('idle','busy','priority')))
        rng.shuffle(orders)
        for lap,order in enumerate(orders):
            tasks=[(m,k,e) for m in MODES for k in ('rare','new') for e in (1,2)]
            rng.shuffle(tasks)
            tasks.insert(6,(MODES[lap%3],'low',lap%2+1))
            if lap<len(blocks):continue
            arms={}
            for phase in order:
                step(f'Shared R2 · snapshot 4 · round {lap+1} of 6 · {phase}')
                gate=ReadPriority() if phase=='priority' else None
                if phase!='idle':
                    started=Event()
                    writer=worker.submit(rebuild,started,gate)
                    if not started.wait(60):
                        if writer.done():writer.result()
                        raise TimeoutError('no dictionary work')
                with gate.reading() if gate else nullcontext():
                    rows=[measure(*task) for task in tasks]
                job=writer.result() if phase!='idle' else None
                arms[phase]=dict(rows=rows,writer=job,gate=gate.metrics() if gate else None)
                print(lap,phase,'prepare ms',round(median(q['prepare'] for q in rows if q['key']!='low')/1e6,1),
                      'writer s',round(job['ns']/1e9,2) if job else None,flush=True)
            blocks.append(dict(order=order,lap=lap,arms=arms))
            write(partial,blocks)
        write(dest,dict(n=n,blocks=blocks,setup=counts(w.stats()),primed=primed,
                        at=now(),cache=directory.metrics(),
                        adaptive=directory.adaptive,pages=directory.pages.metrics(),
                        compressed=directory.compressed.metrics() if directory.compressed else None))
        step('Completed all six shared-connection orders on the packed directory')

if __name__=='__main__':run()
