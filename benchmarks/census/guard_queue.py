"""Replay four actual compacted snapshots as a burst against private R2.

Only writes immutable index pages and queue/ roots, never data or catalog.
Content already present from the sequential control uses conditional reuse.
"""
from threading import Event
from common import step,manifest,write,now
from guard_baseline import HOME,inputs
from guard_private import oracle,short_masks,channel,snapshots
from ice_cache import PageCache,reader
from ice_guest import guest
from ice_queue import Writer,Latest,Superseded
from ice_store import connect,clock
from ice_study import init
from ice_catalog import OneTable
from ice_audit import counts
from ice_sql import mask
from planning import payload

def run():
    out=HOME/'queue.json'
    if out.exists():raise FileExistsError(out)
    _,layouts=inputs()
    cases=manifest()['cases']
    keys=[c['key'] for c in cases]
    key=next(c['key'] for c in cases if c['name']=='low')
    want={i:oracle(layouts[i-1],keys) for i in [1,2,5]}
    with connect(init()) as (w,_),guest('build') as build,guest('post') as post,guest('post') as probe:
        step('Private R2 · prepare snapshot 1 and pin one reader before the compactions arrive')
        chain=list(snapshots(w))
        catalog=channel(w)
        t=OneTable(catalog).load_table()
        chain=[(t,s,files) for _,s,files in chain]
        writer=Writer(w,build,post,namespace='queue')
        writer.restore(t,chain[0][1],namespace='pages')
        cache=PageCache(probe)
        pinned=reader(w,*chain[0],namespace='pages',cache=cache)
        old=pinned.lookup(key)
        assert short_masks(old)==want[1][key]
        ping=channel(w)
        pinned.w=ping
        idle=[]
        for _ in range(48):
            start=clock()
            res=pinned.lookup(key)
            idle.append(clock()-start)
            assert res==old
        entered=Event()
        stages=[]
        def publish(t,s):
            seq=s.sequence_number
            writer.w=ch=channel(w)
            entered.set()
            step(f'Private R2 · update directly to snapshot {seq} while the pinned reader keeps searching')
            value=writer(t,s)
            assert writer.checkpoint.files.keys()==chain[seq-1][2].keys()
            stages.append(dict(seq=seq,hops=value['hops'],stats=ch.stats(),io=counts(ch.stats()),
                               files=value['files'],**value['result']))
            return seq
        busy=[]
        with Latest(publish) as jobs:
            start=clock()
            receipts=[jobs.submit(t,chain[1][1])]
            if not entered.wait(30):raise TimeoutError('writer did not start')
            # Deliberately offer faster than the writer can consume this change.
            for _,s,_ in chain[2:]:receipts.append(jobs.submit(t,s))
            for r in receipts[1:3]:
                try:r.result(10)
                except Superseded:pass
                else:raise AssertionError('intermediate snapshot unexpectedly processed')
            while True:
                ts=clock()
                found=pinned.lookup(key)
                busy.append(clock()-ts)
                assert found==old
                try:
                    last=receipts[-1].result(.25)
                    break
                except TimeoutError:
                    if clock()-start>600*10**9:raise
            assert last==5 and receipts[0].result()==2
            elapsed=clock()-start
        assert not ping.stats()
        reader_stats=channel(w)
        # Independent post-publication verification, including a pinned
        # view of S1 after the new reader evicts its original pages.
        for seq in [2,5]:
            view=reader(reader_stats,*chain[seq-1],namespace='queue',cache=cache)
            for k in keys:assert short_masks(view.lookup(k))==want[seq][k]
        pinned.w=reader_stats
        assert pinned.lookup(key)==old
        frames=[dict(seq=r.sequence,wait=r.ended-r.queued,
                     process=r.ended-r.started if r.started else None) for r in receipts]
        stats=jobs.metrics()
        waiting=payload(layouts[-1],mask(layouts[-1],want[1][key]))
        fresh=payload(layouts[-1],mask(layouts[-1],want[5][key]))
        write(out,dict(elapsed=elapsed,offer=receipts[-1].queued-start,metrics=stats,stages=stages,
            tickets=frames,idle=idle,busy=busy,at=now(),during=counts(ping.stats()),prep=counts(w.stats()),
            verification=counts(reader_stats.stats()),catalog=counts(catalog.stats()),lagged=waiting,current=fresh))
        print('Seconds',round(elapsed/1e9,2),'concurrent queries',len(busy),stats,flush=True)
        print('Stages',[(v['seq'],v['hops'],v['rebuilt'],v['io']) for v in stages])
        step('Two pending builds skipped · recovered all intervening file changes and verified old and new reads')

if __name__=='__main__':run()
