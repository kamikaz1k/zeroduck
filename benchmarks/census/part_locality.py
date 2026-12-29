"""Control for selectivity on the real R2 table.

Freeze all choices before timing. Find the largest positive group count
with at least three features at both spread extremes (one partition or a
different partition per group). Compare *all* IDs at those extremes.
Pick one SQL pair with equal range counts and minimal byte difference.
Neither measured timings nor the candidates returned by the index take
part in selection.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from random import Random
from unittest.mock import patch
import numpy as np
from common import WORK,manifest,read,step,write,now
from guard_baseline import inputs,timed_sql
from guard_private import channel,oracle
from guest import server
from ice_audit import counts
from ice_cache import PageCache
from ice_catalog import descriptors
from ice_guest import page_session
from ice_index import sha
from ice_parts import bucket,DirectoryCache,PartitionReader
from ice_population import inputs as sources,membership
from ice_store import clock,connect
from ice_study import init
from part_build import HOME,table_at,check
from part_reads import measure
from planning import payload
import ice_sql

def choose(root,layout,src,n):
    table=membership(root,layout,sources(root.parent,src),src['input']['features'])
    hits=np.zeros((n,table.shape[1]),dtype=bool)
    for f in layout['files']:
        row=bucket(f['path']+'.parquet',n)
        hits[row]|=table[f['first']:f['first']+f['groups']].any(axis=0)
    a,b=table.sum(axis=0),hits.sum(axis=0)
    hist=Counter(zip(a.tolist(),b.tolist()))
    g=max(i for i in range(2,n+1) if min(hist[i,1],hist[i,i])>=3)
    options=[]
    for label,j in [('one',1),('many',g)]:
        for key in np.flatnonzero((a==g)&(b==j)):
            bits=int.from_bytes(np.packbits(table[:,key],bitorder='little').tobytes(),'little')
            options.append(dict(kind=label,key=int(key),parts=j,**payload(layout,bits)))
    pairs=((abs(x['bytes']-y['bytes']),x['key'],y['key']) for x in options for y in options
           if x['kind']=='one' and y['kind']=='many' and x['gets']==y['gets'])
    diff,u,v=min(pairs)
    totals=np.load(WORK/'totals.npy',mmap_mode='r')
    cases={}
    for label,key in [('one',u),('many',v)]:
        count,total=totals[:,:,key].sum(axis=0)
        cases[label]=dict(name=label,key=key,count=int(count),total=int(total))
    return dict(g=g,options=options,delta=diff,cases=cases,
                distribution=[[i,hist[i,1],hist[i,i]] for i in range(2,n+1)])

def run(n=32):
    dest=HOME/f'locality{n}.json'
    if dest.exists():raise FileExistsError(dest)
    partial=dest.with_suffix('.partial.json')
    root,layouts=inputs()
    layout=layouts[4]
    table=manifest()
    step('Finding comparable real features from the source lists before timing any read')
    trial=choose(root,layout,table,n)
    log=read(partial,dict(choice=trial,openings=[],index=[],runs=[],lazy=[]))
    assert log['choice']==trial
    cases=trial['cases']
    print('Frozen pair',cases,'source byte difference',trial['delta'],flush=True)
    choices=list(trial['options'])
    Random(215).shuffle(choices)
    truth=oracle(layout,[r['key'] for r in choices])
    with connect(init()) as (w,_),page_session() as guest:
        t,s=table_at(w,5)
        files,_=descriptors(t,s)
        # Retain the same 64 slots as the balanced three-layout comparison.
        cache=DirectoryCache(PageCache(guest))
        log['openings'].append(dict(catalog=counts(w.stats())))
        setup=log['openings'][-1]
        write(partial,log)
        for i,feature in enumerate(choices):
            if i<len(log['index']):continue
            step(f'Matched reads on R2 · {i+1} of {len(choices)} features · {trial["g"]} groups each')
            order=['flat','packed']
            if i%2:order.reverse()
            item=dict(key=feature['key'],order=order)
            for mode in order:
                item[mode]=measure(w,t,s,files,layout,truth,cache,mode,feature,n)
            assert item['packed']['targets']==feature['parts']==item['flat']['targets']
            log['index'].append(item)
            write(partial,log)
        with server(table,reuse='move') as db:
            for label,case in cases.items():
                if any(row['key']==label for row in log['lazy']):continue
                cache.clear()
                idx,src=channel(w),channel(w)
                a=clock()
                item=PartitionReader.open(idx,t,s,cache,n=n,packed=True).lookup(case['key'])
                b=clock()
                with patch.object(ice_sql,'step',lambda _:None):answer=item.query(src,db,s,case)
                c=clock()
                check(item,layout,truth[case['key']])
                log['lazy'].append(dict(key=label,index=counts(idx.stats()),io=counts(src.stats()),
                    lookup=b-a,total=c-a,volume=answer['volume'],groups=answer['groups'],
                    gets=answer['gets'],sql=answer['sql']))
                write(partial,log)
            with ThreadPoolExecutor(max_workers=8) as pool:
                items=pool.map(lambda p:ice_sql.metadata(w,files[p]),files)
                meta=ice_sql.Pinned(dict(zip(files,items,strict=True)),files)
            cache.clear()
            client=PartitionReader.open(w,t,s,cache,n=n,packed=True)
            expected={c['key']:{p:truth[c['key']][sha(p)] for p in files} for c in cases.values()}
            for c in cases.values():
                # Source lists use bare content IDs. The live SQL planner
                # needs the same fully qualified paths as the pinned view.
                k=c['key']
                original=check(client.lookup(k),layout,truth[k])
                assert payload(meta.layout,ice_sql.mask(meta.layout,expected[k]))==original
            setup['ready']=counts(w.stats())  # cumulative, includes catalog
            write(partial,log)
            def do(label,mode,lap,epoch):
                if any((r['key'],r['mode'],r['lap'])==(label,mode,lap) for r in log['runs']):return
                case=cases[label]
                idx,src=channel(w),channel(w)
                client.w=idx
                def lookup(key):
                    if mode=='scan':return {}
                    result=client.lookup(key)
                    return {p:result.masks.get(p,0) for p in files}
                title=f'R2 · {trial["g"]} groups · {label} partition(s) · {mode} · round {lap}'
                step(title)
                def tick(text):
                    if ' GB' in text:step(title+' · '+text.split(' · ')[-1])
                with patch.object(ice_sql,'step',tick):
                    r=timed_sql(ice_sql,lookup,case,meta.layout,expected if mode=='packed' else {case['key']:{}},
                                src,db,meta,epoch=epoch)
                log['runs'].append(dict(mode=mode,lap=lap,epoch=epoch,io=counts(src.stats()),
                                        index=counts(idx.stats()),at=now(),**r))
                write(partial,log)
                print(label,mode,lap,'Z/D ms',*[round(r['answer'][e]/1e6,2) for e in 'ZD'],flush=True)
            for lap in range(1,7):
                for label in (('one','many') if lap%2 else ('many','one')):
                    do(label,'packed',lap,1+(lap+int(label=='one'))%2)
            for i,label in enumerate(cases):do(label,'scan',0,1+i)
            log['at']=now()
            write(dest,log)
    step('Matched R2 controls complete · same group and range counts across both keys')

if __name__=='__main__':run()
