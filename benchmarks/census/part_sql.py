"""Four SQL arms over the same pinned R2 ranges, plus resident/flat controls.

Within an arm the two SQL engines share one fresh transfer. Each is charged
the entire wait for that transfer and only its own SQL call. No staged bytes
are reused between trials. Keep the large scans and update-lag reads visible.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from itertools import permutations
from random import Random
from unittest.mock import patch
import argparse
from common import step,manifest,write,read,now
from guard_baseline import inputs,timed_sql
from guard_private import channel,oracle,short_masks
from ice_parts import DirectoryCache,PartitionReader,delta
from ice_index import sha
from ice_store import connect,clock
from ice_study import init
from ice_guest import guest,page_session
from ice_cache import PageCache,reader
from ice_catalog import descriptors
from ice_audit import counts
from part_build import HOME,check,table_at
from guest import server
import ice_sql

def run(n=32,packed=False):
    dest=HOME/(('packedSQL' if packed else 'sql')+str(n)+'.json')
    if dest.exists():raise FileExistsError(dest)
    partial=dest.with_suffix('.partial.json')
    log=read(partial,dict(n=n,runs=[],lazy=[],startup=[]))
    table=manifest()
    cases={v['name']:v for v in table['cases']}
    _,layouts=inputs()
    keys=[v['key'] for v in cases.values()]
    step('R2 SQL · verify snapshot 5 against the original key lists')
    truth=oracle(layouts[4],keys)
    prior=oracle(layouts[3],keys)
    with ExitStack() as stack:
        w,_=stack.enter_context(connect(init()))
        mem=stack.enter_context(guest('read'))
        pages=PageCache(stack.enter_context(page_session()))
        guest_pages=stack.enter_context(page_session())
        directory=(DirectoryCache.for_guest(guest_pages,adaptive=True)
                   if packed else DirectoryCache(PageCache(guest_pages)))
        db=stack.enter_context(server(table,reuse='move'))
        t,s=table_at(w,5)
        files,_=descriptors(t,s)
        old=t.snapshot_by_id(s.parent_snapshot_id)
        added,dropped,hops=delta(t,old,s)
        assert hops==1 and len(added)==45 and len(dropped)==54
        q=channel(w)
        a=clock()
        with ThreadPoolExecutor(max_workers=8) as pool:
            meta=ice_sql.Pinned(dict(zip(files,pool.map(lambda p:ice_sql.metadata(q,files[p]),
                                                    files),strict=True)),files)
        offsets=clock()-a
        layout=meta.layout
        match={k:{p:m[sha(p)] for p in files} for k,m in truth.items()}
        waiting={k:{p:(1<<len(f.split_offsets))-1 if p in added else v[p] for p,f in files.items()}
                 for k,v in match.items()}
        views={}
        origins={}
        for mode in ('resident','flat','parts','waiting'):
            ch=channel(w)
            start=clock()
            if mode in ('resident','flat'):
                views[mode]=reader(ch,t,s,files,resident=mem,cache=pages,
                                   namespace='index' if mode=='resident' else 'pages')
            else:views[mode]=PartitionReader.open(ch,t,old if mode=='waiting' else s,directory,n=n,packed=packed)
            origins[mode]=dict(open=clock()-start,io=counts(ch.stats()))
        # In the first trace the control intersects the coverage with the
        # full target inventory. The second uses the manifest-only overlay.
        pending=views['waiting'].follow(t,s) if packed else None
        log['startup'].append(dict(pin=counts(w.stats()),offsets=offsets,offset_io=counts(q.stats()),
                                   views=origins))
        write(partial,log)
        def measure(label,mode,lap,epoch):
            if any((r['key'],r['mode'],r['lap'])==(label,mode,lap) for r in log['runs']):return
            case=cases[label]
            src=channel(w)
            idx=channel(w)
            if mode=='scan':
                def lookup(k):return {}
                target={case['key']:{}}
            else:
                view=views[mode]
                if mode!='resident':view.w=idx
                target=waiting if mode=='waiting' else match
                def lookup(k):
                    if mode in ('flat','resident'):return view.lookup(k)
                    if mode=='waiting' and pending:
                        item=pending.lookup(k)
                        assert item.snapshot==s.snapshot_id
                        return {p:item.masks.get(p,0) for p in files}
                    item=view.lookup(k)
                    # The pinned offset comparison uses the same paths and
                    # batch ordinals for both engines in every arm.
                    if mode=='waiting':
                        assert item.snapshot==old.snapshot_id
                        return {p:(1<<len(f.split_offsets))-1 if p in added else item.masks.get(p,0)
                                for p,f in files.items()}
                    assert item.snapshot==s.snapshot_id
                    return {p:item.masks.get(p,0) for p in files}
            info=f'R2 SQL · {label} · {mode}'+(f' · round {lap}' if lap else '')
            step(info)
            def progress(msg):
                if ' GB' in msg:step(info+' · '+msg.split(' · ')[-1])
            with patch.object(ice_sql,'step',progress):
                r=timed_sql(ice_sql,lookup,case,layout,target,src,db,meta,epoch=epoch)
            data=counts(src.stats())
            assert data['GET']-data['retries']==r['gets'] and data['rx']>=r['volume']
            index=counts(idx.stats())
            log['runs'].append(dict(mode=mode,lap=lap,epoch=epoch,io=data,index=index,at=now(),**r))
            write(partial,log)
            print(label,mode,lap,'Z/D ms',*[round(r['answer'][e]/1e6,2) for e in 'ZD'],
                  'bytes',data['rx'],'index GETs',index['GET'],flush=True)
        # Cold searches do not get any of the prepared inventory or offsets.
        for label in ('rare','low','miss'):
            if any(r['key']==label for r in log['lazy']):continue
            step('R2 SQL · first lookup without a table inventory · '+label)
            directory.clear()
            src,idx=channel(w),channel(w)
            case=cases[label]
            started=clock()
            fresh=PartitionReader.open(idx,t,s,directory,n=n,packed=packed)
            item=fresh.lookup(case['key'])
            at=clock()
            with patch.object(ice_sql,'step',lambda _:None):
                result=item.query(src,db,s,case)
            elapsed=clock()-started
            check(item,layouts[4],truth[case['key']])
            log['lazy'].append(dict(key=label,lookup=at-started,ns=elapsed,index=counts(idx.stats()),
                                    io=counts(src.stats()),stats=src.stats(),volume=result['volume'],
                                    groups=result['groups'],gets=result['gets'],sql=result['sql']))
            write(partial,log)
        # Balance the three index choices, alternating SQL order per round.
        for pos,label in enumerate(('rare','new','low')):
            key=cases[label]['key']
            for name in ('resident','flat','parts'):
                v=views[name]
                warm=channel(w)
                if name!='resident':v.w=warm
                res=v.lookup(key)
                if name=='parts':check(res,layouts[4],truth[key])
                else:assert res==match[key]
                log['startup'][-1].setdefault('primes',[]).append(counts(warm.stats()))
            orders=list(permutations(('flat','resident','parts')))
            Random(107+pos).shuffle(orders)
            for lap,order in enumerate(orders,1):
                for mode in order:measure(label,mode,lap,1+(lap+pos)%2)
            # Repeat both main selectivity extremes and the 60-match scan.
            # The two-match scan is independent of the index layout.
            if not packed or label!='new':measure(label,'scan',0,1+(pos+int(packed))%2)
        # Check both engines through a full, widespread predicate that
        # produces almost no pruning. Keep its single-sample label.
        for i,mode in enumerate(('parts','scan') if packed else ('scan','parts')):
            if mode=='parts':
                prime=channel(w)
                views[mode].w=prime
                res=views[mode].lookup(cases['broad']['key'])
                check(res,layouts[4],truth[cases['broad']['key']])
                log['startup'][-1]['primes'].append(counts(prime.stats()))
            measure('broad',mode,0,1+i)
        # An uncovered replacement is scanned at its NEW location. Omitted
        # old paths cannot contribute rows. All read bytes are actual R2.
        for i,label in enumerate(('rare','low')):
            key=cases[label]['key']
            views['waiting'].w=channel(w)
            old_answer=views['waiting'].lookup(key)
            check(old_answer,layouts[3],prior[key])
            log['startup'][-1]['primes'].append(counts(views['waiting'].w.stats()))
            measure(label,'waiting',0,1+(i+int(packed))%2)
        log['at']=now()
        log['cache']=dict(adaptive=directory.adaptive,pages=directory.pages.metrics(),
                          compressed=directory.compressed.metrics() if directory.compressed else None)
        write(dest,log)
        step('Real R2 SQL complete · all projected results match for ZeroDuck and DuckDB')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--parts',type=int,default=32)
    p.add_argument('--packed',action='store_true')
    args=p.parse_args()
    run(args.parts,args.packed)
