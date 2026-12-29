"""Issue ten actual SQL statements during an R2 index handoff.

The reset fixture is the dedicated stage_bench prefix only. It retains
the full-coverage and full-scan control for the same closed files. Five
clients share each VM's reader and page cache. All plans bind the same
committed version. Notification permits a recheck, never an answer.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
from threading import Event
import argparse,json,secrets,sys

from common import now,read,write,progress_message
from ice_catalog import OneTable,validate_snapshot
from ice_guest import guest,page_session
from ice_handoff import DraftBuilder
from ice_limits import Budget,CapacityError
from ice_parts import Writer,PartitionReader,DirectoryCache
from ice_stage import Capture
from ice_store import clock,connect
from live_roles import Actor,event,both,stats,total,snapshot
from native_io import Rejected
from native_pipe import relay
from native_reader import native,Schedule
from native_study import statement,expected,describe
from stage_bench import channel,run
from stage_trials import Campaign,build_control

CLIENTS=5


def matched(masks):
    return {p.split('/')[-1][:-8]:v for p,v in masks.items()}


class Arrivals:
    """One table subscriber, one cache and five independent guest SQL pipes."""
    def __init__(self,w,stack):
        self.w=w
        # Avoid unintentionally dispatching ten simultaneous 3.6 GB scans.
        # A budget exception is recorded as a failed query. Never count it as
        # a successful zero-byte lookup.
        self.cache=DirectoryCache.for_guest(stack.enter_context(page_session()),
                                            Budget(data=8<<20),adaptive=True)
        stack.callback(self.cache.pages.close)
        self.channels=[stack.enter_context(relay()) for _ in range(CLIENTS)]
        self.base=None

    def apply(self,ev,*,action,key,ack=0,rate=30000):
        w=self.w
        sql=statement(key)
        if action=='warm':
            t=OneTable(w).load_table()
            s=snapshot(t,ev)
            self.base=PartitionReader.open(w,t,s,self.cache,packed=True)
            hit=self.base.lookup(key)
            return dict(matched=matched(hit.masks),traffic=stats(w))
        if action=='retained':
            v=self.base
            if event(v.table,v.s)!=ev:raise ValueError('wrong old version')
            old,plan=native(v,v.table,v.s,sql,pipe=self.channels[0])
            return dict(matched=matched(plan.masks),answer=old['answer'],traffic=stats(w))
        if action!='arrive' or not ack or not self.base:raise ValueError('unprepared query')
        arrived=clock()
        t=OneTable(w).load_table()
        s=snapshot(t,ev)
        if self.base.s.snapshot_id!=s.parent_snapshot_id:raise ValueError('not the next commit')
        admitted=clock()
        ready=Event()
        schedule=Schedule(predicted_ms=3000,allowance_ms=10000,bytes_per_ms=rate)
        def execute(channel):
            start=clock()
            try:
                row,plan=native(self.base,t,s,sql,schedule=schedule,waiter=ready.wait,pipe=channel)
                row.update(matched=matched(plan.masks))
            except (CapacityError,Rejected) as exc:
                # Keep both kinds visible. The native guest does not label
                # every rejection with a reason. Never infer a budget miss.
                row=dict(failed=type(exc).__name__)
            row.update(start_ns=start-ack,done_ns=clock()-ack)
            return row
        with ThreadPoolExecutor(max_workers=CLIENTS) as pool:
            jobs=[pool.submit(execute,c) for c in self.channels]
            # A separate notification can be lost, delayed, or wrong. Only
            # wake on a message for this snapshot. The native recheck still
            # has to open and validate the committed root.
            notice=json.loads(sys.stdin.readline())
            if notice.get('published')==ev:ready.set()
            signaled=clock()
            rows=[q.result() for q in jobs]
        return dict(arrived_ns=arrived-ack,admitted_ns=admitted-ack,notified_ns=signaled-ack,
                    traffic=stats(w),queries=rows)


def evaluate(report,case,hits,control):
    if len(report['readers'])!=2 or any(len(r['queries'])!=CLIENTS for r in report['readers']):
        raise ValueError('incomplete arrivals')
    rows=[q for r in report['readers'] for q in r['queries']]
    indexed,scan=(control[k]['volume'] for k in ('indexed','scan'))
    if not 0<indexed<scan:raise ValueError('expected a selective control')
    for r in rows:
        if r.get('failed'):continue
        masks=r.pop('matched')
        if r['answer']!=expected(case):raise ValueError('incorrect SQL')
        if r['lag']:
            if not all(masks.get(k,0)&x==x for k,x in hits.items()):raise ValueError('unsafe fallback')
        elif masks!=hits or r['data_bytes']!=indexed:raise ValueError('different selection')
    valid=[q for q in rows if not q.get('failed')]
    report['completed']=len(valid)
    report['covered']=sum(not q['lag'] for q in valid)
    report['observed']=dict(data_bytes=sum(q['data_bytes'] for q in valid),
                            index_bytes=sum(q['index_bytes'] for q in valid),
                            index_gets=sum(q['index_gets'] for q in valid),
                            data_gets=sum(q['data_gets'] for q in valid))
    if len(valid)!=len(rows):return
    traffic=report['readers']
    measured=sum(r['traffic']['query']['rx'] for r in traffic)
    for r in traffic:
        data=r['traffic']['query']
        if (data.get('joined') or data['GET']<sum(q['data_gets'] for q in r['queries']) or
                data['rx']<sum(q['data_bytes'] for q in r['queries'])):
            raise ValueError('undercharged reads')
    baseline=1000*indexed
    immediate=990*indexed+10*scan
    after=990*indexed+measured
    report['projection']=dict(fully_covered=baseline,immediate=immediate,with_wait=after,
                              avoided_fraction=(immediate-after)/(immediate-baseline),
                              observed_early_bytes=measured,assumed_covered_count=990)
    report['wait_ms']=describe([r['waited_ns']/1e6 for r in rows])
    report['complete_ms']=describe([r['done_ns']/1e6 for r in rows])


def study(w,area,save,record,*,large=True,isolated=True,share_metadata=False):
    t=OneTable(w).load_table()
    c=Campaign(w,t,area,large)
    base=c.reset()
    key=c.case['key']
    out=dict(at=now(),storage=w.ep.mode,large=large,share_metadata=share_metadata,
             method='closed verified files, live commit, 2 subscriber processes with 5 simultaneous SQL sessions each',
             max_data_bytes_per_request=8<<20,wait_hint_ms=3000,allowance_ms=10000,bytes_per_ms=30000 if large else 1,
             setup=stats(w),input_files=len(c.removed),output_files=len(c.added),
             output_bytes=sum(f.file_size_in_bytes for f in c.added.values()))
    with ExitStack() as stack:
        pub=stack.enter_context(Actor(w,'publisher'))
        readers=[stack.enter_context(Actor(w,x,isolated=isolated,early=True,share_metadata=share_metadata))
                 for x in ('reader-a','reader-b')]
        out['kernels']=len({p.kernel for p in [*readers,pub]})
        if isolated and out['kernels']!=3:raise ValueError('missing isolation')
        old=event(t,base)
        out['warm']=both(readers,old,action='warm',key=key)
        for row in out['warm']:
            del row['observed']
            if row.pop('matched')!=c.old:raise ValueError('bad old mask')
        out['adopt']=pub.call(old,adopt=True)
        if out['adopt']['status']!='adopted':raise ValueError('missing checkpoint')
        engine=stack.enter_context(guest('build'))
        folder=stack.enter_context(guest('post'))
        wr=Writer(channel(w),engine,folder,packed=True)
        wr.restore(t,base)
        cap=stack.enter_context(Capture(engine))
        wr.w.data.clear()
        w.data.clear()
        print(now(),'warmed ten sessions, staging closed outputs',flush=True)
        for p in c.added:
            raw=(area/'closed'/p.split('/')[-1][:-8]).read_bytes() if large else c.raw
            cap.add(p,raw)
        hook=DraftBuilder(wr,t,c.removed,cap)
        target=build_control(t,c.removed,c.added,hook)
        ack=t.catalog.commit_ns
        ev=event(t,target)
        for r in readers:r.send(dict(ev=ev,action='arrive',key=key,ack=ack,rate=out['bytes_per_ms']))
        dispatched=clock()
        received=pub.call(ev,draft=hook.ref)
        published=clock()
        for r in readers:r.send(dict(published=ev))
        if (received['status']!='published' or not received['build']['staged']
                or received['traffic'].get('dictionary') or hook.metrics['rebuilt_files']):
            raise ValueError('unexpected fallback')
        out.update(sequence=target.sequence_number,producer=stats(w),stage=stats(wr.w),
                   dispatch_ns=dispatched-ack,publish_ns=published-ack,publisher=received)
        print(now(),'published in',out['publish_ns']/1e9,'s',flush=True)
        out['readers']=[r.receive(180) for r in readers]
        evaluate(out,c.case,c.hits,record['control'])
        write(save,out)
        if out['completed']!=10:raise ValueError('incomplete workload')
        out['retained']=both(readers,old,action='retained',key=key)
        for row in out['retained']:
            del row['observed']
            if row.pop('matched')!=c.old or row['answer']!=expected(c.case):
                raise ValueError('previous snapshot changed')
        c.check(validate_snapshot(t),c.after)
        out['finished']=now()
        write(save,out)
        print(out['covered'],'covered',out['projection'],out['wait_ms'],flush=True)


def compare(w,area,save,record,pairs,*,large=True,isolated=True,progress=False):
    """Each member gets a new commit, fresh actors and ten independent plans."""
    if pairs not in (2,4):raise ValueError('expected one or two blocks of four')
    out=dict(at=now(),storage=w.ep.mode,pairs=pairs,order='ABBA',trials=[])
    for i in range(2*pairs):
        share=i%4 in (1,2)
        w.data.clear()
        path=save.with_name(save.stem+f'-{i+1}.json')
        if path.exists():raise FileExistsError(path)
        mode='sharing identical metadata reads' if share else 'independent requests'
        message=f'Burst {i+1} of {2*pairs} · {10*i} answers checked · {mode}'
        print(now(),message,flush=True)
        if progress:progress_message(message)
        try:
            study(w,area,path,record,large=large,isolated=isolated,share_metadata=share)
        except Exception as exc:
            failed=read(path,{})
            failed.update(error=type(exc).__name__,share_metadata=share)
            out['trials'].append(failed)
            write(save,out)
            raise
        row=read(path,None)
        if not row or not row.get('finished'):raise ValueError('missing trial receipt')
        out['trials'].append(row)
        write(save,out)
        merged=total({j:total(r['traffic']) for j,r in enumerate(row['readers'])})
        print(now(),merged['GET']+merged['HEAD'],'requests',merged['rx'],'bytes',flush=True)
        if progress:
            progress_message(f"{10*(i+1)} of {20*pairs} SQL answers checked · last ten used "
                             f"{merged['GET']+merged['HEAD']} requests and {merged['rx']/1e6:.2f} MB")
    out['finished']=now()
    write(save,out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',type=Path,required=True)
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--local',action='store_true')
    p.add_argument('--shared',action='store_true',help='local rehearsal on one guest')
    p.add_argument('--share-metadata',action='store_true',help='join identical in-flight metadata reads per reader')
    p.add_argument('--pairs',type=int,choices=[2,4],help='alternate ordinary and shared reads in blocks of four')
    p.add_argument('--progress',action='store_true',help='report the current burst on the dashboard')
    a=p.parse_args()
    if a.pairs and a.share_metadata:p.error('paired tests select both modes')
    if a.save.exists():raise FileExistsError(a.save)
    def execute(w,record):
        kw=dict(large=not a.local,isolated=not a.shared)
        if a.pairs:compare(w,a.dir,a.save,record,a.pairs,progress=a.progress,**kw)
        else:study(w,a.dir,a.save,record,share_metadata=a.share_metadata,**kw)
    if a.local:
        a.dir.mkdir(parents=True,exist_ok=False)
        with connect(secrets.token_hex(8),local=True) as (w,_):
            record=run(w,False,a.dir/'result.json',full=True,isolated=not a.shared)
            execute(w,record)
    else:
        record=read(a.dir/'result.json',None)
        if not (record and record.get('finished') and record['storage']=='R2' and record['large']
                and record.get('control') and not a.shared):
            p.error('need the dedicated large R2 study and both isolated reader VMs')
        with connect((a.dir/'run').read_text().strip()) as (w,_):
            execute(w,record)
