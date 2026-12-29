"""Recompute matched storage traffic and latency without access to a bucket."""
from collections import Counter,defaultdict
from math import exp,log
from statistics import mean,median
from live import RESULTS,read,write

def metrics(rows):
    waits=[r['wait_ns']/1e6 for r in rows]
    times=[r['total_ns']/1e6 for r in rows]
    return dict(n=len(rows),bytes=round(mean(r['bytes'] for r in rows),3),
                gets=round(mean(r['gets'] for r in rows),3),
                median_ms=round(median(times),3),mean_ms=round(mean(times),3),
                wait_ms=round(mean(waits),3),sql_ms=round(mean(r['sql_ns']/1e6 for r in rows),3),
                stage_ms=round(mean(r['stage_ns']/1e6 for r in rows),3),
                calls_ms=round(mean((r['ipc_ns']+r['route_ns'])/1e6 for r in rows),3),
                selected=round(mean(r['selected'] for r in rows),3),
                marginal_usd_per_million=round(.36*mean(r['gets'] for r in rows),4))

def summarize(data):
    if not __debug__:raise RuntimeError('checks required, disable optimized Python')
    runs=data['runs']
    sets=defaultdict(dict)
    cache=Counter()
    assert data['dataset'] in ('orders','movie','append','merged') and data['route'] in ('local','public','r2')
    orders=data['dataset']=='orders'
    partition=data['dataset'] in ('append','merged')
    assert data['route']=='local' or (data['route']=='public')==orders
    assert data['passes']>=1 and data['queries']>=1
    assert data['lag_unit']==('groups' if orders else 'files' if partition else 'ms')
    def requests(row):
        assert row['bytes']>0 and row['retry']>=0 and row['wait_ns']>0
        assert row['responses'] and all(isinstance(n,int) and n>0 for n in row['responses'].values())
        assert row['gets']-row['retry']==sum(row['responses'].values())
        tags=set(row['responses'])
        if data['route']=='local':assert tags=={'local'}
        elif data['route']=='r2':assert tags=={'R2'}
        else:assert not tags.intersection({'R2','local','local-test'})
    setup=data['setup']
    requests(setup)
    if orders:
        assert data['queries']==6 and not data.get('observed')
        assert data['index']['vectors']==16 and data['index']['bytes']==3714940
        assert setup['gets']-setup['retry']==2 and setup['bytes']>=16597
        assert setup['retry'] or setup['bytes']==16597
    if data['route']=='r2':
        ingress=data['objects']
        assert (data.get('pins') or partition) and ingress['check_get']==1 and ingress['check_bytes']>0
        assert ingress['head']*2==setup['gets']-setup['retry']
        assert 0<=ingress['put']<=ingress['head'] and ingress['uploaded']>=0
        assert bool(ingress['put'])==bool(ingress['uploaded'])
    fixed=['0','1','4','8'] if data['dataset']=='orders' else ['0','10','100','1000']
    if partition:
        assert not data.get('observed') and not data.get('pins') and data['queries']==8
        size=64 if data['dataset']=='append' else 4
        fixed=['0','1','5','10','50','64'] if size==64 else ['0','1','4']
    lags=fixed+(['observed','repeat'] if data.get('observed') else [])
    pins=data.get('pins')
    if pins:
        from remote_data import movie_clocks,movie_pin
        from batch_cost import expiry
        from stream_check import BASE, STEP
        rate=data['rate']
        clocks=movie_clocks(rate,data['observed'])
        limit=data['queries']//5
        assert 1<=limit<=4 and len(pins)==data['queries']
        assert pins==[movie_pin(i,rate,clocks) for i in range(20) if i%4<limit]
    def backlog(r):
        pin=pins[r['case']]
        return pin['revision']-pin['covered'][r['lag']]
    parts=('route_ns','wait_ns','stage_ns','ipc_ns','sql_ns')
    for n,r in enumerate(runs,1):
        assert r['step']==n and r['arm'] in ('D','Z','DI','ZI')
        assert sum(r[k] for k in parts)==r['total_ns'] and all(r[k]>=0 for k in parts)
        assert 0<r['sql_ns'] and 0<=r['probe_ns']<=r['route_ns']
        requests(r)
        assert 0<=r['hits']<=r['selected']<=r['units'] and r['selected']>0
        cache.update(r['responses'])
        if orders:
            assert r['gets']-r['retry']==r['selected'] and r['files']==1 and r['units']==16
            if r['selected']==16 and not r['retry']:assert r['bytes']==12871747
        elif partition:
            assert r['hits']>0 and r['units']==size and r['gets']-r['retry']==r['selected']==r['files']
        else:assert r['files']==r['selected']
        rows=sets[r['cycle'],r['case']]
        key=r['lag'],r['arm'][0]
        assert key not in rows
        rows[key]=r
        if r['lag']=='scan':
            assert len(r['arm'])==1 and r['selected']==r['units'] and r['route_ns']==0 and r['uncovered'] is None
        else:
            assert len(r['arm'])==2 and r['uncovered']<=r['selected'] and r['probe_ns']>0
            if r['lag']=='0':assert not r['uncovered'] and r['selected']==(r['hits'] or r['units'])
            if pins:
                visible=pins[r['case']]['revision']
                first=visible-backlog(r)+1
                live=[v for v in range(max(1,visible-8*STEP),visible+1) if expiry(v)>visible]
                assert r['units']==BASE+8+visible%STEP
                assert r['uncovered']==sum(v>=first for v in live)
            elif orders or partition:
                assert r['uncovered']==int(r['lag'])
    assert set(sets)=={(i,j) for i in range(data['passes']) for j in range(data['queries'])}
    for rows in sets.values():
        assert set(rows)=={(l,e) for l in ['scan',*lags] for e in 'DZ'}
        assert len({(r['units'],r['hits'],r['band']) for r in rows.values()})==1
        for l in ['scan',*lags]:
            d,z=rows[l,'D'],rows[l,'Z']
            for field in ('uncovered','selected','files'):
                assert d[field]==z[field]
            if not (d['retry'] or z['retry']):
                assert d['gets']==z['gets'] and d['bytes']==z['bytes']
        for engine in 'DZ':
            sequence=[rows[l,engine] for l in lags]
            if pins:sequence.sort(key=backlog)
            sequence.append(rows['scan',engine])
            if sequence[0]['hits']:
                for before,after in zip(sequence,sequence[1:]):
                    assert before['selected']<=after['selected']
                    if not (before['retry'] or after['retry']):assert before['bytes']<=after['bytes']
    def scope(pairs):
        out=[]
        for lag in ['scan',*lags]:
            item={'lag':lag}
            for engine in 'DZ':
                obs=[t[lag,engine] for t in pairs]
                m=metrics(obs)
                if lag!='scan':
                    base=[t['scan',engine] for t in pairs]
                    fresh=[t['0',engine] for t in pairs]
                    def ratio(x,y):return round(exp(mean(log(a['total_ns']/b['total_ns']) for a,b in zip(x,y))),4)
                    m.update(speed=ratio(base,obs),vs_fresh=ratio(obs,fresh),
                             extra_bytes=round(mean(a['bytes']-b['bytes'] for a,b in zip(obs,fresh)),3),
                             extra_gets=round(mean(a['gets']-b['gets'] for a,b in zip(obs,fresh)),3))
                    if pins:
                        m.update(uncovered=round(mean(r['uncovered'] for r in obs),3),
                            backlog_ms=round(mean(backlog(r)*1000/rate for r in obs),3))
                item[engine]=m
            out.append(item)
        return out
    bands={b:scope([p for p in sets.values() if p['scan','D']['band']==b]) for b in sorted({r['band'] for r in runs})}
    return dict(arms=scope(list(sets.values())),bands=bands,gets=sum(r['gets'] for r in runs),
                bytes=sum(r['bytes'] for r in runs),retries=sum(r['retry'] for r in runs),responses=dict(cache))

def compare_preflight(remote,local):
    """Verify network measurements cover the same cases as the frozen replay."""
    assert remote['route']=='r2' and local['route']=='local'
    for key in ('dataset','rate','passes','fixture','queries','pins','lag_unit','observed'):
        assert remote[key]==local[key],key
    def match(row,ref):
        assert row['gets']-row['retry']==ref['gets'] and row['bytes']>=ref['bytes']
        if not row['retry']:assert row['bytes']==ref['bytes']
    match(remote['setup'],local['setup'])
    for row,ref in zip(remote['runs'],local['runs'],strict=True):
        for key in ('case','cycle','step','band','arm','lag','uncovered','hits','units','selected','files'):
            assert row[key]==ref[key],(row['step'],key)
        match(row,ref)

def same_ranges(data):
    """The union of a nonempty hit set with unknown files is a superset.

    With the same cardinality it is exactly the same set. Compare each
    indexed replay to the current-index time on that same key and engine.
    This diagnostic reuses the fresh observations, so avoid treating the
    differences as independent samples.
    """
    fresh={(r['cycle'],r['case'],r['arm']):r for r in data['runs'] if r['lag']=='0'}
    differences=[]
    for r in data['runs']:
        if r['lag'] in ('scan','0') or r['retry'] or not r['hits']:continue
        f=fresh[r['cycle'],r['case'],r['arm']]
        if f['retry'] or f['selected']!=r['selected']:continue
        assert (f['gets'],f['bytes'])==(r['gets'],r['bytes'])
        differences.append(abs(r['total_ns']-f['total_ns'])/1e6)
    return dict(n=len(differences),median_ms=round(median(differences),3) if differences else None)

def publish():
    if not __debug__:raise RuntimeError('checks required, disable optimized Python')
    items=[]
    for p in sorted((RESULTS/'remote').glob('*.json')):
        d=read(p,{})
        assert d['route'] in ('public','r2') and d['tag']==p.stem
        s=summarize(d)
        assert s==d['summary'],p
        if d['route']=='r2' and d['observed'] and d['queries']==5 and d['passes']==1:
            control=RESULTS/'remote-controls'/f"movie-observed-{d['rate']}.json"
            if control.is_file():
                compare_preflight(d,read(control,{}))
                print(p.stem,'matched local snapshot, selection counts and payloads')
        print(p.stem,len(d['runs']),'verified remote timings',s['gets'],'GET attempts',s['responses'])
        items.append(dict({k:v for k,v in d.items() if k not in ('runs','pins')},repeatNoise=same_ranges(d)))
    p=RESULTS/'overview.json'
    view=read(p,{})
    for section in ('directR2','refreshR2','impactR2','partitionR2','burstR2','populationR2',
                    'burstCostR2','nativeR2','publishR2','boundaryR2','capacityR2'):view.pop(section,None)
    view['remote']=sorted(items,key=lambda i:i['finished'],reverse=True)
    http=read(RESULTS/'remote-controls/duckdb-httpfs.json',{})
    if http:
        from remote_direct import summary
        assert http['route']=='public' and http['duckdb']=='2.0.1' and summary(http['rows'])==http['summary']
        paired=next(i for i in items if i['dataset']=='orders')
        assert paired['queries']==6
        baseline=read(RESULTS/'remote'/(paired['tag']+'.json'),{})['runs']
        for row in http['rows']:
            ref=next(r for r in baseline if r['case']==row['case'] and r['lag']==row['lag'])
            assert ref['band']==row['band'] and ref['selected']==row['selected']
            assert row['head']>=0 and row['get']>=0 and row['bytes']>=0
            if row['read']=='first':assert row['get']>0 and row['bytes']>0
        view['directR2']=http['summary']
        print(len(http['rows']),'native DuckDB httpfs answers with identical group selection')
    timing=read(RESULTS/'remote-controls/orders-refresh.json',{})
    if timing:
        from remote_refresh import summary as refresh_summary
        assert timing['route']=='public' and timing['summary']==refresh_summary(timing['trials'],True)
        view['refreshR2']=[dict(row,samples_ms=sorted(t['entries'][-1]['elapsed_ns']/1e6
            for t in timing['trials'] if t['connections']==row['connections'])) for row in timing['summary']]
        print('96 index installations verified')
    if (RESULTS/'remote-controls/orders-impact.json').is_file():
        from remote_impact import audit
        view['impactR2']=audit()
        print('Two key distributions checked against all 16 groups')
    for path in sorted((RESULTS/'remote-controls').glob('movie-observed-*.json')):
        local=read(path,{})
        assert local['tag']==path.stem and local['dataset']=='movie'
        assert local['route']=='local' and local['observed'] and local['pins']
        assert summarize(local)==local['summary']
        print(path.stem,len(local['runs']),'local checks, excluded from network results')
    controls={}
    for name,key in [('partition','partitionR2'),('burst','burstR2')]:
        d=read(RESULTS/'remote-controls'/f'movie-{name}.json',{})
        if not d:continue
        if name=='partition':from remote_window import audit as check
        else:from remote_burst import audit as check
        assert d['route']=='r2' and d['summary']==check(d)
        controls[name]=d
        view[key]=d['summary']
        print(name,'private R2 measurements checked')
    if 'partition' in controls and 'burst' in controls:
        from remote_burst import exposure
        view['burstCostR2']=exposure(controls['burst'],controls['partition'])
    native=read(RESULTS/'remote-controls/movie-httpfs.json',{})
    if native:
        from remote_native import summarize as native_summary
        assert native['route']=='r2' and native['summary']==native_summary(native,controls['partition'])
        view['nativeR2']=native['summary']
        print(len(native['rows']),'private DuckDB httpfs answers matched the same selections')
    writes=read(RESULTS/'remote-controls/movie-publish.json',{})
    if writes:
        from remote_publish import audit as check_writes,capacity
        assert writes['route']=='r2' and check_writes(writes)==writes['summary']
        if 'burst' in controls:assert writes['fixture']==controls['burst']['fixture']
        view['publishR2']=writes['summary']
        view['capacityR2']=capacity(writes)
        print('8 R2 index roots, 512 vector recoveries and 128 membership checks verified')
    boundary=read(RESULTS/'remote-controls/movie-boundary.json',{})
    if boundary:
        from remote_boundary import audit as check_boundary
        assert check_boundary(boundary,writes,controls['partition'])==boundary['summary']
        view['boundaryR2']=boundary['summary']
        print(len(boundary['runs']),'answers with the reloaded index verified')
    if (RESULTS/'remote-controls/movie-population.json').is_file():
        from remote_population import audit as population_check
        view['populationR2']=population_check()
        print('All-present-movie traffic model verified against both preflights')
    write(p,view)

if __name__=='__main__':publish()
