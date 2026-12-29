"""Isolate the most recent partition from the large, unchanged base.

Same disjoint MovieLens rows in 64 appends or 4 compaction outputs.
The two engines get identical, version-checked data at each coverage.
"""
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
import argparse, random, tempfile

import numpy as np
import pyarrow.parquet as pq

from live import RESULTS, WORK, read, write, now
from prepare import GROUP, TARGET, digest
from remote_data import Case, HERE, source, add_frame
from remote_guest import build, guest, install
from remote_store import Transport
from remote_run import progress, do_query
from remote_audit import summarize

LAYOUTS={'append':(0,1,5,10,50,64),'merged':(0,1,4)}
BANDS=('one','latest','some','many')
OBSERVATIONS=RESULTS/'remote-controls'/'movie-partition.json'

def fixtures(root,refresh=False,*,include_ratings=False):
    """Check disjointness and both columns against the original CSV projection."""
    manifest=TARGET/'stream'/'check'
    assert digest(manifest)==read(RESULTS/'stream-input.json',{})['check_sha256']
    listed=[s.split() for s in manifest.read_text().splitlines()]
    gold=read(WORK/'stream-gold.json',{})['parts']
    low=28*8*GROUP
    movies,ratings=[np.load(WORK/(name+'.npy'),mmap_mode='r')[low:low+4*GROUP]
                    for name in ('movie_id','rating_x2')]
    assert len(movies)==len(ratings)==500004 and movies.min()>0
    positions=[28+j*17+k for j in range(4) for k in range(16)]
    if not refresh:positions.extend(28+j*17+16 for j in range(4))
    sources=[];expected=[]
    masks=np.zeros(int(movies.max())+1,dtype=np.uint64)
    merged=np.zeros(len(masks),dtype=np.uint8)
    offset=0
    with (root/'frames').open('xb') as out:
        for j,k in enumerate(positions):
            if j==64:
                assert offset==len(movies)
                offset=0
            sha,name=listed[k]
            obj=source(TARGET/name,j,sha,(1,) if refresh and not include_ratings else (1,2))
            assert len(obj.spans)==1
            table=pq.read_table(obj.path,columns=['movie_id','rating_x2'],use_threads=False)
            end=offset+len(table)
            keys=table[0].to_numpy()
            assert np.array_equal(movies[offset:end],keys) and np.array_equal(ratings[offset:end],table[1].to_numpy())
            if j<64:masks[np.unique(keys)]|=np.uint64(1<<j)
            else:merged[np.unique(keys)]|=np.uint8(1<<(j-64))
            offset=end
            add_frame(out,keys)
            sources.append(obj)
            expected.append(gold[k]['sha'])
    assert offset==len(movies)
    if not refresh:
        compressed=np.zeros_like(merged)
        for j in range(4):
            compressed|=(((masks>>(16*j)) & 65535)!=0).astype(np.uint8)<<j
        assert np.array_equal(compressed,merged)
    freq=np.array([int(m).bit_count() for m in masks])
    choices={'one':(freq==1)&(masks!=1<<63),'latest':masks==1<<63,
             'some':(freq>=8)&(freq<=16),'many':freq>=48}
    cases={'append':[],'merged':[]}
    for band,eligible in choices.items():
        ids=sorted(map(int,np.flatnonzero(eligible)),key=lambda k:sha256(f'partition/42/{k}'.encode()).digest())
        assert len(ids)>=2
        for key in ids[:2]:
            match=movies==key
            answer=f'{int(match.sum())},{int(ratings[match].sum())}'
            for layout,sizes in LAYOUTS.items():
                if layout=='merged' and refresh:continue
                tiny=layout=='append'
                active=tuple(range(64) if tiny else range(64,68))
                hits=int((masks if tiny else merged)[key])
                assert hits>0
                known={str(k):(1<<(len(active)-k))-1 for k in sizes}
                cases[layout].append(Case(band,key,answer,active,hits,known))
    return sources,cases,expected

def order():
    rng=random.Random(244271)
    keys=list(range(8))
    rng.shuffle(keys)
    for case in keys:
        states=[(l,k) for l,v in LAYOUTS.items() for k in ['scan',*map(str,v)]]
        rng.shuffle(states)
        for j,(layout,lag) in enumerate(states):
            for engine in ('DZ' if (case+j)%2 else 'ZD'):
                yield layout,case,lag,engine

def experiment(data,layout):
    return dict(dataset=layout,route=data['route'],lag_unit='files',passes=1,
                queries=8,setup=data['setup'],objects=data['objects'],runs=data['panels'][layout])

def audit(data):
    assert data['route'] in ('r2','local') and data['workers']==4
    assert data['rows']==500004 and data['index']['vectors']==68
    assert data['setup']['gets']-data['setup']['retry']==136
    assert len(data['spans'])==68 and all(0<n<1500000 for n in data['spans'])
    if data['route']=='r2':assert data['objects']['head']==68
    seen=[]
    panels={}
    for layout in LAYOUTS:
        trial=experiment(data,layout)
        panels[layout]=summarize(trial)
        for r in trial['runs']:
            seen.append((r['position'],layout,r['case'],r['lag'],r['arm'][0]))
            assert r['band']==BANDS[r['case']//2]
            mask=int(r['mask'],16)
            assert mask.bit_count()==r['selected'] and mask>>r['units']==0
            if not r['retry']:
                spans=data['spans'][:64] if layout=='append' else data['spans'][64:]
                assert r['bytes']==sum(n for j,n in enumerate(spans) if mask>>j&1)
    assert sorted(seen)==[(i,*v) for i,v in enumerate(order(),1)]
    for i in range(8):
        fresh={}
        for layout,panel in data['panels'].items():
            selected=[r for r in panel if r['case']==i]
            hits=fresh[layout]=int(next(r for r in selected if r['lag']=='0')['mask'],16)
            for r in selected:
                count=r['units'] if r['lag']=='scan' else int(r['lag'])
                unknown=((1<<count)-1)<<(r['units']-count)
                assert int(r['mask'],16)==hits|unknown and r['hits']==hits.bit_count()
        assert fresh['merged']==sum(1<<j for j in range(4) if (fresh['append']>>(16*j))&65535)
        if i<4:assert fresh['append'].bit_count()==1
        if i in (2,3):assert fresh['append']==1<<63
        if i in (4,5):assert 8<=fresh['append'].bit_count()<=16
        if i>=6:assert fresh['append'].bit_count()>=48
    return panels

def run(mode):
    real=mode=='r2'
    out=OBSERVATIONS if real else HERE/OBSERVATIONS.name
    if real and out.exists():raise RuntimeError('already recorded')
    if real and (HERE/'partition.partial.json').exists():raise RuntimeError('review the incomplete partition trial')
    if real:from r2_private import private
    with tempfile.TemporaryDirectory(dir=TARGET,prefix='r2-') as tmp:
        root=Path(tmp)
        sources,cases,hashes=fixtures(root)
        ids=list(range(len(sources)))
        result=dict(route=mode,rows=500004,workers=4,started=now(),index=build(root,'movie',hashes),
                    fixture=sha256(''.join(o.sha for o in sources).encode()).hexdigest(),
                    spans=[o.spans[0].hi-o.spans[0].lo for o in sources],panels={k:[] for k in LAYOUTS})
        if real:progress('Private R2 · verifying 64 appends and 4 compaction outputs')
        client=private(sources,ids) if real else nullcontext(None)
        with client as e,guest(root,'movie',len(sources)) as invoke,Transport(sources,mode,4,e) as store:
            result['objects']=e.stats if real else None
            result['setup']=store.admit(ids,None)
            schedule=list(order())
            for n,(layout,i,lag,engine) in enumerate(schedule,1):
                c=cases[layout][i]
                if real and n%2:
                    progress(f'Private R2 · 64 appends vs 4 merged files · {n}–{n+1} of {len(schedule)}')
                if lag!='scan':install(invoke,c,c.known[lag])
                row=do_query(store,root,invoke,c,n,engine,lag,save_mask=True)
                panel=result['panels'][layout]
                row.update(case=i,band=c.family,cycle=0,step=len(panel)+1,position=n)
                panel.append(row)
                if real:write(HERE/'partition.partial.json',result)
            for field in ('gets','bytes'):
                assert getattr(store,field)==result['setup'][field]+sum(r[field] for p in result['panels'].values() for r in p)
    result.update(finished=now(),summary=audit(result))
    write(out,result)
    if real:
        (HERE/'partition.partial.json').unlink()
        progress('')
    print(mode,len(schedule),'queries verified',[(k,v['gets'],v['bytes']) for k,v in result['summary'].items()])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['local','r2'])
    run(p.parse_args().mode)
