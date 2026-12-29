"""Balanced post-commit control on the same retained Iceberg snapshots.

A reads the changed dictionaries from R2. B replays its saved draft without
an identity. Both must reproduce the original bytes of every would-be PUT,
using a real HEAD in place of a duplicate upload. No catalog or data writes.
"""
from common import manifest,now,read,step,write
from guard_baseline import HOME,clock,inputs
from guard_private import channel,oracle,short_masks,snapshots
from ice_audit import counts
from ice_cache import PageCache,reader
from ice_catalog import OneTable
from ice_guest import guest,page_session
from ice_index import identity
from ice_pages import open_root
from ice_stage import Draft,finish
from ice_store import connect,digest,dump
from ice_study import init

class Existing:
    def __init__(self,w):
        self.prefix=w.prefix
        self.span=w.span
        self.head=w.head
    def put(self,path,data,kind,identical):
        if not identical or kind not in ('postings','root'):raise ValueError('unexpected write')
        obj=self.head(path,kind)
        if obj.size!=len(data) or obj.sha!=digest(data):raise ValueError('output differs from published version')
        return obj

def run():
    dest=HOME/'handoff.json'
    if dest.exists():raise FileExistsError(dest)
    partial=HOME/'handoff.partial.json'
    rows=read(partial,[])
    _,layouts=inputs()
    key=next(c['key'] for c in manifest()['cases'] if c['name']=='low')
    expected=[oracle(layout,[key])[key] for layout in layouts]
    step('Comparing both handoffs with fresh readers and matching the previously uploaded index bytes')
    with connect(init()) as (w,_),guest('build') as build,guest('post') as fold,page_session() as probe:
        chain=list(snapshots(w))
        drafts={}
        for i in range(1,5):
            d=open_root(w,*chain[i],namespace='staged')
            del d['identity']
            body=dump(d)
            drafts[i]=Draft(identity(*chain[i-1][:2]),body,digest(body))
        cache=PageCache(probe)
        for lap,pair in enumerate(('AB','BA','BA','AB')):
            for job in (range(1,5) if lap%2==0 else range(4,0,-1)):
                t,base,before=chain[job-1]
                _,target,live=chain[job]
                for label in pair:
                    if any((r['lap'],r['job'],r['label'])==(lap,job,label) for r in rows):continue
                    step(f'Post-commit comparison {lap+1} of 4 · change {job} · '+('independent writer' if label=='A' else 'compactor handoff'))
                    namespace='pages' if label=='A' else 'staged'
                    cache.clear()
                    prior=reader(w,t,base,before,cache=cache,namespace='pages' if job==1 else namespace)
                    assert short_masks(prior.lookup(key))==expected[job-1]
                    args=drafts[job] if label=='B' else None
                    io=channel(w)
                    client=channel(w)
                    a=clock()
                    table=OneTable(io).load_table()
                    pinned=table.snapshot_by_id(target.snapshot_id)
                    files,proof=finish(Existing(io),table,base,before,pinned,prior.doc,args,build,fold,namespace=namespace)
                    published=clock()-a
                    view=reader(client,table,pinned,files,cache=cache,namespace=namespace)
                    answer=view.lookup(key)
                    visible=clock()-a
                    assert proof['staged']==(label=='B') and files.keys()==live.keys()
                    assert short_masks(answer)==expected[job]
                    log=io.stats()
                    row=dict(lap=lap,job=job,label=label,at=now(),publish=published,visible=visible,proof=proof,
                             stats=log,io=counts(log),read=counts(client.stats()))
                    print(lap,job,label,round(published/1e9,3),round(visible/1e9,3),row['io'],flush=True)
                    rows.append(row)
                    write(partial,rows)
        write(dest,dict(rows=rows,setup=counts(w.stats()),cache=cache.metrics()))
    step('Verified all 16 matched pairs of private R2 replays, including the first reader lookup')

if __name__=='__main__':run()
