"""Rebuild publication lag and network counters from the isolated R2 trials.

Offline verification has no PyIceberg, Wrangler or guest dependency.
"""
from collections import Counter
from statistics import median
import argparse
from common import RESULT,WORK,manifest,read,write,record,report

def counts(*stats):
    c=Counter()
    for phases in stats:
        for m in phases.values():
            assert all(type(v)==int and v>=0 for v in m.values())
            c.update(m)
    return {k:c[k] for k in ('GET','HEAD','PUT','rx','tx','retries','miss','failed')}

def seconds(ns):return round(ns/1e9,5)

def controls(jobs,details):
    expected=[(1,10),(1,20),(2,20),(2,10),(3,10),(3,20),
              (3,20),(3,10),(2,10),(2,20),(1,20),(1,10),
              (4,10),(4,20),(4,20),(4,10)]
    assert details['hops']==[2,3,4]
    trials=details['trials']
    assert [(r['job'],r['fan']) for r in trials]==expected
    for r in trials:
        j=jobs[r['job']-1]
        stats=r['stats']
        assert r['checked'] and r['files']==j['added'] and r['groups']==j['groups']
        assert set(stats)=={'dictionary','footer','file_head'}
        assert stats['dictionary']['GET']-stats['dictionary']['retries']==r['groups']
        assert stats['dictionary']['rx']>=j['dictBytes'] or j['writer']['retries']>0
        assert stats['footer']['GET']-stats['footer']['retries']==r['files']
        assert stats['file_head']['HEAD']-stats['file_head']['retries']==r['files']
        assert counts(stats)['PUT']==0 and r['elapsed']>0
    pairs=[]
    savings=[]
    for i in range(0,len(trials),2):
        a,b=sorted(trials[i:i+2],key=lambda r:r['fan'])
        assert a['job']==b['job']
        savings.append(1-b['elapsed']/a['elapsed'])
        pairs.append(dict(job=a['job'],ten=seconds(a['elapsed']),twenty=seconds(b['elapsed']),
            ratio=round(a['elapsed']/b['elapsed'],4)))
    return dict(pairs=pairs,prep=counts(details['preparation']),
        io=counts(*(r['stats'] for r in trials)),median=round(median(p['ratio'] for p in pairs),4),
        savings=round(median(savings),5),wins=sum(v>0 for v in savings))

def reads(layout,jobs,details):
    target=next(c for c in layout['cases'] if c['name']=='low')
    assert target['key']==details['key']
    trials=details['trials']
    assert [(r['sequence'],r['level']) for r in trials]==[(1,'current'),(2,'current'),(3,'current'),
        (4,'current'),(5,'waiting'),(5,'current'),(5,'scan')]
    for r in trials:
        events=counts(r['stats'])
        assert r['expected']==[target['count'],target['total']]
        assert set(r['sql'])=={'D','Z'} and min(r['sql'].values())>0
        assert events['PUT']==events['HEAD']==0 and events['GET']-events['retries']==r['gets']
        assert events['rx']>=r['volume']>0 and r['fetch']>0
        assert 0<r['files']<=r['gets']<=r['groups']
        if r['sequence']==1:assert r['mapped']==r['files']
        else:assert 0<r['mapped']<r['files']
        if r['level']=='current':
            assert r['groups']<=target['count']
    assert trials[-1]['groups']==jobs[-1]['checked'] and trials[-1]['files']==jobs[-1]['files']
    assert trials[-1]['mapped']==jobs[-1]['reused']
    assert trials[-2]['volume']<trials[-3]['volume']<trials[-1]['volume']
    assert trials[-3]['groups']>=jobs[-1]['groups']
    return dict(key=target['key'],count=target['count'],total=target['total'],
        points=[dict(seq=r['sequence'],coverage=r['level'],volume=r['volume'],gets=r['gets'],
                groups=r['groups'],files=r['files'],mapped=r['mapped'],seconds=seconds(r['fetch'])) for r in trials],
        io=counts(*(r['stats'] for r in trials)),prep=counts(details['preparation']))

def population(layout,jobs,sql,points):
    """Check estimates against the original corpus and all physical SQL reads."""
    assert [x['sequence'] for x in points]==list(range(1,6))
    base=read(RESULT/'traffic.json',{})['levels']['current']
    present=layout['input']['distributions']['present']
    out=[]
    for i,x in enumerate(points):
        total=jobs[i-1]['checked'] if i else layout['input']['groups']
        assert x['groups']==x['scan']['groups']==total
        info=dict(seq=i+1,scan=x['scan']['bytes'])
        for mode in (['current','waiting'] if i else ['current']):
            data=x[mode]
            assert data['covered']==total-(jobs[i-1]['groups'] if mode=='waiting' else 0)
            mix=data['mixes']
            assert set(mix)==set(base['mixes'])
            assert mix['uniform']['n']==mix['weighted']['n']==present
            assert sum(mix[k]['n'] for k in ['rare','low','partial','broad'])==present
            for k,t in mix.items():
                ref=base['mixes'][k]
                assert t['n']==ref['n'] and 0<t['files']<=t['gets']<=total
                assert 0<t['volume']<=x['scan']['bytes']+total*8192
                if i==0:
                    assert (t['volume'],t['gets'],t['files'])==(ref['bytes'],ref['gets'],ref['files'])
            if i==0:assert all(v==base['cases'][k] for k,v in data['probes'].items())
            info[mode]={k:t['volume'] for k,t in mix.items()}
        out.append(info)
    for r in sql['points']:
        x=points[r['seq']-1]
        p=x['scan'] if r['coverage']=='scan' else x[r['coverage']]['probes']['low']
        assert r['volume']==p['bytes'] and all(r[k]==p[k] for k in ('groups','gets','files'))
    return dict(present=present,missing=layout['input']['features']-present,
                sizes={k:m['n'] for k,m in base['mixes'].items()},points=out)

def sanitize(folder,k):
    def entry(role):return read(folder/f'{role}-{k}.json',None)
    rewrite,commit,build,reader,valid=map(entry,['rewrite','commit','build','read','validation'])
    assert commit['previous']==rewrite['started_at']==build['previous']==reader['previous']
    assert commit['snapshot']==build['snapshot']==reader['snapshot']
    assert commit['sequence']==k+1 and build['pid']!=reader['pid']
    out=dict(sequence=k+1,job=k,verified=valid['verified'],checked=valid['checked'],
        validation=valid['stats'],rewrite_ns=rewrite['elapsed'],rewrite=rewrite['stats'],
        commit=commit['stats'],commit_ns=commit['committed']-commit['start'],summary=commit['summary'])
    for name,r,timing in [('writer',build,('detected','planned','start','uploaded','published')),
                          ('reader',reader,('detected','planned','found','visible'))]:
        x={key:r[key] for key in ('warm','warm_ns','polls','stats','period','steps','files','changed')}
        x.update({key:r[key]-commit['committed'] for key in timing})
        out[name]=x
    out['writer'].update({key:build[key] for key in ('groups','items','root_bytes','added','reused','retired','fan')})
    install=reader['installation']
    out['reader'].update(loaded=install['loaded'],resident=install['resident'],install=install['end']-install['start'],
        keys=reader['keys'],checks=reader['checks'],matched=reader['match_groups'],uncovered=reader['uncovered'])
    return out

def verify_build(x):
    items=x['items']
    w=x['stats']
    assert x['groups']==sum(r['groups'] for r in items)
    assert len(items)==x['added'] and x['added']>0
    assert w['file_head']['HEAD']-w['file_head']['retries']==len(items)
    assert w['footer']['GET']-w['footer']['retries']==len(items)
    assert w['dictionary']['GET']-w['dictionary']['retries']==x['groups']
    assert w['segment']['PUT']-w['segment']['retries']==len(items)
    assert w['root']['PUT']-w['root']['retries']==1
    assert w['root']['tx']==x['root_bytes'] and w['segment']['tx']==sum(i['tx'] for i in items)
    assert sum(i['rx'] for i in items)<=w['dictionary']['rx']
    for i in items:
        assert 1<=i['groups']<=32 and 0<i['rx']<i['bytes'] and 0<i['tx']<i['raw']
        assert 0<i['sent']<i['built']<i['sent_to_r2']<=x['uploaded']-x['start']
    assert x['start']<x['uploaded']<x['published']

def audit(layout,d,complete=True):
    base=d['registration']
    assert base['version']==2 and base['files']==107 and base['size']==layout['input']['parquet']
    assert base['rows']==layout['input']['entries'] and base['stats']['independent']['GET']==1
    seed=d['seed']
    verify_build(seed)
    assert seed['groups']==d['seed_check']['groups']==3416 and seed['added']==base['files']
    assert seed['elapsed']>=seed['published']-seed['start']
    assert len(d['seed_check']['keys'])==6
    summary=dict(initial=dict(files=base['files'],rows=base['rows'],size=base['size'],groups=seed['groups'],
                 time=seconds(seed['elapsed']),reader=seconds(d['seed_check']['elapsed']),
                 registration=counts(base['stats']),io=counts(seed['stats']),reload=counts(d['seed_check']['stats'])),jobs=[])
    n=base['files']
    total=base['size']
    groups=seed['groups']
    assert len(d['jobs'])==4 if complete else 0<len(d['jobs'])<=4
    for k,j in enumerate(d['jobs'],1):
        assert j['sequence']==k+1 and j['job']==k
        b,r,s=j['writer'],j['reader'],j['summary']
        assert s['operation']=='replace' and int(s['total-delete-files'])==0
        assert int(s['total-records'])==base['rows'] and int(s['added-records'])==int(s['deleted-records'])
        verify_build(b)
        added,removed=b['added'],b['retired']
        assert added==int(s['added-data-files'])==r['loaded']==b['changed']==r['changed']
        assert 0<added<removed==int(s['deleted-data-files'])==(27 if k<4 else n-26)
        assert n-removed==b['reused']==r['resident']
        n+=added-removed
        assert n==int(s['total-data-files'])==b['files']==r['files']
        change=int(s['added-files-size'])
        before=int(s['removed-files-size'])
        assert change==sum(i['bytes'] for i in b['items'])==r['uncovered']
        total+=change-before
        assert total==int(s['total-files-size'])
        if k<4:
            first=26+27*(k-1)
            batch=layout['files'][first:first+removed]
            assert before==sum(f['bytes'] for f in batch)
            assert int(s['deleted-records'])==sum(f['rows'] for f in batch)
            groups-=sum(f['groups'] for f in batch)
        else:
            assert before==sum(x['change'] for x in summary['jobs'])
            assert int(s['deleted-records'])==sum(x['rows'] for x in summary['jobs'])
            groups=sum(f['groups'] for f in layout['files'][:26])
        groups+=b['groups']
        assert groups==j['checked'] and r['keys']==len(r['matched'])==6
        assert r['matched'][0]==1 and r['matched'][-1]==0
        assert b['steps']==r['steps']==1 and b['period']==r['period']==.5
        assert b['detected']<=b['planned']<=b['start'] and r['detected']<=r['planned']<r['found']
        assert r['visible']>=r['found']+r['install'] and r['visible']>=b['published']>0
        for x in (b,r):
            s1=x['stats']['catalog']
            assert s1['GET']-s1['retries']==x['polls']
            assert x['warm_ns']>0
        assert r['stats']['root']['GET']-r['stats']['root']['retries']==r['checks']
        assert r['stats']['segment']['GET']-r['stats']['segment']['retries']==added
        assert r['stats']['segment']['rx']>=b['stats']['segment']['tx']
        assert j['rewrite']['rewrite_read']['rx']>=before and j['rewrite']['rewrite_write']['tx']>=change
        wb,rb=counts(b['stats']),counts(r['stats'])
        assert wb['rx']<change and rb['tx']==0
        item=dict(job=k,change=change,before=before,files=n,rows=int(s['added-records']),checked=j['checked'],
            added=added,removed=removed,reused=b['reused'],groups=b['groups'],updated=j['verified'],
            rewrite=seconds(j['rewrite_ns']),commit=seconds(j['commit_ns']),detect=seconds(b['detected']),
            plan=seconds(b['planned']),publish=seconds(b['published']),found=seconds(r['found']),
            visible=seconds(r['visible']),install=seconds(r['install']),checks=r['checks'],
            dictBytes=b['stats']['dictionary']['rx'],footBytes=b['stats']['footer']['rx'],
            dictMs=round(b['stats']['dictionary']['ns']/1e6/b['stats']['dictionary']['GET'],2),
            builder=seconds(sum(z['built']-z['sent'] for z in b['items'])),
            compactor=counts(j['rewrite'],j['commit']),writer=wb,reader=rb,
            warm=counts(b['warm'],r['warm']),validation=counts(j['validation']))
        summary['jobs'].append(item)
    if 'controls' in d:summary['controls']=controls(summary['jobs'],d['controls'])
    if 'sql' in d:summary['sql']=reads(layout,summary['jobs'],d['sql'])
    if 'population' in d:summary['population']=population(layout,summary['jobs'],summary['sql'],d['population'])
    if complete:assert all(k in d for k in ('controls','sql','population'))
    return summary

def collect(complete=False):
    root=WORK/'iceberg'
    folder=root/(root/'run').read_text().strip()
    def clean(key,*omit):
        return {k:v for k,v in read(folder/f'{key}.json',{}).items() if k not in omit}
    d=dict(registration=clean('registration','uuid','snapshot'),
           seed=clean('seed','root_hash'),seed_check=clean('seed-check'),
           jobs=[sanitize(folder,i) for i in range(1,5) if (folder/f'validation-{i}.json').exists()])
    for key,file in [('controls','concurrency'),('sql','sql')]:
        if (folder/(file+'.json')).exists():d[key]=clean(file)
    if (folder/'population.json').exists():d['population']=read(folder/'population.json',[])
    d['summary']=audit(manifest(),d,complete)
    return d

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--final',action='store_true')
    opts=p.parse_args()
    d=collect(opts.final)
    if opts.final:record('iceberg',d)
    report('iceberg',d['summary'])
    for j in d['summary']['jobs']:
        print('Job',j['job'],j['change'],j['publish'],j['visible'],j['writer'])
