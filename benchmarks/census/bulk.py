"""Replace the same large partition on a fixed clock, with real index I/O.

The physical files are immutable. Rebuilding the same 81 every time tests
churn and cost, not an increase in table size. Fail closed on stale slots.
"""
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from time import perf_counter_ns as clock,sleep
import argparse,secrets
from common import SHARED,WORK,RESULT,manifest,record,report,read,write,step,now
from storage import remote
from packs import cuts,restore
from pipeline import audit,refresh
from rolling import NS,ARMS,BATCH,query
from guest import files_for,server
from planning import selected,payload
from fetch import digest

HALF=40

def prefix(l,pos):
    if pos==len(l['files']):return (1<<len(l['groups']))-1
    return (1<<l['files'][pos]['first'])-1

def expected(l,arm):
    n=l['jobs']['bulk']['first']+HALF if arm.endswith('I') else 0
    return files_for(selected(l,'low',prefix(l,n)),l)

def block(l,ep,producer,client,period,base,save,folder,attempt):
    case=next(q for q in l['cases'] if q['name']=='low')
    batch=l['jobs']['bulk']
    first=batch['first']
    start=batch['first_group']
    size=len(l['groups'])
    rows=[]
    tasks=[]
    with ThreadPoolExecutor(max_workers=1) as pool:
        origin=clock()+100_000_000
        for j in range(BATCH):
            due=j*period*NS
            while (wait:=origin+due-clock())>0:sleep(wait/NS)
            begin=clock()
            arm=ARMS[j%len(ARMS)]
            producer.invalidate(start,size)
            assert producer.known==prefix(l,first)
            assert producer.probe(case)[0]==selected(l,'low',producer.known)
            def installed(i):
                if i+1!=first+HALF:return
                assert producer.known==prefix(l,i+1)
                stamp=clock()-origin
                mask=producer.probe(case)[0]
                assert mask==selected(l,'low',producer.known)
                paths=files_for(mask if arm.endswith('I') else producer.full,l)
                assert paths==expected(l,arm)
                if not arm.endswith('I'):stamp=clock()-origin
                tasks.append(pool.submit(query,client,origin,stamp,arm,case,paths))
            trial=refresh('stream',l,None,None,ep,producer,base,folder,attempt,first,
                generation=300000+period*1000+j,installed=installed,origin=begin)
            assert producer.known==producer.full and len(tasks)==j+1
            assert producer.probe(case)[0]==selected(l,'low',producer.full)
            finish=begin-origin+trial['elapsed']
            rows.append(dict(due=due,start=begin-origin,done=finish,run=trial))
            step(f'3.65 GB changes · one every {period} s · {j+1} of {BATCH} · {(finish-due)/NS:.2f} s from arrival')
            write(save,dict(rows=rows,period=period))
        for item,task in zip(rows,tasks,strict=True):item['query']=task.result()
    return rows

def exposure(delays,cost,period):
    # Expected cost over one interval. At the next arrival none of
    # the old version's changed files can count as covered.
    assert len(delays)+1==len(cost) and period>0
    times=[0]+[min(period,t) for t in delays]+[period]
    assert times==sorted(times)
    return sum((hi-lo)*v for lo,hi,v in zip(times[:-1],times[1:],cost,strict=True))/period

def summarize(l,data):
    period=data['period']
    rows=data['rows']
    assert period in (5,10,20) and len(rows)==BATCH and data['route']=='r2' and data['warmup']>0
    dt=period*NS
    prev=0
    qend=0
    first=l['jobs']['bulk']['first']
    costs=[payload(l,selected(l,'low',prefix(l,i))) for i in range(first,len(l['files'])+1)]
    rolling={'local':[],'root':[]}
    delays=[];working=[];queue=[];stages=[]
    engine={a:[] for a in ARMS}
    for j,row in enumerate(rows):
        assert row['due']==j*dt and row['start']>=max(j*dt,prev)
        trial=row['run']
        assert trial['mode']=='stream' and row['done']==row['start']+trial['elapsed']
        stats=audit(l,trial,checks=3)
        assert trial['mask_checks']==3
        stages.append(stats)
        prev=row['done']
        wait=row['start']-j*dt
        queue.append(wait/NS)
        delays.append((prev-j*dt)/NS)
        working.append(trial['elapsed']/NS)
        inst=[wait+r['verified'] for r in trial['rows']]
        assert inst[-1]<prev-j*dt
        for mode,points in [('local',inst),('root',[prev-j*dt])]:
            arr=costs if mode=='local' else [costs[0],costs[-1]]
            rolling[mode].append({field:exposure(points,[p[field] for p in arr],dt) for field in ('bytes','gets')})
        arm=ARMS[j%len(ARMS)]
        q=row['query']
        assert q['arm']==arm and q['files']==expected(l,arm).bit_count()
        at=trial['rows'][HALF-1]
        assert at['verified']<=q['sent']-row['start']<=at['done']
        assert max(qend,q['sent'])<=q['start']<q['done'] and q['sql']>0
        qend=q['done']
        engine[arm].append(q)
    sql={k:dict(n=len(v),ms=round(median((q['done']-q['sent'])/1e6 for q in v),3),
                queue_ms=round(median((q['start']-q['sent'])/1e6 for q in v),3),
                files=v[0]['files']) for k,v in engine.items()}
    pending=sum(r['done']>BATCH*dt for r in rows)
    duration=max(BATCH*dt,prev)
    volume=sum(s['local_bytes'] for s in stages)
    assert volume==l['jobs']['bulk']['bytes']*BATCH
    return dict(period=period,jobs=BATCH,on_time=sum(x<=period for x in delays),
                p50=round(median(delays),4),p95=round(max(delays),4),median_work=round(median(working),4),
                max_queue=round(max(queue),4),queue=[round(t,4) for t in queue],
                published=[round(t,4) for t in delays],pending=pending,drain=round((duration-BATCH*dt)/NS,4),
                sql_drain=round(max(0,qend-BATCH*dt)/NS,4),bytes=sum(s['written'] for s in stages),
                puts=sum(s['puts'] for s in stages),restored=len(stages),sql=sql,logical_bytes=volume,
                offer_MB=round(volume*1e3/(BATCH*dt),3),effective_MB=round(volume*1e3/duration,3),
                phases={k:round(median(s[k] for s in stages),4) for k in
                        ('hash_read_s','handoff_s','build_s','roundtrip_s','visible','publish_tail','restore_s')},
                mean={key:{k:round(sum(t[k] for t in entries)/BATCH,3) for k in ('bytes','gets')}
                      for key,entries in rolling.items()})

def run(period,only_recover=False):
    tag='bulk'+str(period)
    if (RESULT/(tag+'.json')).exists():raise FileExistsError(tag)
    layout=manifest()
    checkpoint=WORK/(tag+'-progress.json')
    if not only_recover:
        if checkpoint.exists():raise FileExistsError(checkpoint)
        start=layout['jobs']['bulk']['first']
        base=[tuple(r) for r in read(WORK/'packs-base.json',{})['refs']]
        assert [(r[0],r[1]) for r in base]==cuts(0,start)
        assert digest(SHARED/'restored')==layout['input']['reference']
        attempt=secrets.randbelow(2**32-1)+1
        folder=SHARED/'project'/f'q{attempt}'
        folder.mkdir(parents=True,exist_ok=False)
        step(f'3.65 GB jobs · preparing the readers for {period} s intervals')
        try:
            clock0=clock()
            with server(layout,'restored') as producer,server(layout) as client:
                producer.pin(prefix(layout,start))
                producer.begin_stream(compressed=True)
                case=next(k for k in layout['cases'] if k['name']=='low')
                paths=files_for(producer.full,layout)
                for k in ('D','Z'):client.sql(k,case,paths)
                warm=clock()-clock0
                with remote() as (ep,*_):
                    rows=block(layout,ep,producer,client,period,base,checkpoint,folder,attempt)
                write(checkpoint,dict(period=period,rows=rows,warmup=warm))
        finally:
            for f in layout['files'][start:]:
                (folder/f['name']).unlink(missing_ok=True)
            folder.rmdir()
    data=read(checkpoint,{})
    assert data['period']==period and len(data['rows'])==BATCH and data['warmup']>0
    with remote() as (ep,*_):
        for j,item in enumerate(data['rows']):
            trial=item['run']
            if 'recovery' in trial:continue
            step(f'Recovering 3.65 GB versions · {j+1} of {BATCH}')
            path=WORK/(tag+'.tmp')
            proof=trial['token']
            result=restore(ep,layout['files'],proof,path,layout['input']['reference'])
            path.unlink()
            trial.pop('token')
            trial.update(recovery=result,mode='stream',route='r2',warmup_ns=0,mask_checks=3)
            write(checkpoint,data)
    data.update(route='r2',finished=now())
    data['summary']=summarize(layout,data)
    record(tag,data)
    report(tag,data['summary'])
    step('')
    print(data['summary'])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('period',type=int,choices=(5,10,20))
    p.add_argument('--recover',action='store_true')
    opts=p.parse_args()
    run(opts.period,opts.recover)
