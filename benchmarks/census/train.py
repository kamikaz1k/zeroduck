"""Four *different* jobs on a fixed clock, including real R2 index writes."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from time import perf_counter_ns as clock,sleep
from common import WORK,RESULT,write,record,report,manifest,step,now
from guest import server
from fetch import digest
from planning import selected
from packs import cuts,offsets,packet,send_block,finish,restore,ROOT,LINK
from pipeline import check_vectors,check_masks
from storage import encode,remote,FAN

CUMULATIVE=(26,53,80,107)
PERIODS=(5,15)
S=10**9

def group_end(layout,end):
    last=layout['files'][end-1]
    return last['first']+last['groups']

def active(layout,time,period):
    n=CUMULATIVE[min(time//period,3)]
    return (1<<group_end(layout,n))-1

def run_series(layout,reader,ep,period):
    files=layout['files']
    low=next(c for c in layout['cases'] if c['name']=='low')
    reader.pin(0)
    check_masks(reader,layout)
    series=[]
    proofs=[]
    links=[]
    first=0
    step(f'Publishing four different jobs · one every {period} s')
    with ThreadPoolExecutor(max_workers=FAN) as pool:
        t0=clock()+50_000_000
        for j,last in enumerate(CUMULATIVE):
            due=j*period*S
            while (delay:=t0+due-clock())>0:sleep(delay/S)
            row=dict(due=due,start=clock()-t0,first=first,last=last,events=[])
            pending=[]
            for lo,hi in cuts(first,last):
                parts=[]
                for i in range(lo,hi):
                    raw,guest=reader.create(i)
                    check_vectors(raw,i,files[i],layout)
                    ready=clock()-t0
                    # The query pins all files already due even if several
                    # jobs are queued. The index may cover only a prefix.
                    chosen,probe=reader.probe(low)
                    mask=chosen&active(layout,ready,period*S)
                    row['events'].append(dict(id=i,at=ready,guest=guest,probe=probe,
                                              selected=mask.bit_count(),ack=clock()-t0))
                    parts.append(encode(i,files[i],raw,True))
                body=packet(lo,hi,parts,100+period)
                pending.append(pool.submit(send_block,ep,lo,hi,body,t0))
            refs,uploads=zip(*(f.result() for f in pending))
            links.extend(refs)
            proof,root=finish(ep,last,links,t0)
            row.update(uploads=list(uploads),root=root,done=clock()-t0)
            proofs.append(proof)
            series.append(row)
            step(f"Job {j+1}/4 · published in {(row['done']-due)/S:.2f} s from arrival · cadence {period} s")
            first=last
    assert reader.known==reader.full
    check_masks(reader,layout)
    return dict(period=period,jobs=series),proofs

def audit(layout,out):
    assert out['route']=='r2' and out['warmup_ns']>0
    assert [s['period'] for s in out['trials']]==list(PERIODS)
    ng=len(layout['groups'])
    results=[]
    for t in out['trials']:
        dt=t['period']*S
        previous=0
        first=0
        count=0
        delays=[]
        bytes_out=0;puts=0
        jobs=[]
        for j,(last,row,reload) in enumerate(zip(CUMULATIVE,t['jobs'],t['recovery'],strict=True)):
            assert row['due']==j*dt and row['start']>=max(previous,row['due'])
            assert row['first']==first and row['last']==last
            previous=row['start']
            for i,event in zip(range(first,last),row['events'],strict=True):
                assert event['id']==i and previous<event['at']<=event['ack']
                assert event['guest']>0 and event['probe']>0
                previous=event['ack']
                known=(1<<group_end(layout,i+1))-1
                include=selected(layout,'low',known)&active(layout,event['at'],dt)
                assert include.bit_count()==event['selected']
            for pair,u in zip(cuts(first,last),row['uploads'],strict=True):
                lo,hi=pair
                assert lo==u['lo'] and hi==u['hi']
                assert row['events'][hi-first-1]['ack']<=u['start']<u['done']<=row['root']['done']
                count+=1
            root=row['root']
            assert root['bytes']==ROOT.size+LINK.size*count==reload['root_bytes']
            assert previous<=root['done']<=row['done']
            previous=row['done']
            for u in row['uploads']+[root]:
                assert u['attempts']==[201] and not u['reused'] and u['attempted_bytes']==u['bytes']
                bytes_out+=u['bytes'];puts+=1
            assert len(reload['rows'])==count and len(bytes.fromhex(reload['reference']))==32
            if j==3:assert reload['reference']==layout['input']['reference']
            delay=(row['done']-row['due'])/S
            delays.append(delay)
            jobs.append(dict(size=sum(f['bytes'] for f in layout['files'][first:last]),
                       queue=round((row['start']-row['due'])/S,3),
                       first_s=round((row['events'][0]['at']-row['due'])/S,3),
                       local=round((row['events'][-1]['at']-row['due'])/S,3),
                       published=round(delay,3),on_time=delay<=t['period']))
            first=last
        results.append(dict(period=t['period'],jobs=jobs,done=sum(k['on_time'] for k in jobs),
            offer_MB=round(layout['input']['parquet']*1e3/(4*dt),2),
            drain=round(max(0,(previous-4*dt)/S),3),peak=round(max(delays),3),
            bytes=bytes_out,puts=puts,checks=sum(len(x['events']) for x in t['jobs'])))
    return results

def run():
    if (RESULT/'train.json').exists():raise FileExistsError('train')
    l=manifest()
    files=l['files']
    assert len(files)==CUMULATIVE[-1]
    assert digest(WORK/'vectors.bin')==l['input']['reference']
    off=offsets(files)
    hashes={}
    h=sha256()
    with (WORK/'vectors.bin').open('rb') as f:
        for last in CUMULATIVE:
            while f.tell()<off[last]:
                h.update(f.read(min(4<<20,off[last]-f.tell())))
            hashes[last]=h.hexdigest()
    step('Four jobs · verifying the temporary guest copy of the decoded keys')
    start=clock()
    trials=[];roots=[]
    with server(l,'local',cache=True) as reader:
        reader.begin_stream()
        warm=clock()-start
        with remote() as (ep,*_):
            for p in PERIODS:
                series,receipts=run_series(l,reader,ep,p)
                trials.append(series)
                roots.append(receipts)
                write(WORK/'train-progress.json',dict(trials=trials,roots=roots))
            step('Recovering all eight committed versions from private R2')
            for series,proofs in zip(trials,roots,strict=True):
                recovered=[]
                for end,proof in zip(CUMULATIVE,proofs,strict=True):
                    path=WORK/'train.tmp'
                    result=restore(ep,files[:end],proof,path,hashes[end])
                    recovered.append(result)
                    path.unlink()
                series.update(recovery=recovered)
    out=dict(route='r2',warmup_ns=warm,finished=now(),trials=trials)
    out['summary']=audit(l,out)
    record('train',out)
    report('train',out['summary'])
    print(out['summary'],flush=True)
    step('')

if __name__=='__main__':run()
