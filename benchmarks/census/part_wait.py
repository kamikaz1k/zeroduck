"""Time a notification through a verified rebuild and a cold SQL answer.

The S4 writer checkpoint is available at the start. Withhold the S5 root
until every expected output matches on R2. Each trial then pins a fresh
catalog and reads only matching files, without a ready footer inventory.
This checks the wait policy in isolation. A slow or failed writer would
still need an explicit deadline and fallback in a real service.
"""
from contextlib import ExitStack
from unittest.mock import patch
from common import step,manifest,read,write,now
from guest import server
from guard_baseline import inputs
from guard_private import channel,oracle
from ice_audit import counts
from ice_guest import guest,page_session
from ice_parts import PartitionReader,DirectoryCache,open_directory,delta,reconcile
from ice_store import clock,connect
from ice_study import init
from part_build import HOME,table_at,check
from part_replay import Replay
import ice_sql

ORDER=('rare','low','low','rare','rare','low')

def run():
    dest=HOME/'wait32.json'
    if dest.exists():raise FileExistsError(dest)
    partial=dest.with_suffix('.partial.json')
    log=read(partial,dict(n=32,setup=[],rows=[]))
    table=manifest()
    cases={c['name']:c for c in table['cases'] if c['name'] in ORDER}
    _,layouts=inputs()
    truth=oracle(layouts[4],[c['key'] for c in cases.values()])
    with ExitStack() as stack:
        enter=stack.enter_context
        w,_=enter(connect(init()))
        builder=enter(guest('build'))
        folder=enter(guest('post'))
        cache=DirectoryCache.for_guest(enter(page_session()),adaptive=True)
        db=enter(server(table,reuse='move'))
        t,s4=table_at(w,4)
        prior=open_directory(w,t,s4,32,packed=True)
        log['setup'].append(counts(w.stats()))
        write(partial,log)
        for lap,label in enumerate(ORDER):
            if lap<len(log['rows']):continue
            title=f'Wait for snapshot 5 · {label} · trial {lap+1} of {len(ORDER)}'
            step(title+' · replaying the 3.60 GB rewrite')
            case=cases[label]
            cache.clear()
            src,idx,raw=channel(w),channel(w),channel(w)
            build=Replay(raw)
            begin=clock()
            table5,s5=table_at(raw,5)
            plus,minus,hops=delta(table5,s4,s5)
            discovered=clock()
            _,stats=reconcile(build,table5,s5,32,plus,minus,prior,folder,engine=builder,packed_layout=True)
            verified=clock()
            # No transfer or planning for this request starts before the
            # writer returns. Pin the committed snapshot independently.
            client,target=table_at(idx,5)
            view=PartitionReader.open(idx,client,target,cache,n=32,packed=True)
            item=view.lookup(case['key'])
            selected=clock()
            calls={}
            def issue(engine,*args,**kwargs):
                start=clock()
                result=invoke(engine,*args,**kwargs)
                calls[engine]=(start,clock())
                return result
            invoke=db.sql
            with patch.object(db,'sql',issue),patch.object(ice_sql,'step',lambda _:None):
                response=item.query(src,db,target,case)
            end=clock()
            assert target.snapshot_id==s5.snapshot_id and stats['rebuilt']==1439 and hops==1
            assert response['batches']==1 and set(calls)=={'Z','D'}
            expected=check(item,layouts[4],truth[case['key']])
            assert response['volume']==expected['bytes']
            assert all(expected[k]==response[k] for k in ('files','gets','groups'))
            first=min(a for a,_ in calls.values())
            answer={e:first-begin+b-a for e,(a,b) in calls.items()}
            row=dict(lap=lap,key=label,plan=expected,at=now(),discover=discovered-begin,
                     writer=verified-begin,lookup=selected-verified,prepare=first-begin,
                     total=end-begin,answer=answer,sql=response['sql'],fetch=response['fetch'],
                     outputs=build.objects,output_bytes=build.bytes,stats=raw.stats(),
                     reader=idx.stats(),data=src.stats(),rebuilt=stats['rebuilt'])
            log['rows'].append(row)
            write(partial,log)
            print(label,'writer s',round(row['writer']/1e9,2),'including SQL s',
                  *[round(answer[e]/1e9,2) for e in 'ZD'],flush=True)
        write(dest,log)
    step('Wait trials complete · checked the new snapshot and both cold SQL answers')

if __name__=='__main__':run()
