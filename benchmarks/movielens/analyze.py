"""Validate all four engines and every repetition before publishing an experiment."""
import csv, gzip, math, sys, hashlib, json
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from live import WORK,RESULTS,write,read
from prepare import TARGET
from workload import LABELS,STRATA
E=['D','DI','Z','ZI']
L={'u1':'1 file','u32':'32 files','m32':'Movie order','u128':'128 files'}
P=[(0,1),(2,3),(0,2),(1,3),(0,3)]
def requests(split,cap):
    seen=Counter();keys={}
    for q,f,k,p in csv.reader((TARGET/f'{split}.tsv').open(),delimiter='\t'):
        if cap and seen[f]>=cap:continue
        keys[q]=(f,k,p);seen[f]+=1
    return keys
def validate(path,split,cap,passes,projection,nfiles,variant,coverage):
    qs=requests(split,cap)
    answers={q:n if projection=='count' else n+','+s for q,n,s in csv.reader((TARGET/f'{split}.answers').open(),delimiter='\t')}
    meas=defaultdict(dict);counts=Counter();seats=defaultdict(Counter);files={};routing=defaultdict(list)
    with path.open() as f:
        for r in csv.DictReader(f):
            i,engine,turn,seat=r['id'],r['engine'],int(r['pass']),int(r['seat'])
            assert i in qs and qs[i][0]==r['family'] and engine in E and 0<=seat<4
            assert -1<=turn<=passes and r['answer']==answers[i],(i,turn,engine,r['answer'],answers[i])
            assert 0<int(r['ns']) and 0<=int(r['route_ns'])<=int(r['ns'])
            counts[i,turn,seat]+=1
            n=int(r['files'])
            assert 1<=n<=nfiles
            external=(engine=='DI' or (engine=='ZI' and variant in ('external','groups')))
            assert n==(coverage[i]['files'] if external else nfiles),(engine,i,n,coverage[i])
            if external:assert files.setdefault(i,n)==n
            if variant=='groups':
                assert int(r['groups'])==(coverage[i]['groups'] if engine=='ZI' else n*(256//nfiles))
            if variant=='matched':
                eligible=coverage[i]['groups']
                assert int(r['groups'])==(eligible if engine=='DI' else 0 if engine=='ZI' else 256)
            assert engine not in meas[i,turn]
            meas[i,turn][engine]=int(r['ns'])/1e6
            if turn>0:
                seats[i,engine][seat]+=1
                routing[engine].append(int(r['route_ns'])/1000)
    assert len(counts)==len(qs)*(passes+2)*4 and set(counts.values())=={1}
    assert all(len(x)==4 for x in meas.values())
    if passes%4==0:assert all(len(v)==4 and set(v.values())=={passes//4} for v in seats.values())
    arr=np.array([[[meas[i,t][e] for e in E] for t in range(1,passes+1)] for i in qs])
    return qs,arr,np.array([files[i] for i in qs]),[float(np.median(routing[e])) for e in E]
def rounded(a):
    return np.asarray(a).round(6).tolist()
def ratios(x):
    return np.array([x[...,i]/x[...,j] for i,j in P]).T
def summarize(key,raw,cover,rng,clusters):
    med=np.median(raw,axis=1)
    # Resample whole query keys, preserving the four paired medians.
    unique,which=np.unique(clusters,return_inverse=True)
    lograt=np.log(ratios(med))
    total=np.zeros((len(unique),len(P)))
    np.add.at(total,which,lograt)
    weight=np.bincount(which)
    ix=rng.integers(len(unique),size=(3000,len(unique)))
    boot=total[ix].sum(axis=1)/weight[ix].sum(axis=1)[:,None]
    return dict(id=key,label=LABELS.get(key,key),n=raw.shape[0]*raw.shape[1],keys=raw.shape[0],
        cover=round(float(np.mean(cover)),6),med=rounded(np.median(med,axis=0)),
        mean=rounded(np.mean(med,axis=0)),p95=rounded(np.percentile(raw,95,axis=(0,1))),
        summed=rounded(raw.sum(axis=(0,1))),geo=rounded(np.exp(lograt.mean(axis=0))),
        ci=rounded(np.exp(np.percentile(boot,[2.5,97.5],axis=0).T)),
        note=f"{raw.shape[0]} query cases × {raw.shape[1]} timed passes. Medians across per-query medians.")
def analyze(tag):
    layout,split,cpus,ps,cap,mode,projection,seed,*options=(WORK/(tag+'.cfg')).read_text().split()
    variant=options[0] if options else 'external'
    coverage=read(WORK/(layout+'-coverage.json'),{})[split]
    nfiles=int(layout[1:]);path=WORK/(tag+'.csv')
    workload=read(RESULTS/'workload.json',{})
    for ext in ['tsv','answers']:
        assert hashlib.sha256((TARGET/f'{split}.{ext}').read_bytes()).hexdigest()==workload[split+'_'+ext]['sha256']
    qs,a,f,routes=validate(path,split,int(cap),int(ps),projection,nfiles,variant,coverage)
    rng=np.random.default_rng(4201)
    families=[];keys=list(qs)
    def duck_group_cover(idx):
        units=[]
        for i in idx:
            direct=int(f[i])*(256//nfiles)
            exact=coverage[keys[i]]['groups']
            use=variant=='matched'
            units.append(exact if use else direct)
        return round(float(np.mean(units))/256,6)
    for fam in LABELS:
        idx=[i for i,z in enumerate(keys) if qs[z][0]==fam]
        if not idx:continue
        clusters=[qs[keys[i]][2] for i in idx]
        families.append(summarize(fam,a[idx],f[idx]/nfiles,rng,clusters))
        families[-1]['group_cover']=round(float(np.mean([coverage[keys[i]]['groups'] for i in idx]))/256,6)
        families[-1]['duck_group_cover']=duck_group_cover(idx)
    main=np.array([qs[k][0] in STRATA for k in keys])
    overall=summarize('Equal strata',a[main],f[main]/nfiles,rng,[qs[k][2] for k in keys if qs[k][0] in STRATA])
    overall['group_cover']=round(float(np.mean([coverage[k]['groups'] for k in keys if qs[k][0] in STRATA]))/256,6)
    overall['duck_group_cover']=duck_group_cover(np.flatnonzero(main))
    assert len(set(v['keys'] for v in families if v['id'] in STRATA))==1
    config='held out' if split=='hold' else ('pilot' if int(cap) else 'development')
    budget=f'{cpus} CPU'+('s' if cpus!='1' else '')
    label=f"{tag.split('-')[0]} · {L[layout]} · {budget} · {config}"+(' · fresh' if mode=='fresh' else '')+(' · COUNT' if projection=='count' else '')
    method=("Resident DuckDB CLI, fresh ZeroDuck, shared resident probe." if mode=='warm' else
            "Fresh command and probe processes. Includes process startup, warm filesystem cache.")
    if variant=='groups':
        label+=' · groups'
        method+=' DuckDB uses file masks. ZeroDuck uses row-group masks.'
    if variant in ('bound','grouped','capped','paged','matched'):
        label+=' · SQL'+{'grouped':' groups','capped':' capped','paged':' pages','bound':'','matched':' matched groups'}[variant]
        method=('Resident DuckDB and probe, fresh ZeroDuck.' if mode=='warm' else 'Fresh processes including probe.')+' ZeroDuck binds SQL and probes internally.'
        if variant in ('grouped','capped'):method+=' DuckDB uses file masks. ZeroDuck uses row-group masks.'
        if variant=='paged':method+=' DuckDB uses file masks. ZeroDuck uses group masks plus page hints for single-term predicates.'
        if variant=='matched':method+=' Both get exact group masks. DuckDB uses SQL row ranges, ZeroDuck uses native group masks.'
        if variant in ('capped','paged','matched'):method+=' ZeroDuck limits workers to the candidate group count.'
    summary=dict(id=tag,label=label,config=dict(layout=layout,split=split,cpus=int(cpus),passes=int(ps),cap=int(cap),mode=mode,projection=projection,seed=int(seed),variant=variant),families=families,
        note=f"{method} {budget}, local Parquet. Includes routing, path lists, SQL and results. {len(qs)*4*(int(ps)+2):,} answers checked, including two warmups.",
        overall=overall,checked=len(qs)*4*(int(ps)+2),route_us=rounded(routes),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    # Do not distribute answers or query text with the timing evidence.
    raw=RESULTS/'timings';raw.mkdir(exist_ok=True)
    text=''.join(s.rsplit(',"',1)[0]+'\n' if i else s.rsplit(',',1)[0]+'\n' for i,s in enumerate(path.read_text().splitlines()))
    (raw/f'{tag}.csv.gz').write_bytes(gzip.compress(text.encode(),mtime=0))
    (raw/f'{tag}.log').write_text((WORK/(tag+'.err')).read_text())
    write(RESULTS/'summary'/f'{tag}.json',summary)
    print(label,summary['checked'], 'route us',rounded(routes))
    for z in [overall,*families]:
        print(f"{z['label']:14s} {z['cover']:5.1%}",*(f"{x:6.2f}" for x in z['med']),"gm",*(f"{x:5.2f}" for x in z['geo']))
    return summary
if __name__=='__main__':
    for tag in sys.argv[1:]:analyze(tag)
