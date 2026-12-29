"""Integrate extra cold reads over a measured refresh for all present keys.

For each group, queries for keys absent from that group will do an extra
fetch until the exact group entry is installed. Expected costs are linear
in that interval. This is a model, with no latency or capacity extrapolation.
"""
from math import isclose
from statistics import mean
import sys
from live import RESULTS,read,write

PATH=RESULTS/'remote-controls'/'orders-impact.json'
SCHEDULE=RESULTS/'remote-controls'/'orders-refresh.json'
READS=RESULTS/'remote'/'01-orders.json'
CHECKPOINTS=(0,100,500,1000,2000,4000)

def population():
    import numpy as np
    import pyarrow.parquet as pq
    from remote_data import HERE,ORDERS_SHA,source
    obj=source(HERE/'orders.parquet',0,ORDERS_SHA,(0,1))
    pf=pq.ParquetFile(obj.path)
    raw=pf.read(columns=['o_custkey'])[0].to_numpy()
    weights=np.bincount(raw)
    n=int(np.count_nonzero(weights))
    assert (n,len(raw))==(99996,1500000)
    rows=[]
    seen=0
    for i,r in enumerate(obj.spans):
        col=pf.read_row_group(i,columns=['o_custkey'])[0].to_numpy()
        assert np.array_equal(raw[seen:seen+len(col)],col)
        seen+=len(col)
        present=np.unique(col)
        rows.append(dict(bytes=r.hi-r.lo,uniform=int(len(present)),weighted=int(weights[present].sum())))
    assert seen==len(raw)
    return dict(totals=dict(uniform=n,weighted=len(raw)),groups=rows)

def compute(data):
    trials=read(SCHEDULE,{})['trials']
    measured=read(READS,{})['summary']['arms'][0]['D']
    groups=data['groups']
    assert sum(x['bytes'] for x in groups)==measured['bytes']
    assert len(groups)==measured['gets']==16
    for t in trials:
        # Verify cardinalities against the raw size of every actual vector.
        for group,entry in zip(groups,t['entries'],strict=True):
            assert entry['output']==4*(1+group['uniform'])
    results={}
    for mode,n in data['totals'].items():
        assert mode in ('uniform','weighted')
        probs=[g[mode]/n for g in groups]
        assert all(0<=p<=1 for p in probs)
        full_bytes=sum(p*g['bytes'] for p,g in zip(probs,groups))
        fresh=dict(gets=round(sum(probs),6),bytes=round(full_bytes,3))
        outcomes=[]
        for w in (0,1,4):
            paths=[t['entries'] for t in trials if t['connections']==w]
            assert len(paths)==2
            observed=[]
            for path in paths:
                at=[r['elapsed_ns']/1e9 for r in path]
                # Expected extra GETs and bytes per update at 1 query/s.
                calls=sum((1-p)*t for p,t in zip(probs,at))
                payload=sum((1-p)*t*g['bytes'] for p,t,g in zip(probs,at,groups))
                # Independently integrate the step function between each
                # pair of successive installation acknowledgments.
                prev=total=ops=0
                for j,now in enumerate(at):
                    assert now>=prev
                    excess=sum(g['bytes']*(1-p) for g,p in zip(groups[j:],probs[j:]))
                    total+=excess*(now-prev)
                    ops+=sum(1-p for p in probs[j:])*(now-prev)
                    prev=now
                assert isclose(total,payload) and isclose(calls,ops)
                observed.append(dict(gets=round(calls,6),bytes=round(payload,3)))
            # At a fixed query arrival time the whole snapshot is visible.
            # Replace each as-yet unknown group's hit probability with 1.
            # Calculate each trial independently before taking the mean.
            checkpoints={}
            for ms in CHECKPOINTS:
                states=[]
                for path in paths:
                    late=[i for i,row in enumerate(path) if row['elapsed_ns']>ms*10**6]
                    gets=sum(1-probs[i] for i in late)
                    size=sum((1-probs[i])*groups[i]['bytes'] for i in late)
                    assert full_bytes+size<=measured['bytes']+1e-6
                    assert sum(probs)+gets<=16+1e-9
                    states.append((len(late),gets,size))
                checkpoints[str(ms)]=dict(zip(('pending','extra_gets','extra_bytes'),
                    (round(mean(x),6) for x in zip(*states))))
            assert checkpoints['0']['pending']==16
            assert isclose(checkpoints['0']['extra_bytes']+full_bytes,measured['bytes'])
            outcomes.append(dict(connections=w,samples=observed,checkpoints=checkpoints,
                gets=round(mean(x['gets'] for x in observed),6),
                bytes=round(mean(x['bytes'] for x in observed),3)))
        results[mode]=dict(fresh=fresh,exposure=outcomes)
    return results

def audit():
    record=read(PATH,{})
    assert record['model']==compute(record['population'])
    return record['model']

if __name__=='__main__':
    if not __debug__:raise RuntimeError('checks required, disable optimized Python')
    if sys.argv[1:]==['build']:
        data=population()
        write(PATH,dict(population=data,model=compute(data)))
    elif sys.argv[1:]:raise ValueError('use build or no arguments')
    print(audit())
