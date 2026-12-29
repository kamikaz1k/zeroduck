"""Isolate range planning, including admission, from VM and transport noise."""
import argparse,random
from types import SimpleNamespace
from common import manifest,now,write
from guard_baseline import HOME,LocalData,clock,inputs,verified_reference
from guard_private import oracle
from ice_sql import Pinned,prepare

def run(rounds):
    out=HOME/'planner.json'
    if out.exists():raise FileExistsError(out)
    src=manifest()
    cases=src['cases']
    _,layouts=inputs()
    original=verified_reference()
    files=LocalData(src).cache(layouts[0])
    db=SimpleNamespace(nf=len(files))
    raw=oracle(layouts[0],[v['key'] for v in cases])
    start=clock()
    bound=Pinned(files,files)
    admission=clock()-start
    assert bound.layout==layouts[0]
    rows=[]
    rng=random.Random(19182)
    for block in range(-4,rounds):
        for i,c in enumerate(rng.sample(cases,len(cases))):
            choices=raw[c['key']]
            pair={}
            old=new=None
            for mode in (('before','guarded') if (block+i)%2 else ('guarded','before')):
                start=clock()
                if mode=='before':
                    layout=original.mapping(files,files)
                    old=original.plan(layout,original.mask(layout,choices))
                else:
                    _,_,new,_,_=prepare(db,bound,bound,choices)
                pair[mode]=clock()-start
            if c['count']==0:
                assert not new and not any(choices.values())
            else:assert old==new
            if block>=0:
                rows.append(dict(key=c['name'],block=block,before=pair['before'],guarded=pair['guarded'],
                    gets=len(old),after_gets=len(new),volume=sum(b-a for _,a,b in old),
                    after_bytes=sum(b-a for _,a,b in new)))
    write(out,dict(rounds=rounds,admission=admission,at=now(),rows=rows))
    from statistics import median
    for c in cases:
        times=[r for r in rows if r['key']==c['name']]
        print(c['name'],*[round(median(r[k] for r in times)/1e3,1) for k in ('before','guarded')],'µs')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--rounds',type=int,default=160)
    run(p.parse_args().rounds)
