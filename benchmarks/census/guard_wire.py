"""Private transport comparison at the same immutable Iceberg snapshot.

Evaluate both clients over one fresh projection. Charge the full wait for
the bytes to each, excluding only the other engine's SQL round trip.
The original data is never rewritten and no SQL result is cached.
"""
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
import argparse
from guard_baseline import HOME,clock,inputs,timed_sql
from guard_private import snapshots,channel,oracle
from ice_study import init
from ice_store import connect
from ice_guest import guest,page_session
from ice_cache import PageCache,reader
from ice_audit import counts
from ice_index import sha
from common import step,manifest,read,write,now
from guest import server
import ice_sql

def bench(*,legacy=False,reuse=True):
    tag='wire' if legacy else ('bounded_wire' if reuse else 'fast')
    out=HOME/(tag+'.json')
    if out.exists():raise FileExistsError(out)
    partial=HOME/(tag+'.partial.json')
    rows=read(partial,[])
    table=manifest()
    cases={c['name']:c for c in table['cases']}
    _,layouts=inputs()
    run=guest('post') if legacy else page_session()
    with connect(init()) as (w,_),guest('read') as mem,run as post,server(table,reuse='move' if reuse else False) as db:
        step('R2 · checking the snapshot and loading file offsets for both SQL readers')
        t,s,files=list(snapshots(w))[-1]
        assert s.sequence_number==5
        data=channel(w)
        with ThreadPoolExecutor(max_workers=8) as pool:
            meta=dict(zip(files,pool.map(lambda p:ice_sql.metadata(data,files[p]),files),strict=True))
        meta=ice_sql.Pinned(meta,files)
        layout=meta.layout
        # Reconcile file positions by content hash. S3 prefixes affect ordering.
        known=oracle(layouts[-1],[v['key'] for v in cases.values()])
        expected={k:{p:d[sha(p)] for p in files} for k,d in known.items()}
        page=PageCache(post)
        views={}
        opens={}
        for name,ns in [('resident','index'),('paged','pages')]:
            ch=channel(w)
            start=clock()
            view=reader(ch,t,s,files,resident=mem,cache=page,namespace=ns)
            opens[name]=dict(ns=clock()-start,io=counts(ch.stats()))
            views[name]=view
        print('Open',opens,flush=True)
        def save():
            write(partial,rows)
        def track(name,trial,label,cold=False):
            case=cases[label]
            ident=(name,trial,label)
            if any((r['mode'],r['trial'],r['key'])==ident for r in rows):
                if name=='paged':views[name].lookup(case['key'])
                return
            ch=channel(w)
            idx=channel(w)
            if name=='scan':
                route=lambda k:{}
                target={case['key']:{}}
            else:
                target=expected
                view=views[name]
                if name=='paged':view.w=idx
                route=view.lookup
            step(f'Private R2 · {label} · {name} · '+('first search' if cold else f'trial {trial}'))
            real_step=ice_sql.step
            with patch.object(ice_sql,'step',lambda s:real_step(s) if 'GB' in s else None):
                r=timed_sql(ice_sql,route,case,layout,target,ch,db,meta,epoch=s.sequence_number+trial%2)
            i=counts(idx.stats())
            q=counts(ch.stats())
            if not cold:assert not idx.stats()
            assert q['GET']-q['retries']==r['gets'] and q['rx']>=r['volume']
            rows.append(dict(mode=name,trial=trial,first=cold,io=q,index=i,at=now(),**r))
            save()
            print(name,label,trial,round(r['answer']['Z']/1e6,2),round(r['answer']['D']/1e6,2),
                  'ms · data',q['rx'],'index',i['rx'],flush=True)
        # One current no-index comparison on the same physical data.
        track('scan',0,'low')
        for i,name in enumerate(('low','rare','new')):
            track('paged',0,name,cold=True)
            for j in range(1,7):
                order=('resident','paged')
                for mode in (order if (i+j)%2 else order[::-1]):
                    track(mode,j,name)
        assert len(rows)==40
        # Measure fresh metadata admission and exact absence separately.
        # No SQL engine time is imputed to an answer from metadata alone.
        lazy=[]
        for label in ('miss','rare','low'):
            case=cases[label]
            for name,view in views.items():
                source=channel(w)
                idx=channel(w)
                if name=='paged':view.w=idx
                step(f'R2 · {label} · {name} · only fetch footers on demand')
                start=clock()
                choices=view.lookup(case['key'])
                lookup=clock()-start
                with patch.object(ice_sql,'step',lambda _:None):
                    answer=ice_sql.selective(source,db,s,files,case,choices,'current')
                elapsed=clock()-start
                assert choices==expected[case['key']]
                if label=='miss':assert not source.stats() and answer['expected']==[0,None]
                else:assert len(answer['sql'])==2
                subset={k:answer[k] for k in ['volume','files','groups','gets','sql','expected']}
                lazy.append(dict(mode=name,key=label,lookup=lookup,elapsed=elapsed,index=counts(idx.stats()),
                                 stats=source.stats(),**subset))
                print(name,label,'lazy',counts(source.stats()),flush=True)
        # Withhold the one file containing the rare ID. The covered part
        # alone is negative. Both engines must now search the entire file.
        case=cases['rare']
        partial_masks=views['resident'].lookup(case['key'])
        path,=[p for p,value in partial_masks.items() if value]
        del partial_masks[path]
        assert not any(partial_masks.values())
        source=channel(w)
        result=ice_sql.selective(source,db,s,files,case,partial_masks,'waiting')
        assert result['files']==1 and result['groups']==len(files[path].split_offsets)
        waiting={k:result[k] for k in ['files','volume','groups','gets','sql','expected','stats']}
        write(out,dict(rows=rows,setup=counts(w.stats()),metadata=counts(data.stats()),
                       opens=opens,cache=page.metrics(),lazy=lazy,waiting=waiting,
                       mode='multi' if legacy else 'single',reuse=reuse))
        step('R2 · 90 verified SQL answers plus two exact empty results without fetching Parquet')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--legacy',action='store_true')
    mode.add_argument('--fresh-inode',action='store_true')
    args=p.parse_args()
    bench(legacy=args.legacy,reuse=not (args.legacy or args.fresh_inode))
