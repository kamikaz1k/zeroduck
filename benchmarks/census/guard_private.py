"""Private R2 controls using retained Iceberg snapshots, without changing the table."""
import argparse,os
from statistics import median
from guard_baseline import HOME,inputs,clock
from common import step,manifest,read,write,now
from ice_store import connect,Wire
from ice_guest import guest
from ice_study import init
from ice_catalog import OneTable,descriptors
from ice_index import advance,sha
from ice_pages import open_root,update
from ice_cache import PageCache,reader
from ice_audit import counts
from ice_population import membership,inputs as references
from ice_sql import mask
from planning import payload
import numpy as np

def channel(w):
    return Wire(w.ep,w.run,os.environ['ZERODUCK_R2_BUCKET'])

def snapshots(w):
    table=OneTable(w).load_table()
    chain=sorted(table.metadata.snapshots,key=lambda s:s.sequence_number)
    if [s.sequence_number for s in chain]!=[1,2,3,4,5]:
        raise ValueError('expected the five pinned snapshots')
    prior=None
    for s in chain:
        if prior is None:files,_=descriptors(table,s)
        else:files,_=advance(table,prior,files,s)
        assert {p.file.file_path for p in table.scan(snapshot_id=s.snapshot_id).plan_files()}==set(files)
        yield table,s,files
        prior=s

def build():
    dest=HOME/'builds.json'
    if dest.exists():raise FileExistsError(dest)
    partial=HOME/'builds.partial.json'
    rows=read(partial,[])
    with connect(init()) as (w,_),guest('build') as engine,guest('post') as post:
        prior=None
        for t,s,files in snapshots(w):
            seq=s.sequence_number
            def announce(n):
                if n%512==0:step(f'Paged index · snapshot {seq} · built {n:,} changed groups from private R2')
            if seq>len(rows):
                data=channel(w)
                step(f'Building key pages from private R2 · snapshot {seq} of 5')
                a=clock()
                result=update(data,t,s,files,prior,engine,post,force=True,namespace='pages',progress=announce)
                elapsed=clock()-a
                m=result['result']
                row=dict(seq=seq,files=len(files),elapsed=elapsed,io=counts(data.stats()),stats=data.stats(),at=now(),**m)
                print(seq,'writer seconds',round(elapsed/1e9,3),row['io'],m,flush=True)
                rows.append(row)
                write(partial,rows)
            prior=open_root(w,t,s,files,namespace='pages')
        write(dest,dict(prep=counts(w.stats()),rows=rows))
        step('All five paged directories published and reopened alongside the originals')

def oracle(layout,keys):
    plans,_=inputs()
    src=manifest()
    labels=membership(plans,layout,references(plans.parent,src),src['input']['features'])
    result={}
    for key in keys:
        data=labels[:,key] if 0<=key<labels.shape[1] else np.zeros(len(labels),dtype=bool)
        bits=int.from_bytes(np.packbits(data,bitorder='little').tobytes(),'little')
        result[key]={f['path']:(bits>>f['first'])&((1<<f['groups'])-1) for f in layout['files']}
    return result

def short_masks(m):return {sha(k):v for k,v in m.items()}

def reads():
    dest=HOME/'pages.json'
    if dest.exists():raise FileExistsError(dest)
    partial=HOME/'pages.partial.json'
    rows=[]
    cases=manifest()['cases']
    cases.sort(key=lambda c:c['name']!='low')
    _,layouts=inputs()
    with connect(init()) as (w,_),guest('post') as post:
        cache=PageCache(post)
        for t,s,files in snapshots(w):
            seq=s.sequence_number
            layout=layouts[seq-1]
            step(f'R2 · verify cold and warm reads on snapshot {seq} of 5')
            expected=oracle(layout,[c['key'] for c in cases])
            data=channel(w)
            started=clock()
            view=reader(data,t,s,files,cache=cache,namespace='pages')
            opened=clock()-started
            trials=[]
            for c in cases:
                key=c['key']
                q=channel(w)
                view.w=q
                start=clock()
                bits=view.lookup(key)
                cold=clock()-start
                assert short_masks(bits)==expected[key]
                selection=payload(layout,mask(layout,expected[key]))
                io=counts(q.stats())
                hot=channel(w)
                view.w=hot
                warm=[]
                for _ in range(16):
                    start=clock()
                    answer=view.lookup(key)
                    warm.append(clock()-start)
                    assert answer==bits
                assert not hot.stats()
                trials.append(dict(key=c['name'],cold=cold,warm=warm,io=io,
                    groups=sum(m.bit_count() for m in bits.values()),plan=selection,cache=cache.metrics()))
            used=sum(sum(o['size'] for o in r['objects']) for r in view.doc['stripes'])
            row=dict(seq=seq,files=len(files),opened=opened,open_io=counts(data.stats()),packed=used,
                     metrics=cache.metrics(),trials=trials,at=now())
            print(seq,round(opened/1e6,3),'ms root',round(trials[0]['cold']/1e6,2),'ms first',
                  round(median(trials[0]['warm'])/1e6,3),'ms warm',trials[0]['io'],cache.metrics(),flush=True)
            rows.append(row)
            write(partial,rows)
        write(dest,dict(prep=counts(w.stats()),rows=rows))
        step('All five Iceberg snapshots matched the independently verified source lists')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['build','read'])
    if parser.parse_args().action=='build':build()
    else:reads()
