"""Open-loop replacement jobs with concurrent SQL and immutable R2 versions.

The unchanged 26 files retain their exact published objects. Three disjoint
versions of a 27-file partition rotate in turn. Queries specify a particular
snapshot, even if another job has already arrived by the time they start.
"""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from statistics import median
from time import perf_counter_ns as clock,sleep
import argparse,math
import numpy as np
from common import WORK,RESULT,manifest,report,record,step,read,write,now
from fetch import digest
from guest import server,bits,files_for
from pipeline import check_vectors
from storage import FAN,remote,encode
from packs import packet,send_block,finish,restore,offsets,cuts,ROOT,LINK
from train import group_end

NS=10**9
BASE=26
WIDTH=27
ARMS=('D','ZI','Z','DI')
BATCH=12
WITH_READS=(False,True,True,False)

def region(j):
    first=BASE+j%3*WIDTH
    return first,first+WIDTH

def workload(l,j):
    lo,hi=region(j)
    start=group_end(l,lo)
    stop=group_end(l,hi)
    fixed=(1<<group_end(l,BASE))-1
    active=fixed|((1<<stop)-(1<<start))
    return start,stop,active

def expected_files(l,j,arm):
    lo,hi=region(j)
    start,stop,active=workload(l,j)
    hits=bits(l['expected']['low'])
    half=group_end(l,lo+WIDTH//2)
    unknown=(1<<stop)-(1<<half)
    return files_for(active&(hits|unknown) if arm.endswith('I') else active,l)

def prepare(l):
    totals=WORK/'totals.npy'
    assert digest(totals)==l['input']['reference_totals']
    table=np.load(totals,mmap_mode='r')
    c=next(k for k in l['cases'] if k['name']=='low')
    end=group_end(l,BASE)
    answers=[]
    prefix=table[:end,:,c['key']].sum(axis=0,dtype=np.int64)
    versions=[]
    hashes=[]
    files=l['files']
    off=offsets(files)
    assert digest(WORK/'vectors.bin')==l['input']['reference']
    with (WORK/'vectors.bin').open('rb') as fp:
        h=sha256(fp.read(off[BASE]))
        for k in range(3):
            a,b=region(k)
            start,stop,_=workload(l,k)
            count,total=prefix+table[start:stop,:,c['key']].sum(axis=0,dtype=np.int64)
            answers.append(dict(c,count=int(count),total=int(total)))
            versions.append(files[:BASE]+files[a:b])
            fp.seek(off[a])
            proof=h.copy()
            proof.update(fp.read(off[b]-off[a]))
            hashes.append(proof.hexdigest())
    assert len({(x['count'],x['total']) for x in answers})>=2 and len(set(hashes))==3
    return answers,versions,hashes

def verify_mask(l,builder,case,active):
    mask,_=builder.probe(case)
    complete=(bits(l['expected']['low'])|(builder.full^builder.known))&active
    assert mask&active==complete and complete
    return complete

def query(reader,origin,created,arm,case,files):
    start=clock()
    sql=reader.sql(arm[0],case,files)
    return dict(arm=arm,files=files.bit_count(),sent=created,start=start-origin,
                done=clock()-origin,sql=sql)

def replacement(l,producer,reader,ep,base,answers,group,period,first_id):
    files=l['files']
    # Re-pin once per independent block, not on each change.
    producer.pin(producer.full)
    checks=verify_mask(l,producer,answers[0],producer.full)
    assert checks==bits(l['expected']['low'])
    data=[]
    proofs=[]
    queries=[]
    with ThreadPoolExecutor(max_workers=FAN) as upload,ThreadPoolExecutor(max_workers=1) as client:
        origin=clock()+100_000_000
        for j in range(BATCH):
            lo,hi=region(j)
            count=hi-lo
            start,end,active=workload(l,j)
            case=answers[j%3]
            due=j*period*NS
            while (wait:=origin+due-clock())>0:sleep(wait/NS)
            row=dict(id=j,lo=lo,hi=hi,due=due,start=clock()-origin)
            producer.invalidate(start,end)
            initial=verify_mask(l,producer,case,active)
            assert initial.bit_count()>=end-start
            pending=[]
            events=[]
            for r,s in cuts(BASE,BASE+count):
                blocks=[]
                for index in range(r,s):
                    i=lo+index-BASE
                    raw,guest=producer.create(i)
                    check_vectors(raw,i,files[i],l)
                    events.append(dict(id=i,guest=guest,at=clock()-origin))
                    if len(events)==count//2:
                        mark=clock()-origin
                        chosen=verify_mask(l,producer,case,active)
                        row['half']=clock()-origin
                        if reader:
                            arm=ARMS[j%len(ARMS)]
                            choice=files_for(chosen if arm.endswith('I') else active,l)
                            assert choice==expected_files(l,j,arm)
                            stamp=mark if arm.endswith('I') else row['half']
                            queries.append(client.submit(query,reader,origin,stamp,arm,case,choice))
                    blocks.append(encode(index,files[i],raw,True))
                blob=packet(r,s,blocks,first_id+j)
                pending.append(upload.submit(send_block,ep,r,s,blob,origin))
            assert producer.known==producer.full
            final=verify_mask(l,producer,case,active)
            assert final==bits(l['expected']['low'])&active
            refs,sent=zip(*(p.result() for p in pending))
            proof,root=finish(ep,BASE+count,base+list(refs),origin)
            row.update(events=events,root=root,uploads=list(sent),done=clock()-origin)
            proofs.append(proof)
            data.append(row)
            step(f"Rolling updates · block {group+1} · {j+1}/{BATCH} · {(row['done']-due)/NS:.2f} s to publish")
        for j,q in enumerate(queries):data[j]['query']=q.result()
    return dict(jobs=data,period=period,reads=reader is not None),proofs
def summarize(l,d):
    assert d['mode']=='r2' and d['warmup_ns']>0 and len(set(d['sources']))==3
    alone=d['period']==5 and not d.get('encoder',False)
    periods=[5]*4 if alone else [d['period']]
    pattern=WITH_READS if alone else [True]
    blocks=d['blocks']
    results=[]
    allq=[]
    for group,(dt,reads,b) in enumerate(zip(periods,pattern,blocks,strict=True)):
        assert b['period']==dt and b['reads']==reads
        end=0
        delay=[];queue=[];local=[];qend=0
        payload=0;put=0;volume=0
        for j,(row,reload) in enumerate(zip(b['jobs'],b['recovery'],strict=True)):
            lo,hi=region(j)
            assert j==row['id'] and lo==row['lo'] and hi==row['hi']
            assert row['due']==j*dt*NS and row['start']>=max(row['due'],end)
            queue.append((row['start']-row['due'])/NS)
            seq=row['start']
            for i,e in zip(range(lo,hi),row['events'],strict=True):
                assert i==e['id'] and 0<e['guest'] and seq<e['at']
                seq=e['at']
                volume+=l['files'][i]['bytes']
            assert row['events'][WIDTH//2-1]['at']<row['half']<row['events'][WIDTH//2]['at']
            local.append((seq-row['due'])/NS)
            root=row['root']
            assert root['bytes']==ROOT.size+LINK.size*4==reload['root_bytes']
            for (r,s),u in zip(cuts(BASE,BASE+WIDTH),row['uploads'],strict=True):
                assert r==u['lo'] and s==u['hi']
                assert row['events'][s-BASE-1]['at']<=u['start']<u['done']<root['done']
            assert seq<root['done']<=row['done']
            end=row['done']
            for u in [root]+row['uploads']:
                assert u['attempts']==[201] and u['attempted_bytes']==u['bytes'] and not u['reused']
                payload+=u['bytes'];put+=1
            delay.append((end-row['due'])/NS)
            assert len(reload['rows'])==4 and reload['reference']==d['sources'][j%3]
            assert [x['bytes'] for x in reload['rows'][2:]]==[x['bytes'] for x in row['uploads']]
            assert ('query' in row)==reads
            if reads:
                q=row['query']
                arm=ARMS[j%len(ARMS)]
                assert q['arm']==arm and q['files']==expected_files(l,j,arm).bit_count()
                assert row['events'][WIDTH//2-1]['at']<=q['sent']<=row['half']
                assert max(qend,q['sent'])<=q['start']<q['done'] and q['sql']>0
                qend=q['done']
                allq.append(q)
        assert len(delay)==BATCH
        results.append(dict(reads=reads,jobs=BATCH,period=dt,volume=volume,offer_MB=round(volume/1e6/(BATCH*dt),3),
                        median=round(median(delay),3),local=round(median(local),3),
                        max_queue=round(max(queue),3),slowest=round(max(delay),3),
                        on_time=sum(t<=dt for t in delay),published=[round(t,4) for t in delay],
                        remaining=round(max(0,end/NS-BATCH*dt),3),
                        query_drain=round(max(0,qend/NS-BATCH*dt),3),
                        index_bytes=payload,puts=put))
    sql={}
    for arm in ARMS:
        q=[item for item in allq if item['arm']==arm]
        assert len(q)*4==len(allq)
        sql[arm]=dict(n=len(q),median_ms=round(median((x['done']-x['sent'])/1e6 for x in q),3),
                      queue_ms=round(median((x['start']-x['sent'])/1e6 for x in q),3))
    combined={}
    for reads in set(pattern):
        rows=[row for b in blocks if b['reads']==reads for row in b['jobs']]
        dts=[(r['done']-r['due'])/NS for r in rows]
        combined['concurrent' if reads else 'alone']=dict(jobs=len(dts),
            median=round(median(dts),3),p95=round(sorted(dts)[math.ceil(.95*len(dts))-1],3),
            slowest=round(max(dts),3),on_time=sum(t<=d['period'] for t in dts))
    return dict(trials=results,summary=combined,answers=len(allq),sql=sql,restored=sum(x['jobs'] for x in results),
                bytes=sum(x['index_bytes'] for x in results),puts=sum(x['puts'] for x in results),
                logical_bytes=sum(x['volume'] for x in results))

def smoke():
    l=manifest()
    answers,_,_=prepare(l)
    with server(l) as producer:
        producer.pin(producer.full)
        producer.begin_stream()
        for j in (0,1,2,3):
            lo,hi=region(j)
            start,end,active=workload(l,j)
            producer.invalidate(start,end)
            expect=verify_mask(l,producer,answers[j%3],active)
            assert expect.bit_count()>=end-start
            raw,_=producer.create(lo)
            check_vectors(raw,lo,l['files'][lo],l)
            verify_mask(l,producer,answers[j%3],active)
            for arm in ('D','Z'):
                producer.sql(arm,answers[j%3],files_for(active,l))
    print('Four version changes and eight local SQL checks passed')

def label(dt,encoder):return ('supplied' if encoder else 'rolling')+str(dt)

def run(dt,encoder=False,compare=False):
    assert dt in ((2,5) if encoder else (5,10))
    assert not compare or (dt==10 and not encoder)
    name=label(dt,encoder)
    if (RESULT/(name+'.json')).exists():raise FileExistsError(name)
    l=manifest()
    step('Checking three independent replacement snapshots')
    answers,versions,hashes=prepare(l)
    base=[tuple(r) for r in read(WORK/'packs-base.json',{})['refs']]
    assert [(r[0],r[1]) for r in base]==cuts(0,BASE)
    blocks=[];roots=[]
    temp=WORK/(name+'-progress.json')
    order=WITH_READS if dt==5 and not encoder else [True]
    if temp.exists():raise FileExistsError(temp)
    step(f'Rolling jobs · verifying guest input · {dt} s cadence')
    initial=clock()
    with server(l,cache=True,encoder=encoder) as producer,server(l) as client:
        producer.begin_stream()
        client.sql('D',answers[0],files_for(workload(l,0)[2],l))
        client.sql('Z',answers[0],files_for(workload(l,0)[2],l))
        warm=clock()-initial
        with remote() as (ep,*_):
            for idx,reads in enumerate(order):
                first_token=(100000 if encoder else 0)+1000*dt+idx*BATCH
                block,proofs=replacement(l,producer,client if reads else None,ep,base,answers,idx,dt,first_token)
                blocks.append(block)
                roots.append(proofs)
                write(temp,dict(warmup_ns=warm,blocks=blocks,roots=roots,sources=hashes))
        if compare:
            from producer import pair
            pair(l,producer)
    # Start a fresh private session for independent recovery. No guest
    # input files or in-flight upload queues remain.
    recover(dt,encoder)

def recover(dt,encoder=False):
    name=label(dt,encoder)
    p=WORK/(name+'-progress.json')
    saved=read(p,{})
    l=manifest()
    _,versions,hashes=prepare(l)
    assert saved['sources']==hashes and len(saved['blocks'])==(4 if dt==5 and not encoder else 1)
    with remote() as (ep,*_):
        for idx,(b,proofs) in enumerate(zip(saved['blocks'],saved['roots'],strict=True)):
            reloads=b.setdefault('recovery',[])
            for j,proof in enumerate(proofs):
                if j<len(reloads):continue
                step(f'Recovering rolling versions · {idx*BATCH+j+1} of {BATCH*len(saved["blocks"])}')
                path=WORK/'rolling.tmp'
                trial=restore(ep,versions[j%3],proof,path,hashes[j%3])
                path.unlink()
                reloads.append(trial)
                write(p,saved)
    result=dict(mode='r2',period=dt,encoder=encoder,finished=now(),warmup_ns=saved['warmup_ns'],blocks=saved['blocks'],sources=hashes)
    result['summary']=summarize(l,result)
    record(name,result)
    report(name,result['summary'])
    print(result['summary'],flush=True)
    step('')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('task',choices=['smoke','run','recover'])
    p.add_argument('--period',type=int,choices=(2,5,10),default=5)
    p.add_argument('--encoder',action='store_true')
    p.add_argument('--compare-producer',action='store_true')
    args=p.parse_args()
    if args.task=='smoke':smoke()
    elif args.task=='recover':recover(args.period,args.encoder)
    else:run(args.period,args.encoder,args.compare_producer)
