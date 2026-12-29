"""Alternating paired regression control. Both paths use the same immutable data."""
import argparse,random
from statistics import median
from unittest.mock import patch
from guard_baseline import (HOME,verified_reference,inputs,reference_cases,
    LocalData,timed_probe,timed_sql)
from common import manifest,write,step,now
from ice_guest import guest
from guest import server
from ice_cache import ResidentReader
from ice_limits import DEFAULT
import ice_sql

def local_view(engine,folder,layout):
    entries={}
    for f in layout['files']:
        p=f['path']
        rows=[g['rows'] for g in layout['groups'][f['first']:f['first']+f['groups']]]
        entries[p]=dict(sha=p,rows=rows,bytes=f['bytes'],index_bytes=(folder/(p+'.lists')).stat().st_size)
    from types import SimpleNamespace
    def fetch(w,info):return (folder/(info['sha']+'.lists')).read_bytes()
    with patch('ice_read.retrieve',fetch):
        return ResidentReader(None,SimpleNamespace(sequence_number=1),dict(entries=entries),engine,None,DEFAULT)

def trial(tag,n,sql_rounds,*,home=HOME):
    out=home/(tag+'.json')
    if out.exists():raise FileExistsError(out)
    legacy=verified_reference()
    folder,layouts=inputs()
    table=manifest()
    cases=table['cases']
    short=[c for c in cases if c['name'] in ('rare','low','new')]
    rng=random.Random(8026)
    rows=[];sql=[]
    for seq in (1,5):
        layout=layouts[seq-1]
        step(f'Paired tests · snapshot {seq} · original and guarded readers')
        with guest('read') as engine:
            view=local_view(engine,folder,layout)
            active=view.active
            expected=reference_cases(engine,active,cases)
            def route(mode):
                if mode=='before' or tag=='noise':return lambda k:legacy.masks(engine,active,[k])[k]
                return view.lookup
            def order(block,i):
                pair=('before','guarded')
                return pair[::-1] if (block+i)%2 else pair
            for block in range(-2,n):
                for c in rng.sample(cases,len(cases)):
                    for mode in order(block,cases.index(c)):
                        m=legacy if mode=='before' or tag=='noise' else ice_sql
                        r=timed_probe(route(mode),c,layout,expected,m.plan,m.mask)
                        if block>=0:rows.append(dict(seq=seq,block=block,mode=mode,**r))
            print(seq,'lookup+plan median µs',
                [median(v['plan'] for v in rows if v['seq']==seq and v['mode']==m)/1e3 for m in order(0,0)],flush=True)
            if seq==1:
                source=LocalData(table)
                cache=source.cache(layout)
                offsets=ice_sql.Pinned(cache,cache)
                strategy={'bounded':'link','plans':'move'}.get(tag,False)
                with server(table,reuse=strategy) as db,patch.object(legacy,'step',lambda s:None),patch.object(ice_sql,'step',lambda s:None):
                    for block in range(-1,sql_rounds):
                        if block%4==0:step(f'Fast SQL checks · pair {block+1} of {sql_rounds} · both engines')
                        for c in rng.sample(short,len(short)):
                            for mode in order(block,short.index(c)):
                                module=legacy if mode=='before' or tag=='noise' else ice_sql
                                data=cache if module is legacy else offsets
                                r=timed_sql(module,route(mode),c,layout,expected,source,db,data,1+block//2%2)
                                if block>=0:sql.append(dict(block=block,mode=mode,**r))
    write(out,dict(probes=rows,sql=sql,rounds=n,sql_rounds=sql_rounds,at=now()))
    step('Paired comparison complete · all result rows and range volumes agree')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('tag',choices=['initial','tuned','final','confirm','noise','bounded'])
    p.add_argument('--rounds',type=int,default=64)
    p.add_argument('--sql-rounds',type=int,default=12)
    a=p.parse_args()
    trial(a.tag,a.rounds,a.sql_rounds)
