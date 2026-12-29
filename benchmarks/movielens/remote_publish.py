"""Time writer visibility and content-addressed R2 index publication.

The original Parquet files already exist. The host receives complete,
verified ZeroLang vectors, schedules up to four PUTs and writes one
immutable root after all segments have been acknowledged. No latest pointer.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
from statistics import mean
from struct import Struct
from time import perf_counter_ns as clock
import argparse,math,os,tempfile

from live import RESULTS,now,write,read
from prepare import TARGET
from r2_private import bridge,request
from remote_burst import COUNT,NS,wait_until
from remote_data import HERE
from remote_guest import build,guest,install,route
from remote_run import progress
from remote_window import fixtures

PATH=RESULTS/'remote-controls/movie-publish.json'
FIRST=[(100,1),(500,16),(500,1),(100,16)]
ORDER=FIRST+FIRST[::-1]
HEADER=Struct('<4s32sII')
ENTRY=Struct('<32sI')
SIZE=Struct('<I')
FULL=(1<<COUNT)-1

def key(digest):
    assert len(digest)==32
    return 'indexes-v1/'+digest.hex()+'.zdi'

def upload(ep,data,origin):
    start=clock()-origin
    digest=sha256(data).digest()
    code,h,_=request(ep,'PUT',key(digest),data)
    assert code==201 and h['x-storage']==ep.mode and h['x-source']==digest.hex()
    return digest,dict(start=start,done=clock()-origin,size=len(data))

def download(ep,digest):
    name=key(digest)
    code,h,_=request(ep,'HEAD',name)
    assert code==200 and h['x-storage']==ep.mode and h['x-source']==digest.hex()
    n=int(h['x-size'])
    assert HEADER.size<n<=1048576
    code,g,body=request(ep,'GET',name,extra={'If-Match':h['etag'],'Range':f'bytes=0-{n-1}'})
    assert code==206 and h['etag']==g['etag'] and g['x-storage']==ep.mode
    assert g['content-range']==f'bytes 0-{n-1}/{n}' and len(body)==n
    assert g['x-source']==digest.hex() and sha256(body).digest()==digest
    return body

def segment(epoch,offset,entries):
    assert len(entries) in (1,16) and 0<=offset<=COUNT-len(entries)
    return HEADER.pack(b'ZDI1',epoch,offset,len(entries))+b''.join(
        ENTRY.pack(bytes.fromhex(obj.sha),len(raw))+raw for obj,raw in entries)

def decode(data,epoch,start,width,sources,hashes):
    assert HEADER.unpack_from(data)==(b'ZDI1',epoch,start,width)
    cursor=HEADER.size
    frames=[]
    for j in range(start,start+width):
        version,n=ENTRY.unpack_from(data,cursor)
        cursor+=ENTRY.size
        assert version.hex()==sources[j].sha and 4<=n<=524292 and n%4==0
        raw=data[cursor:cursor+n]
        assert len(raw)==n and raw[:4]==b'ZDK1' and sha256(raw).hexdigest()==hashes[j]
        frames.append(SIZE.pack(n)+raw)
        cursor+=n
    assert cursor==len(data)
    return b''.join(frames)

def publish(ep,invoke,probes,sources,rate,width,pool):
    install(invoke,probes[0],0)
    for case in probes:route(invoke,case,0)
    epoch=os.urandom(32)
    origin=clock()+20_000_000
    visible=[];pending=[];futures=[]
    for j,o in enumerate(sources):
        due=j*NS//rate
        wait_until(origin+due)
        reply,raw=invoke('U E '+str(j))
        visible.append(clock()-origin)
        assert reply[0]=='indexed'
        pending.append((o,raw))
        if len(pending)==width:
            encoded=segment(epoch,j+1-width,pending)
            futures.append(pool.submit(upload,ep,encoded,origin))
            pending=[]
    assert not pending and len(futures)==COUNT//width
    ids,segments=zip(*(job.result() for job in futures))
    manifest=HEADER.pack(b'ZDM1',epoch,width,len(ids))+b''.join(ids)
    token,root=upload(ep,manifest,origin)
    for case in probes:route(invoke,case,FULL)
    return token,dict(rate=rate,width=width,visible=visible,segments=list(segments),root=root)

def fetch_vectors(ep,token,trial,pool,sources,hashes,out):
    start=clock()
    manifest=download(ep,token)
    magic,epoch,width,n=HEADER.unpack_from(manifest)
    assert magic==b'ZDM1' and width==trial['width'] and n*width==COUNT
    assert len(manifest)==HEADER.size+32*n==trial['root']['size']
    ids=[manifest[j:j+32] for j in range(HEADER.size,len(manifest),32)]
    assert len(set(ids))==n
    segments=list(pool.map(lambda h:download(ep,h),ids))
    fetched=clock()
    assert [len(s) for s in segments]==[s['size'] for s in trial['segments']]
    with (out/'vectors').open('xb') as f:
        for i,data in enumerate(segments):
            f.write(decode(data,epoch,i*width,width,sources,hashes))
    return dict(fetch_ns=fetched-start,verified_ns=clock()-start,gets=n+1,heads=n+1,
                bytes=len(manifest)+sum(map(len,segments)),vectors=COUNT)

def recover(ep,token,trial,pool,sources,hashes,probes):
    with tempfile.TemporaryDirectory(dir=TARGET,prefix='r2-') as tmp:
        out=Path(tmp)
        report=fetch_vectors(ep,token,trial,pool,sources,hashes,out)
        width=trial['width']
        with guest(out,'movie',COUNT) as invoke:
            install(invoke,probes[0],FULL)
            for case in probes:route(invoke,case,FULL)
            # A missing segment must never turn into an authoritative negative.
            known=FULL^((1<<width)-1)
            install(invoke,probes[0],known)
            for case in probes:route(invoke,case,known)
    return dict(report,probes=2*len(probes))

def known(trial,local):
    end=COUNT*NS//trial['rate']
    values=trial['visible'] if local else [s['done'] for s in trial['segments'] for _ in range(trial['width'])]
    return sum((t<=end)<<j for j,t in enumerate(values))

def capacity(data):
    """Optimistic rate if in-flight times hold and four slots stay busy."""
    values=[]
    for rate,width in sorted(FIRST):
        trials=[t for t in data['trials'] if (t['rate'],t['width'])==(rate,width)]
        durations=[s['done']-s['start'] for t in trials for s in t['segments']]
        assert len(durations)==2*COUNT//width and min(durations)>0
        sec=mean(durations)/NS
        values.append(dict(rate=rate,width=width,put_ms=round(sec*1000,2),
            files_per_s=round(4*width/sec,1),slots=round(rate*sec/width,2)))
    return values

def audit(data):
    assert __debug__ and data['route'] in ('local','r2') and data['index']['vectors']==COUNT
    assert [(t['rate'],t['width']) for t in data['trials']]==ORDER
    records={}
    for t in data['trials']:
        rate,w=t['rate'],t['width']
        end=COUNT*NS//rate
        visible,segments,root,restored=t['visible'],t['segments'],t['root'],t['restored']
        assert len(visible)==COUNT and len(segments)==COUNT//w
        assert all(0<s['start']<s['done']<=root['start'] for s in segments)
        assert root['start']<root['done'] and root['size']==HEADER.size+32*len(segments)
        assert sum(s['size']-HEADER.size for s in segments)==data['index']['bytes']+32*COUNT
        assert restored['gets']==restored['heads']==len(segments)+1
        assert restored['bytes']==root['size']+sum(s['size'] for s in segments)
        assert 0<restored['fetch_ns']<=restored['verified_ns']
        assert restored['vectors']==COUNT and restored['probes']==16
        entry=[];stored=[]
        for j,tick in enumerate(visible):
            due=j*NS//rate
            assert (not j or visible[j-1]<tick) and due<=tick<=segments[j//w]['start']
            entry.append((tick-due)/1e6)
            stored.append((segments[j//w]['done']-due)/1e6)
        assert not (known(t,False)&~known(t,True))
        row=dict(visible=entry,stored=stored,
            local_pending=COUNT-known(t,True).bit_count(),remote_pending=COUNT-known(t,False).bit_count(),
            root_ms=root['done']/1e6,drain_ms=max(0,root['done']-end)/1e6,
            fetch_ms=restored['fetch_ns']/1e6,puts=len(segments)+1,bytes=restored['bytes'])
        records.setdefault((rate,w),[]).append(row)
    result=[]
    for (rate,w),pair in sorted(records.items()):
        assert len(pair)==2
        def p95(name):
            values=sorted(x for row in pair for x in row[name])
            return round(values[math.ceil(len(values)*.95)-1],3)
        avgs={k:round(mean(r[k] for r in pair),3) for k in pair[0] if k not in ('visible','stored')}
        result.append(dict(rate=rate,width=w,visible_p95=p95('visible'),stored_p95=p95('stored'),**avgs))
    return result

def run(mode):
    real=mode=='r2'
    out=PATH if real else HERE/PATH.name
    tmp=HERE/'publish.partial.json'
    receipts=HERE/'publish-roots.json'
    if real and (out.exists() or tmp.exists() or receipts.exists()):
        raise RuntimeError('review previous publication receipts')
    bucket=os.environ.get('ZERODUCK_R2_BUCKET','') if real else 'zeroduck-local-test'
    def step(message):
        if real:progress(message)
    with tempfile.TemporaryDirectory(dir=TARGET,prefix='r2-') as d:
        folder=Path(d)
        sources,cases,hashes=fixtures(folder,True)
        probes=cases['append']
        result=dict(route=mode,started=now(),index=build(folder,'movie',hashes),
                    fixture=sha256(''.join(o.sha for o in sources).encode()).hexdigest(),trials=[])
        tokens=[]
        step('Checking the private index writer')
        # A local Wrangler instance owns ephemeral storage. Retain it across
        # both phases only in offline tests. R2 recovery uses a new session.
        offline=bridge(bucket,local=True) if not real else nullcontext(None)
        with offline as local,ThreadPoolExecutor(max_workers=4) as pool:
            def session():return bridge(bucket) if real else nullcontext(local)
            with session() as (ep,*_),guest(folder,'movie',COUNT) as invoke:
                assert invoke('L')==['loaded']
                for j,(rate,width) in enumerate(ORDER,1):
                    step(f'Private index writes · {j} of 8 · {rate}/s · {width} per segment')
                    token,trial=publish(ep,invoke,probes,sources,rate,width,pool)
                    tokens.append(token)
                    result['trials'].append(trial)
                    if real:
                        write(receipts,[h.hex() for h in tokens])
                        write(tmp,result)
            with session() as (ep,*_):
                for j,(token,trial) in enumerate(zip(tokens,result['trials'],strict=True),1):
                    step(f'Checking cold index recovery · {j} of 8')
                    trial['restored']=recover(ep,token,trial,pool,sources,hashes,probes)
                    if real:write(tmp,result)
    result.update(finished=now(),summary=audit(result))
    write(out,result)
    if real:
        tmp.unlink()
        progress('')
    for row in result['summary']:print(row)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['local','r2'])
    run(p.parse_args().mode)
