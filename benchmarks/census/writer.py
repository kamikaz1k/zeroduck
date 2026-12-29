"""Open-loop writer replays. Timestamps are relative to the arrival clock."""
from time import perf_counter
import argparse,io,gzip,subprocess
import numpy as np
from common import RESULT,manifest,write,read,report,step,now
from fetch import digest
from guest import COMMAND

TICKS=10**9

def unpack(path):
    return np.loadtxt(path,delimiter=',',dtype=np.int64,ndmin=2)

def examine(layout,spec,times):
    n=len(layout['groups'])
    first=spec['first']
    count=(n-first)*spec['rounds']
    rate=spec['rate']
    assert times.shape==(count,5) and (np.diff(times,axis=1)>=0).all()
    period=spec.get('period_ms',0)*1_000_000
    assert not (period and rate) and rate>=0 and period>=0
    elapsed=np.arange(count,dtype=np.int64)
    due=elapsed*TICKS//rate if rate else elapsed//(n-first)*period
    assert (times[:,0]>=due).all()
    done=times[:,-1]
    lag=(times[:,3]-due)/1e6
    end=count*TICKS//rate if rate else spec['rounds']*period
    span=int(done.max())
    deadline=max(end,span)
    outstanding=np.arange(1,count+1)-np.searchsorted(np.sort(times[:,3]),due,side='right')
    parts=layout['groups'][first:]
    f=next(j for j,r in enumerate(layout['files']) if r['first']==first)
    size=sum(o['bytes'] for o in layout['files'][f:])*spec['rounds']
    rows=sum(o['rows'] for o in parts)*spec['rounds']
    index=sum(o['index_bytes'] for o in parts)*spec['rounds']
    per_round=[]
    for j in range(spec['rounds']):
        a,b=j*(n-first),(j+1)*(n-first)
        boundary=b*TICKS//rate if rate else (j+1)*period
        row=dict(p95=round(float(np.percentile(lag[a:b],95,method='higher')),3),
                 pending=int((times[:b,3]>boundary).sum()) if boundary else None)
        if period:
            row.update(complete_ms=round(float(lag[a:b].max()),3),
                       in_window=bool(times[a:b,3].max()<=boundary))
        per_round.append(row)
    def ms(ns):return round(ns/1e6,3)
    def speed(amount):return round(amount*TICKS/deadline,2)
    def tail(p):return round(float(np.percentile(lag,p,method='higher')),3)
    segments=np.diff(times,axis=1)
    return dict(groups=count,entries=rows,parquet_bytes=size,index_bytes=index,
                seconds=round(deadline/TICKS,5),finish_ms=ms(span),p50_ms=tail(50),p95_ms=tail(95),p99_ms=tail(99),
                installed_ms=ms(int(times[:,3].max())),pending=int((times[:,3]>end).sum()) if end else None,
                peak=int(outstanding.max()),drain_ms=ms(max(0,span-end)) if end else None,
                effective_groups=speed(count),effective_MB=speed(size/1e6),effective_Mentries=speed(rows/1e6),
                offer_MB=round(size*rate/count/1e6,2) if rate else round(size*1000/end,2) if period else None,
                mean_us=[round(float(x)/1000,2) for x in segments.mean(axis=0)],
                rounds=per_round)

def publish():
    items=[]
    layout=manifest()
    for file in sorted((RESULT/'writer').glob('*.json')):
        run=read(file,{})
        trace=file.with_suffix('.csv.gz')
        assert run['tag']==file.stem and digest(trace)==run['trace']
        assert examine(layout,run,unpack(trace))==run['measure']
        items.append(run)
    report('builds',items)
    return items

def run(tag,job,workers,rate,rounds,memory=False,disk=False,period_ms=0):
    assert tag and all(c.isalnum() or c=='-' for c in tag)
    assert not (rate and period_ms) and 0<=period_ms<=3600000
    assert not(memory and disk)
    target=RESULT/'writer'/(tag+'.json')
    trace=target.with_suffix('.csv.gz')
    if target.exists() or trace.exists():raise ValueError('writer trace exists')
    layout=manifest()
    first=0 if job=='all' else layout['jobs'][job]['first_group']
    spec=dict(tag=tag,job=job,workers=workers,rate=rate,rounds=rounds,first=first,started=now(),
              source='memory' if memory else 'disk' if disk else 'shared')
    if period_ms:spec['period_ms']=period_ms
    offset=sum(p['index_bytes'] for p in layout['groups'][:first])
    pace=f'{rate:,} groups/s' if rate else 'all at once'
    if period_ms:pace=f'{rounds} jobs, one every {period_ms/1000:g} s'
    step(f'Building the {job} index · {workers} writer(s) · {pace}')
    start=perf_counter()
    r=subprocess.run(COMMAND+['writer',*map(str,(workers,rate,rounds,first,offset)),spec['source'],
                              layout['input']['frames'],str(period_ms)],
                     stdout=subprocess.PIPE,stdin=subprocess.DEVNULL,check=True)
    target.parent.mkdir(parents=True,exist_ok=True)
    t=np.loadtxt(io.BytesIO(r.stdout),delimiter=',',dtype=np.int64,ndmin=2)
    stats=examine(layout,spec,t)
    trace.write_bytes(gzip.compress(r.stdout,mtime=0))
    spec.update(trace=digest(trace),measure=stats,wall=round(perf_counter()-start,3),ended=now())
    write(target,spec)
    publish()
    print(tag,stats,flush=True)
    step('')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('tag')
    p.add_argument('job',choices=['all','bulk','gigabyte','quarter','one'])
    p.add_argument('workers',type=int)
    p.add_argument('rate',type=int)
    p.add_argument('rounds',type=int)
    p.add_argument('--memory',action='store_true')
    p.add_argument('--disk',action='store_true')
    p.add_argument('--period-ms',type=int,default=0)
    run(**vars(p.parse_args()))
