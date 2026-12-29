"""Matched-cadence, no-data-cache comparison against a live private R2 rebuild.

Alternate reader order and look up all six signed IDs across three independent
readers. The experiment redoes the S1 -> S5 job without moving the catalog.
Every would-be upload must match the immutable object already present.
"""
from concurrent.futures import ThreadPoolExecutor
import argparse
from itertools import permutations
from time import sleep
import random
from common import step,manifest,write,now
from guard_baseline import HOME,inputs,clock
from guard_private import snapshots,channel,oracle,short_masks
from ice_audit import counts
from ice_store import connect,digest
from ice_guest import guest,page_session
from ice_cache import PageCache,reader
from ice_pages import build_pages,open_root
from ice_study import init

class Repeat:
    def __init__(self,w):
        self.prefix=w.prefix
        self.head=w.head
        self.span=w.span
    def put(self,path,data,kind,identical):
        assert identical and kind=='postings'
        obj=self.head(path,kind)
        assert obj.sha==digest(data) and obj.size==len(data)
        return obj

def run(tag='load',period=.15):
    path=HOME/(tag+'.json')
    if path.exists():raise FileExistsError(path)
    step('Reader contention · prime three independent readers and check all six IDs')
    cases=manifest()['cases']
    _,layouts=inputs()
    keys=[c['key'] for c in cases]
    want=oracle(layouts[0],keys)
    with connect(init()) as (w,_),guest('read') as mem,guest('post') as legacy,page_session() as single,guest('build') as build,guest('post') as folder:
        chain=list(snapshots(w))
        first=chain[0]
        target=chain[-1]
        baseline=open_root(w,*first,namespace='pages')
        expected=open_root(w,*target,namespace='pages')
        views={}
        prime={}
        rng=random.Random(217)
        for mode,engine in [('resident',mem),('many',legacy),('one',single)]:
            start=clock()
            q=channel(w)
            args=dict(resident=engine) if mode=='resident' else dict(namespace='pages',cache=PageCache(engine))
            v=reader(q,*first,**args)
            for k in keys:assert short_masks(v.lookup(k))==want[k]
            prime[mode]=dict(elapsed=clock()-start,io=counts(q.stats()))
            views[mode]=v
        idle=channel(w)
        for mode in ['many','one']:views[mode].w=idle
        rows=[]
        orders=list(permutations(views))
        def block(phase,trial):
            order=orders.copy()
            rng.shuffle(order)
            for i,c in enumerate(rng.sample(cases,len(cases))):
                begin=clock()
                times={}
                for mode in order[i]:
                    k=c['key']
                    start=clock()
                    v=views[mode].lookup(k)
                    times[mode]=clock()-start
                    assert short_masks(v)==want[k]
                rows.append(dict(phase=phase,order=order[i],block=trial,key=c['name'],ns=times))
                sleep(max(0,period-(clock()-begin)/1e9))
        def rebuild(q):
            start=clock()
            doc,info=build_pages(Repeat(q),*target,baseline,folder,engine=build)
            done=clock()
            assert doc==expected
            return dict(ns=done-start,start=start,end=done,io=counts(q.stats()),**info)
        step('Reader contention · equal spacing with no writer')
        for i in range(12):block('before',i)
        step('Reader contention · reading while rebuilding the 3.60 GB replacement on R2')
        with ThreadPoolExecutor(max_workers=1) as pool:
            active=pool.submit(rebuild,channel(w))
            i=0
            while not active.done():
                block('during',i)
                i+=1
            update=active.result()
        step('Reader contention · repeat at the same cadence after the writer drains')
        for i in range(12):block('after',i)
        assert not idle.stats()
        print('Prime',prime)
        print('Writer and blocks',update,len([r for r in rows if r['phase']=='during'])//6)
        write(path,dict(update=update,rows=rows,prime=prime,period=period,at=now(),prep=counts(w.stats()),
                        warm=counts(idle.stats()),peak=views['one'].cache.metrics()))
        step('Compared all six IDs before, during and after a private rebuild with no warm index downloads')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--tag',choices=['load','repeat'],default='repeat')
    run(p.parse_args().tag)
