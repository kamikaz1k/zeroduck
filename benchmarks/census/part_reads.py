"""Matched cold and repeated R2 directory reads, before any SQL projections."""
from statistics import median
from common import step,manifest,write,read,now
from guard_baseline import inputs
from guard_private import channel,oracle,short_masks
from ice_parts import DirectoryCache,PartitionReader,bucket
from ice_store import connect,clock
from ice_study import init
from ice_guest import page_session
from ice_cache import PageCache,reader
from ice_catalog import descriptors
from ice_audit import counts
from part_build import HOME,check,table_at
import argparse

def measure(w,t,s,files,layout,table,cache,method,case,n):
    key=case['key']
    truth=table[key]
    cache.clear()
    q=channel(w)
    start=clock()
    if method=='flat':
        view=reader(q,t,s,files,cache=cache.pages,namespace='pages')
    else:
        view=PartitionReader.open(q,t,s,cache,n=n,packed=method=='packed')
    opened=clock()
    if method=='flat':
        expected=view.lookup(key)
        cold=clock()
        assert short_masks(expected)==truth
        candidates=None
    else:
        expected=view.lookup(key)
        cold=clock()
        check(expected,layout,truth)
        candidates=len(expected.candidates)
        assert expected.reads==sum(v['GET']-v['retries'] for k,v in q.stats().items() if k!='part_root')
    hot=channel(w)
    view.w=hot
    warm=[]
    for i in range(24):
        a=clock()
        hit=view.lookup(key)
        warm.append(clock()-a)
        if method=='flat':assert hit==expected
        else:assert hit.masks==expected.masks and hit.files==expected.files and hit.candidates==expected.candidates
        if i>=3 and hot.stats():break  # bound a repeatable cache-thrashing case
    touched=sorted({bucket(p+'.parquet',n) for p,m in truth.items() if m})
    targets=len(touched)
    if candidates is not None:assert candidates>=targets
    extra={} if method!='packed' else dict(touched=touched,opened=list(expected.candidates),
                                           active=sorted(view.parts))
    return dict(mode=method,targets=targets,candidates=candidates,open=opened-start,first=cold-opened,
                ns=cold-start,stats=q.stats(),io=counts(q.stats()),warm=warm,warm_io=counts(hot.stats()),
                cache=cache.metrics(),pages=cache.pages.metrics(),**extra)

def run(n=32,packed=False):
    path=HOME/(('combined' if packed else 'reads')+str(n)+'.json')
    if path.exists():raise FileExistsError(path)
    partial=path.with_suffix('.partial.json')
    rows=read(partial,[])
    _,layouts=inputs()
    cases={x['name']:x for x in manifest()['cases']}
    keys=[c['key'] for c in cases.values()]
    prep=[]
    with connect(init()) as (w,_),page_session() as proc:
        cache=DirectoryCache(PageCache(proc))
        for seq,layout in enumerate(layouts,1):
            step(f'R2 directory check · admitting snapshot {seq} of 5')
            q=channel(w)
            a=clock()
            t,s=table_at(q,seq)
            pin=clock()
            files,_=descriptors(t,s)
            elapsed=clock()
            prep.append(dict(seq=seq,catalog=pin-a,inventory=elapsed-pin,stats=q.stats(),io=counts(q.stats())))
            truth=oracle(layout,keys)
            for lap in range((6 if packed else 4) if seq==5 else 1):
                for j,name in enumerate(('rare','low','broad','miss','new','middle') if not lap else ('rare','low','broad')):
                    if any((r['seq'],r['lap'],r['key'])==(seq,lap,name) for r in rows):continue
                    order=['flat','parts']
                    if packed:
                        from itertools import permutations
                        orders=list(permutations(('flat','parts','packed')))
                        order=list(orders[(seq+lap+j)%len(orders)])
                    elif (seq+lap+j)%2:order.reverse()
                    item=dict(seq=seq,lap=lap,key=name,order=order,at=now())
                    for method in order:
                        step(f'R2 cold and warm lookup · snapshot {seq} · {name} · {method}')
                        item[method]=measure(w,t,s,files,layout,truth,cache,method,cases[name],n)
                    if packed:assert item['packed']['candidates']==item['parts']['candidates']
                    print(seq,lap,name,'actual partitions',item['parts']['targets'],'candidates',item['parts']['candidates'],
                          [(m,item[m]['io']['GET'],item[m]['io']['rx'],round(item[m]['ns']/1e6,1),
                            round(median(item[m]['warm'])/1e6,2),item[m]['warm_io']['GET']) for m in order],flush=True)
                    rows.append(item)
                    write(partial,rows)
        write(path,dict(n=n,rows=rows,prep=prep,at=now()))
    step('All six keys matched the original file lists across five Iceberg snapshots')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--parts',type=int,default=32)
    p.add_argument('--packed',action='store_true')
    args=p.parse_args()
    run(args.parts,args.packed)
