"""Recompute published latencies and gates using only the de-identified timings.

Raw SQL and answers stay with the local dataset. analyze.py checks those
against the independent CSV oracle before it makes a timing file public.
"""
import csv, gzip, hashlib, json, math, re, sys
from collections import Counter
import numpy as np
from live import RESULTS, read, write

ENGINES=('D','DI','Z','ZI')
PAIRS=[(0,1),(2,3),(0,2),(1,3),(0,3)]
EQUAL=['rare','tail','mid','head','top']
SCOPES={'equal':EQUAL,'rare':['rare'],'broad':['head','top'],'weighted':['weighted'],
        'rare_in':['union'],'mixed_in':['mixed'],'all':['*']}
BASE='16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63'
DUCK='d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627'

def compare(actual,expected):
    np.testing.assert_allclose(actual,expected,atol=0.00000055,rtol=0)
def ratio(a):
    return np.stack([a[...,i]/a[...,j] for i,j in PAIRS],axis=-1)
def clean(x):
    return np.asarray(x).round(6).tolist()
def required(ms,delta):
    return int(math.ceil(ms/delta)) if delta>0 else None

class Trial:
    def __init__(self,tag):
        self.tag=tag
        self.record=read(RESULTS/'summary'/(tag+'.json'),{})
        cfg=self.cfg=self.record['config']
        assert tag==self.record['id']
        self.passes=p=cfg['passes']
        self.nfiles=nfiles=int(cfg['layout'][1:])
        path=RESULTS/'timings'/(tag+'.csv.gz')
        self.raw_sha256=hashlib.sha256(path.read_bytes()).hexdigest()
        counts=self.record['checked']
        assert counts%(4*(p+2))==0
        self.q=q=counts//(4*(p+2))
        self.ids=ix={}
        self.runs=a=np.zeros((q,p+2,4),dtype=np.int64)
        seats=np.zeros_like(a)
        self.cost=cost=np.zeros((*a.shape,3),dtype=np.int64)
        self.cover=cover=np.zeros(q,dtype=int)
        families=[]
        with gzip.open(path,'rt') as f:
            reader=csv.DictReader(f)
            assert set(reader.fieldnames)-{'groups'}==set('id family pass seat engine ns route_ns files user_us system_us peak_kib'.split())
            for row in reader:
                assert None not in row
                k=row['id'];fam=row['family']
                assert re.fullmatch(r'[a-z]+[0-9]{3}',k) and fam==k[:-3],(tag,k,fam)
                if k not in ix:ix[k]=len(ix);families.append(fam)
                j=ix[k];turn=int(row['pass'])+1;e=ENGINES.index(row['engine'])
                assert 0<=turn<p+2 and not a[j,turn,e]
                a[j,turn,e]=int(row['ns'])
                assert a[j,turn,e]>0 and 0<=int(row['route_ns'])<=a[j,turn,e]
                seats[j,turn,e]=int(row['seat'])
                cost[j,turn,e]=int(row['user_us']),int(row['system_us']),int(row['peak_kib'])
                touched=int(row['files'])
                assert 1<=touched<=nfiles
                if e==1:
                    assert cover[j] in (0,touched)
                    cover[j]=touched
                elif e!=3:assert touched==nfiles
        assert np.all(a>0) and len(ix)==q and len(families)==q
        assert np.all(np.sort(seats,axis=2)==np.arange(4))
        if p%4==0:
            assert all(np.all((seats[:,2:,:]==j).sum(axis=1)==p//4) for j in range(4))
        self.family=np.array(families)
        self.ms=a[:,2:,:]/1e6
        self.mid=np.median(self.ms,axis=1)
        self.summaries={j['id']:j for j in self.record['families']}
        assert set(self.summaries)==set(families)
        for label,obs in [*self.summaries.items(),('equal',self.record['overall'])]:
            sel=self.select(label)
            count=int(np.count_nonzero(sel))
            assert count==obs['keys'] and count*p==obs['n']
            compare(np.mean(cover[sel])/nfiles,obs['cover'])
            compare(np.median(self.mid[sel],axis=0),obs['med'])
            compare(np.mean(self.mid[sel],axis=0),obs['mean'])
            compare(np.percentile(self.ms[sel],95,axis=(0,1)),obs['p95'])
            compare(np.sum(self.ms[sel],axis=(0,1)),obs['summed'])
            compare(np.exp(np.mean(np.log(ratio(self.mid[sel])),axis=0)),obs['geo'])
        log=(RESULTS/'timings'/(tag+'.log')).read_text()
        assert BASE in log and DUCK in log,(tag,'binary')
        self.resident={key:dict(user_us=int(user),system_us=int(system),peak_kib=int(peak))
                       for key,user,system,peak in re.findall(r'^(duck|probe|groups) us (\d+) (\d+) KiB (\d+)$',log,re.M)}
        if cfg['mode']=='warm':assert {'probe','duck'}<=set(self.resident)
    def select(self,label):
        labels=SCOPES.get(label,[label])
        return np.ones(self.q,dtype=bool) if labels==['*'] else np.isin(self.family,labels)
    def metrics(self,label):
        take=self.select(label)
        wall=self.ms[take].sum(axis=(0,1));n=len(self.ms[take])*self.passes
        med=self.mid[take]
        rel=ratio(med)
        overhead=med[:,1::2]/med[:,0::2]
        delta=(wall[0::2]-wall[1::2])/n
        return dict(samples=n,summed=clean(wall),sum_gain=clean(ratio(wall)),
            geo=clean(np.exp(np.log(rel).mean(axis=0))),saved_ms=clean(delta),
            median_index_over_scan=clean(np.median(overhead,axis=0)),
            med=clean(np.median(med,axis=0)))
    def resources(self):
        proc={}
        for e,name in enumerate(ENGINES):
            c=self.cost[:,2:,e,:]
            if not np.any(c):continue
            proc[name]=dict(cpu_mean_ms=round(float(c[:,:,:2].sum(axis=2).mean()/1000),5),
                            max_kib=int(c[:,:,2].max()))
        return dict(resident=self.resident,spawned=proc)
    def variation(self):
        # Same work in each timed pass, irrespective of engine ordering.
        # The spread is descriptive. No trial or sample is dropped.
        seconds=self.ms.sum(axis=(0,2))/1000
        indexed=self.ms[self.select('equal')]
        per_pass=np.exp(np.log(indexed[:,:,1]/indexed[:,:,3]).mean(axis=0))
        return dict(elapsed_s=clean(seconds),slowest_over_fastest=clean(seconds.max()/seconds.min()),
                    indexed_geomean=clean(per_pass))

def change(a,b):
    # Same keys in different time windows. Use the unmodified Z arm in
    # each trial as a drift control, report raw and adjusted point estimates.
    assert set(a.ids)==set(b.ids)
    old=a.mid
    new=b.mid[[b.ids[k] for k in a.ids]]
    assert a.cfg['split']==b.cfg['split']
    out={}
    for scope in ['equal',*EQUAL,'weighted','union','mixed','since','user','total']:
        sel=a.select(scope)
        stats=[]
        for i in [0,2]:
            raw=old[sel,i+1]/new[sel,i+1]
            adjusted=raw*new[sel,i]/old[sel,i]
            stats.append(dict(raw=round(float(np.exp(np.log(raw).mean())),6),
                              adjusted=round(float(np.exp(np.log(adjusted).mean())),6)))
        out[scope]=stats
    return out

def main():
    assert __debug__
    inventory={p.stem:Trial(p.stem) for p in sorted((RESULTS/'summary').glob('*.json'))}
    costs=read(RESULTS/'costs.json',{}).get('refresh',{})
    out={}
    for key,t in inventory.items():
        relevant={s:t.metrics(s) for s in SCOPES}
        rare=t.summaries['rare']
        record=dict(verified=t.record['checked'],timing_sha256=t.raw_sha256,metrics=relevant,
                    resources=t.resources(),variation=t.variation())
        if t.cfg['split']=='hold' and t.cfg['layout']=='u32' and costs:
            v=t.cfg['variant']
            methods=['groups' if v=='matched' else 'binary',
                     'pages' if v=='paged' else 'groups' if v in ('matched','groups','grouped','capped') else 'binary']
            checks=[]
            for engine,kind in enumerate(methods):
                cost=costs[kind]
                ok=[rare['geo'][engine]>=2,rare['ci'][engine][0]>1,
                    relevant['broad']['median_index_over_scan'][engine]<=1.05,cost['active_pct']<=5]
                checks.append(dict(index=kind,rare=ok[0],low=ok[1],broad=ok[2],size=ok[3],
                    passed=all(ok),break_even={s:dict(
                      full=required(cost['full']['ms'],values['saved_ms'][engine]),
                      plus_pin=required(cost['full']['ms']+cost['pin']['ms'],values['saved_ms'][engine]),
                      all_in=required(cost['full']['ms']+cost['pin']['ms']+cost['admit']['ms'],values['saved_ms'][engine]),
                      batch=required(cost['batch']['ms'],values['saved_ms'][engine]))
                      for s,values in relevant.items()}))
            record['gates']=checks
        out[key]=record
        print(key,record['verified'],'balanced DI/ZI',relevant['equal']['geo'][3],relevant['equal']['sum_gain'][3],
              'broad DI/D, ZI/Z',*relevant['broad']['median_index_over_scan'])
    pairs=[('11-native','13-capped'),('13-capped','14-pages'),('13-capped','15-ranges'),
           ('22-grouped','23-capped'),('23-capped','24-pages'),('23-capped','25-ranges')]
    changes={a+'--'+b:change(inventory[a],inventory[b]) for a,b in pairs if a in inventory and b in inventory}
    total=sum(t['verified'] for t in out.values())
    print('checked timing rows',total)
    write(RESULTS/'audit.json',dict(checked=total,trials=out,comparisons=changes))
if __name__=='__main__':main()
