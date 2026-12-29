"""Pace actual MovieLens builds against a fixed clock, without query traffic.

The files are already in the private bucket. Only their visibility times
are simulated. Measure through the in-order acknowledgement of each index
entry. Writer capture has the decoded keys in memory before visibility.
"""
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
from statistics import mean
import argparse, tempfile, time

from live import RESULTS, write, now
from prepare import TARGET
from remote_data import HERE
from remote_guest import build, guest, install, route
from remote_store import Transport
from remote_window import fixtures
from remote_run import progress

NS=10**9
COUNT=64
RECORD=RESULTS/'remote-controls'/'movie-burst.json'
# Repeat with build methods, rates and order reversed.
FIRST=[(100,0),(500,4),(100,1),(500,1),(100,4),(500,0)]
ORDER=FIRST+FIRST[::-1]

def wait_until(due):
    while (remaining:=due-time.perf_counter_ns())>0:time.sleep(remaining/NS)

def burst(root,invoke,objects,probes,store,rate):
    # Pin a new generation without any entries, leaving old versions
    # in their physical slots to check that stale hits cannot be trusted.
    install(invoke,probes[0],0)
    for case in probes:route(invoke,case,0)
    rows=[]
    origin=time.perf_counter_ns()+20_000_000
    def stamp():return time.perf_counter_ns()-origin
    def fetch(j,obj):
        wait_until(origin+j*NS//rate)
        start=stamp()
        data=store.get(obj.spans[0])
        return start,stamp(),data
    if store:
        pending=[store.pool.submit(fetch,j,o) for j,o in enumerate(objects)]
    for j,obj in enumerate(objects):
        due=j*NS//rate
        if store:
            start,received,(data,backend,retries,partial)=pending[j].result()
            part=obj.spans[0]
            assert sha256(data).digest()==part.sha
            size=len(data)+partial
            header,tail=store.meta[j]
            with (root/f'group{j}.parquet').open('xb') as f:
                f.write(header)
                f.seek(part.lo);f.write(data)
                f.seek(obj.size-len(tail));f.write(tail)
        else:
            wait_until(origin+due)
            start=received=stamp()
            size=retries=0
            backend='writer'
        sent=stamp()
        status,made,installed,n=invoke('U '+('P' if store else 'W')+' '+str(j))
        done=stamp()
        assert status=='indexed'
        rows.append(dict(due=due,start=start,received=received,sent=sent,done=done,source=backend,
                         make_ns=int(made),install_ns=int(installed),output=int(n),bytes=size,retries=retries))
    for case in probes:route(invoke,case,(1<<COUNT)-1)
    if store:
        for j in range(COUNT):(root/f'group{j}.parquet').unlink()
        assert all(f.done() for f in pending)
    return rows

def audit(data):
    assert data['route'] in ('local','r2')
    assert data['index']['vectors']==COUNT
    if data['route']=='r2':
        assert data['objects']['head']==COUNT and data['objects']['check_get']==1
    assert [(x['rate'],x['workers']) for x in data['trials']]==ORDER
    sizes=[r['output'] for r in data['trials'][0]['entries']]
    assert sum(sizes)+4*COUNT==data['index']['bytes']
    lengths=data['lengths']
    assert len(lengths)==COUNT and sum(lengths)==1596218
    for m in (1,4):
        setup=data['setup'][str(m)]
        assert setup['gets']-setup['retry']==2*COUNT
        assert set(setup['responses'])==({'R2'} if data['route']=='r2' else {'local'})
    out=[]
    for t in data['trials']:
        rate=t['rate'];workers=t['workers'];entries=t['entries']
        assert len(entries)==COUNT and [r['output'] for r in entries]==sizes
        latency=[]
        previous=0
        for j,r in enumerate(entries):
            assert r['due']==j*NS//rate
            assert r['due']<=r['start']<=r['received']<=r['sent']<r['done']
            assert r['make_ns']>0 and r['install_ns']>0
            assert previous<=r['sent']
            previous=r['done']
            if workers:
                assert r['source']==('R2' if data['route']=='r2' else 'local')
                assert r['bytes']>=lengths[j] and (r['retries']>0 or r['bytes']==lengths[j])
            else:assert r['source']=='writer' and r['retries']==r['bytes']==0
            latency.append((previous-r['due'])/1e6)
        end=COUNT*NS//rate
        out.append(dict(rate=rate,workers=workers,latency=latency,
            pending=sum(r['done']>end for r in entries),finish_ms=previous/1e6,
            drain_ms=max(0,previous-end)/1e6,
            gets=sum(1+r['retries'] for r in entries) if workers else 0,
            bytes=sum(r['bytes'] for r in entries)))
    summary=[]
    for rate in (100,500):
        for w in (0,1,4):
            paired=[r for r in out if r['rate']==rate and r['workers']==w]
            assert len(paired)==2
            lag=sorted(v for r in paired for v in r['latency'])
            summary.append(dict(rate=rate,workers=w,
                p50_ms=round((lag[63]+lag[64])/2,3),p95_ms=round(lag[121],3),
                trials=[round(r['finish_ms'],3) for r in paired],
                **{k:round(mean(r[k] for r in paired),3)
                   for k in ('pending','finish_ms','drain_ms','gets','bytes')}))
    return summary

def exposure(updates,reads):
    """Expected cold query traffic while this fixed window drains.

    Both use fixtures() in the same file order. Integrate the time a
    missing entry would have let the reader skip its file. Use only
    post-burst times, so every indexed and unindexed file is live.
    """
    assert updates['route']==reads['route']=='r2'
    sizes=reads['spans'][:COUNT]
    assert all(0<a<b for a,b in zip(updates['lengths'],sizes,strict=True))
    masks=[int(r['mask'],16) for r in reads['panels']['append']
           if r['arm']=='DI' and r['lag']=='0']
    assert len(masks)==8 and min(masks)>0
    misses=[mean(1-((bits>>j)&1) for bits in masks) for j in range(COUNT)]
    def metrics(weights):
        return dict(gets=round(sum(weights),5),
                    bytes=round(sum(x*n for x,n in zip(weights,sizes,strict=True)),3))
    fresh=metrics([1-x for x in misses])
    ref=reads['summary']['append']['arms'][1]['D']
    assert fresh['gets']==ref['gets'] and fresh['bytes']==ref['bytes']
    output=[]
    for row in updates['summary']:
        rate=row['rate'];w=row['workers']
        trials=[t for t in updates['trials'] if (t['rate'],t['workers'])==(rate,w)]
        assert len(trials)==2
        end=COUNT*NS//rate
        waits=[[max(0,r['done']-end) for r in trial['entries']] for trial in trials]
        assert row['pending']==mean(sum(t>0 for t in seq) for seq in waits)
        def penalty(weight):
            return metrics([p*mean(weight(t) for t in pair) for p,pair in zip(misses,zip(*waits),strict=True)])
        at={str(ms):penalty(lambda t:t>ms*10**6) for ms in (0,100,500,1000,2000,5000)}
        integral=penalty(lambda t:t/NS)
        output.append(dict(rate=rate,workers=w,extra=at,per_qps=integral))
    return dict(fresh=fresh,rows=output)

def run(mode):
    real=mode=='r2'
    output=RECORD if real else HERE/RECORD.name
    if real and output.exists():raise RuntimeError('already recorded')
    if real and (HERE/'burst.partial.json').exists():raise RuntimeError('review the incomplete index trial')
    if real:from r2_private import private
    with tempfile.TemporaryDirectory(dir=TARGET,prefix='r2-') as tmp,ExitStack() as stack:
        root=Path(tmp)
        sources,cases,hashes=fixtures(root,refresh=True)
        ids=list(range(COUNT))
        result=dict(route=mode,started=now(),index=build(root,'movie',hashes),setup={},trials=[],
                     fixture=sha256(''.join(o.sha for o in sources).encode()).hexdigest(),
                     lengths=[o.spans[0].hi-o.spans[0].lo for o in sources])
        if real:progress('Private R2 · verifying inputs for 64-file update bursts')
        endpoint=stack.enter_context(private(sources,ids)) if real else None
        result['objects']=endpoint.stats if real else None
        invoke=stack.enter_context(guest(root,'movie',COUNT))
        assert invoke('L')==['loaded']
        stores={0:None}
        for w in (1,4):
            stores[w]=stack.enter_context(Transport(sources,mode,w,endpoint))
            result['setup'][str(w)]=stores[w].admit(ids,None)
        for j,(rate,w) in enumerate(ORDER,1):
            label='writer' if not w else f'{w} in flight'
            if real:progress(f'Index updates · {j} of {len(ORDER)} · {rate}/s · {label}')
            entries=burst(root,invoke,sources,cases['append'],stores[w],rate)
            result['trials'].append(dict(rate=rate,workers=w,entries=entries))
            if real:write(HERE/'burst.partial.json',result)
    result.update(finished=now(),summary=audit(result))
    write(output,result)
    if real:
        (HERE/'burst.partial.json').unlink()
        progress('')
    for item in result['summary']:print(item)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['local','r2'])
    run(p.parse_args().mode)
