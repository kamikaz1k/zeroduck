"""Measure how long the same R2 groups actually remain uncovered after a commit."""
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys,tempfile,time

from live import RESULTS,write
from remote_data import TARGET,HERE,ORDERS_SHA,order_cases,source
from remote_guest import build,guest,install,route
from remote_store import Transport
from remote_run import progress

def rebuild(root,invoke,obj,store,case,checkpoints=None):
    # One immutable file arrives as a single commit, with its metadata
    # already available. Old slot contents must not cover the new version.
    install(invoke,case,0)
    assert route(invoke,case,0)[0]==65535
    first=time.perf_counter_ns()
    waiting={}
    def start(idx):
        waiting[idx]=store.pool.submit(store.get,obj.spans[idx])
    if store:
        for i in range(store.workers):start(i)
    entries=[]
    for i,part in enumerate(obj.spans):
        size=retry=0
        if store:
            # Bound the request window and publish strictly in file order.
            data,backend,retry,partial=waiting.pop(i).result()
            if i+store.workers<16:start(i+store.workers)
            assert sha256(data).digest()==part.sha
            size=len(data)+partial
            header,tail=store.meta[0]
            with (root/f'group{i}.parquet').open('xb') as f:
                f.write(header);f.seek(part.lo);f.write(data)
                f.seek(obj.size-len(tail));f.write(store.layout.choose([i]))
        else:backend='writer'
        result,made,put,n=invoke('U '+('P' if store else 'W')+' '+str(i))
        elapsed=time.perf_counter_ns()-first
        assert result=='indexed'
        entries.append(dict(elapsed_ns=elapsed,make_ns=int(made),install_ns=int(put),
                            output=int(n),bytes=size,retries=retry,source=backend))
        if checkpoints:
            for q in checkpoints:route(invoke,q,(1<<(i+1))-1)
    assert not waiting
    if store:
        for i in range(16):(root/f'group{i}.parquet').unlink()
    return entries

def summary(trials,public):
    assert [t['connections'] for t in trials]==[0,1,4,4,1,0]
    sizes=[r['output'] for r in trials[0]['entries']]
    out=[]
    for workers in (0,1,4):
        samples=[t['entries'] for t in trials if t['connections']==workers]
        for rows in samples:
            # The reference file includes a separate four-byte frame
            # length before each of the 16 raw ZDK1 vectors.
            assert len(rows)==16 and [r['output'] for r in rows]==sizes and sum(sizes)+4*len(sizes)==3714940
            assert all(r['make_ns']>0 and r['install_ns']>0 for r in rows)
            assert all(x['elapsed_ns']<y['elapsed_ns'] for x,y in zip(rows,rows[1:]))
            if workers:
                assert sum(r['bytes'] for r in rows)>=6890638
                if public:assert all(r['source'] not in ('local','writer') for r in rows)
            else:assert all(r['bytes']==0 and r['source']=='writer' for r in rows)
        def avg(f):return round(mean(f(sample) for sample in samples),3)
        out.append(dict(connections=workers,gets=avg(lambda a:sum(1+r['retries'] for r in a) if workers else 0),
                   bytes=avg(lambda a:sum(r['bytes'] for r in a)),
                   make_ms=avg(lambda a:sum(r['make_ns'] for r in a)/1e6),
                   install_ms=avg(lambda a:sum(r['install_ns'] for r in a)/1e6),
                   at_ms={str(k):avg(lambda a:a[15-k]['elapsed_ns']/1e6) for k in (8,4,1,0)}))
    return out

def run(public):
    assert __debug__
    out=(RESULTS/'remote-controls' if public else HERE)/'orders-refresh.json'
    if public and out.exists():raise RuntimeError('refresh already recorded')
    with tempfile.TemporaryDirectory(dir=TARGET,prefix='r2-') as tmp:
        root=Path(tmp)
        _,layout,cases,hashes=order_cases(root)
        obj=source(HERE/'orders.parquet',0,ORDERS_SHA,(1,))
        comparison=build(root,'orders',hashes)
        trials=[]
        with guest(root,'orders',16) as invoke:
            assert invoke('L')==['loaded']
            # Untimed: check all six probes after each installed group.
            rebuild(root,invoke,obj,None,cases[0],cases)
            for j,workers in enumerate([0,1,4,4,1,0],1):
                mode='public' if public else 'local'
                progress(f'Index refresh · {j} of 6 · '+(f'up to {workers} reads in flight' if workers else 'decoded values at the writer'))
                with (Transport([obj],mode,workers) if workers else nullcontext()) as store:
                    setup=store.admit([0],layout) if store else None
                    rows=rebuild(root,invoke,obj,store,cases[0])
                    for case in cases:route(invoke,case,65535)
                    trials.append(dict(connections=workers,entries=rows,setup=setup))
                if public and workers:time.sleep(1)
    data=dict(route=mode,reference=comparison,trials=trials,summary=summary(trials,public))
    write(out,data)
    for row in data['summary']:print(row)
    progress('')

if __name__=='__main__':
    if sys.argv[1:] not in (['local'],['public']):raise ValueError('expected local or public')
    run(sys.argv[1]=='public')
