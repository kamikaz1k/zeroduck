"""Frozen read-only baseline for capacity experiments on the original 107 files.

These functions come from the pre-guard reader. The only edit is the
post-answer file release, shared with the guarded reader so both can run
on virtiofs without accumulating unlinked payloads. Keep logic in ice_sql.py.
"""
from concurrent.futures import ThreadPoolExecutor,FIRST_COMPLETED,wait
from contextlib import ExitStack
import os,secrets
from common import SHARED,step,now
from ice_store import clock
CAP=8<<20
GAP=8192

def masks(reader,resident,keys):
    out={}
    for k in keys:
        raw=reader.lookup(k)
        out[k]={p:(raw>>(r.slot*32))&((1<<len(r.info['rows']))-1) for p,r in resident.items()}
    return out

def plan(layout,mask):
    # Missing groups break runs. Merge only short gaps between adjacent hits.
    spans=[]
    for i,f in enumerate(layout['files']):
        prev=None
        for j in range(f['first'],f['first']+f['groups']):
            if not mask>>j&1:continue
            g=layout['groups'][j]
            lo,hi=g['lo'],g['hi']
            assert 4<=lo<hi<=f['bytes'] and hi-lo<=CAP
            if prev==j-1 and lo-spans[-1][2]<=GAP and hi-spans[-1][1]<=CAP:
                spans[-1]=(i,spans[-1][1],hi)
            else:spans.append((i,lo,hi))
            prev=j
    assert spans
    return spans

def mapping(cache,files):
    items=[]
    groups=[]
    for i,p in enumerate(sorted(files)):
        obj,parser,_,spans=cache[p]
        items.append(dict(name=f'{i:04d}.parquet',path=p,first=len(groups),groups=len(spans),bytes=obj.size))
        groups.extend(dict(rows=rows,lo=a,hi=b) for rows,(a,b) in zip(parser.counts,spans,strict=True))
    return dict(files=items,groups=groups)

def mask(layout,choices):
    # Keys absent from *coverage* are always read. Files absent from the
    # pinned snapshot are ignored. Never interpret missing as a negative.
    b=0
    for f in layout['files']:
        full=(1<<f['groups'])-1
        val=choices.get(f['path'],full)
        if not 0<=val<=full:raise ValueError('bad group selection')
        b|=val<<f['first']
    return b or (1<<len(layout['groups']))-1

def fetch(w,ranges,files,cache,handles):
    it=iter(ranges)
    total=sum(b-a for _,a,b in ranges)
    progress=0
    tick=0
    with ThreadPoolExecutor(max_workers=8) as pool:
        pending={}
        def more():
            part=next(it,None)
            if part:
                i,a,b=part
                obj=cache[files[i]['path']][0]
                pending[pool.submit(w.span,obj,a,b,'query')]=part
        for _ in range(12):more()
        while pending:
            ready,_=wait(pending,return_when=FIRST_COMPLETED)
            for future in ready:
                i,a,b=pending.pop(future)
                raw=future.result()
                more()
                assert os.pwrite(handles[i],raw,a)==b-a
                progress+=b-a
                if total>500_000_000 and progress>=tick:
                    step(f'Iceberg · fetching actual SQL ranges from R2 · {progress/1e9:.2f} of {total/1e9:.2f} GB')
                    tick=progress+350_000_000
    assert progress==total
    return total

def query(w,db,snap,cache,files,key,choices,level):
    layout=mapping(cache,files)
    chosen=mask(layout,choices)
    parts=plan(layout,chosen)
    attempt=secrets.randbelow(2**32-1)+1
    folder=SHARED/'project'/f'q{attempt}'
    step(f'Iceberg · snapshot {snap.sequence_number} · {level} coverage · SQL checks on both engines')
    with ExitStack() as cleanup:
        folder.mkdir(parents=True,exist_ok=False)
        cleanup.callback(folder.rmdir)
        fds={}
        start=clock()
        for i,f in enumerate(layout['files']):
            path=f['path']
            group_ids=[j for j in range(f['groups']) if chosen>>(f['first']+j)&1]
            if not group_ids:continue
            obj,parser,offset,_=cache[path]
            assert obj.size==f['bytes']
            dest=folder/f['name']
            h=os.open(dest,os.O_EXCL|os.O_CREAT|os.O_WRONLY,0o600)
            cleanup.callback(dest.unlink,missing_ok=True)
            cleanup.callback(os.close,h)
            cleanup.callback(os.ftruncate,h,0)
            fds[i]=h
            tail=parser.choose(group_ids)
            assert os.pwrite(h,b'PAR1',0)==4 and os.pwrite(h,tail,offset)==len(tail)
        total=fetch(w,parts,layout['files'],cache,fds)
        latency=clock()-start
        pick=sum(1<<f for f in fds)
        assert len(layout['files'])<=db.nf
        order='DZ' if (snap.sequence_number+(level=='waiting'))%2 else 'ZD'
        sql={engine:db.sql(engine,key,pick,location='R',attempt=attempt) for engine in order}
        return dict(sequence=snap.sequence_number,level=level,expected=[key['count'],key['total']],
            volume=total,gets=len(parts),files=len(fds),groups=chosen.bit_count(),fetch=latency,
            mapped=sum(cache[layout['files'][i]['path']][1].legacy for i in fds),
            sql=sql,stats=w.stats(),at=now())
