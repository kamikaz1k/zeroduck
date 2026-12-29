"""Portable checks for partitioning, actual R2 transfers and read controls.

No credentials, VM or Iceberg installation needed for the results archive.
Recompute medians and operation estimates from each observation, including
setup and validation reads. Separate the earlier control campaign.
"""
from collections import Counter,defaultdict
from itertools import permutations
from statistics import median
from hashlib import sha256
import argparse,gzip,json
from common import RESULT,WORK,record,read,report
from ice_audit import counts
from guard_audit import (timings,ms,read_gate,compare,slot_stats,triplet_stats,SHORT)
HOME=WORK/'partitions'
LONG=('rare','low','broad')
KEYS=(*LONG,'new','middle','miss')
ARCHIVE=RESULT/'partitions.json.gz'

def add(*rows):return counts(dict(enumerate(rows)))
def dollars(io):return round((4.5*io['PUT']+.36*(io['GET']+io['HEAD']))/1e6,9)
def sec(ns):return round(ns/1e9,5)
def delta(x,y):
    assert len(x)==len(y) and min(x)>0
    return dict(shift=round(median((b/a-1)*100 for a,b in zip(x,y)),4),
                ms=ms(median(b-a for a,b in zip(x,y))),n=len(x))

def relative(x,y):
    return delta([r['ns'] for r in x],[r['ns'] for r in y])

def control(data):
    a=compare(data['plans'])
    b=triplet_stats(data['move'])
    s=slot_stats(data['slots'])
    g=read_gate(a,b)
    assert a['rounds']==160 and a['sqlRounds']==12 and b['rounds']==72 and not b['restarts']
    assert data['comparison']==dict(slots=s,gate=g,plans=a,sql=b)
    return dict(gate=g,answers=b['answers'],cases=b['cases'],plans=a['probes'])

def writer(data,ice):
    rows=[]
    network=[data['resume']]
    assert data['n']==32 and len(data['rows'])==5
    for seq,r in enumerate(data['rows'],1):
        job=ice['initial'] if seq==1 else ice['jobs'][seq-2]
        assert r['seq']==seq and r['hops']==(seq!=1)
        assert r['amount']==job['size' if seq==1 else 'change']
        assert r['rebuilt']==job['groups'] and r['added']==job['files' if seq==1 else 'added']
        assert r['retired']==(0 if seq==1 else job['removed'])
        assert r['visible']==sum(r[k] for k in ('discovery','publication','open','lookup'))
        assert 0<r['root']<=16000000 and 0<r['children']<=32 and r['changed']+r['unchanged']<=32
        assert r['changed']+r['unchanged']>=r['children'] and 0<=r['kept']<r['blocks']
        assert r['io']==counts(r['stats']) and r['read_io']==counts(r['reader'])
        assert r['stats']['part_root']['PUT']==1 and r['stats']['part_root']['tx']==r['root']
        d=r['stats']['dictionary']
        assert d['GET']-d['retries']==r['rebuilt']
        assert r['check_io']['GET']>=1 and r['check_io']['rx']>=r['root']
        assert r['read_io']['PUT']==0 and r['reader']['part_root']['rx']>=r['root']
        target=next(x for x in ice['sql']['points'] if x['seq']==seq and x['coverage']=='current')
        assert all(target[k]==r['target'][k] for k in ('groups','gets','files'))
        assert target['volume']==r['target']['bytes']
        network.extend((r['io'],r['read_io'],r['check_io']))
        out={k:r[k] for k in ['seq','amount','changed','unchanged','added','retired','rebuilt',
                              'children','root','routes','directories','raw','io','read_io','kept','blocks']}
        out.update({k:sec(r[k]) for k in ('discovery','publication','open','lookup','visible')})
        out['cost']=dollars(add(r['io'],r['read_io']))
        rows.append(out)
    assert data['pages']['peak']<=4<<20 and data['directories']['peak']<=16000000
    return dict(rows=rows,io=add(*network))

def read_comparison(data,packed):
    modes=['flat','parts']+(['packed'] if packed else [])
    comparisons=data['rows']
    rounds=6 if packed else 4
    assert data['n']==32 and len(comparisons)==30+3*(rounds-1)
    assert len(data['prep'])==5
    net=[]
    for i,p in enumerate(data['prep'],1):
        assert p['seq']==i and p['io']==counts(p['stats'])
        net.append(p['io'])
    groups=defaultdict(list)
    for r in comparisons:
        assert 1<=r['seq']<=5 and r['key'] in KEYS and sorted(r['order'])==sorted(modes)
        groups[(r['seq'],r['key'])].append(r)
        for m in modes:
            q=r[m]
            assert q['mode']==m and q['ns']==q['open']+q['first']
            assert q['io']==counts(q['stats']) and not q['io']['PUT']
            assert q['targets']==r['flat']['targets']
            assert 1<=q['io']['GET']<=513+q['io']['retries']
            assert q['pages']['peak']<=4<<20 and q['cache']['peak']<=16_000_000
            if m!='flat':assert q['targets']<=q['candidates']<=32
            if m=='packed':
                assert set(q['touched'])<=set(q['opened'])<=set(q['active'])
                assert q['candidates']==len(set(q['opened']))==r['parts']['candidates']
                assert len(set(q['touched']))==q['targets']
            if not q['warm_io']['GET']:assert len(q['warm'])==24
            else:assert 4<=len(q['warm'])<=24
            net.extend((q['io'],q['warm_io']))
    assert len(groups)==30
    cases={}
    for (seq,key),rows in groups.items():
        k=rounds if seq==5 and key in LONG else 1
        assert [r['lap'] for r in rows]==list(range(k))
        if packed and k==6:assert {tuple(r['order']) for r in rows}==set(permutations(modes))
        if seq!=5:continue
        case=cases[key]=dict(targets=rows[0]['flat']['targets'],candidates=rows[0]['parts']['candidates'])
        for m in modes:
            samples=[r[m] for r in rows]
            row=samples[0]
            assert all(x['io']['GET']-x['io']['retries']==row['io']['GET']-row['io']['retries'] for x in samples)
            assert len({x['io']['rx'] for x in samples if not x['io']['retries']})<=1
            case[m]=dict(cold=timings([x['ns'] for x in samples]),
                         open=timings([x['open'] for x in samples]),
                         warm=timings([t for x in samples for t in x['warm']]),
                         hits=sum(len(x['warm']) for x in samples),
                         warm_io=add(*(x['warm_io'] for x in samples)),
                         sample=row['io'],directory=row['stats'].get('directory',{}).get('rx',0),
                         root=row['stats']['root' if m=='flat' else 'part_root']['rx'],
                         page=row['stats'].get('page',{}).get('rx',0),
                         vsFlat=relative([x['flat'] for x in rows],samples))
        if packed:
            case.update({k:rows[0]['packed'][k] for k in ['touched','opened','active']})
            case['vsParts']=relative([r['parts'] for r in rows],[r['packed'] for r in rows])
    assert cases['rare']['targets']==1 and cases['low']['targets']==21 and cases['broad']['targets']==28
    return dict(cases=cases,io=add(*net),n=len(comparisons)*len(modes),
                catalog=ms(data['prep'][-1]['catalog']),inventory=ms(data['prep'][-1]['inventory']),
                pin=data['prep'][-1]['io'])

def sql_results(log,ice,packed=False,partial=False):
    controls={q['coverage']:q for q in ice['sql']['points'] if q['seq']==5}
    assert log['n']==32 and log['startup']
    net=[]
    cases=defaultdict(lambda:defaultdict(list))
    for r in log['startup']:
        net.extend([r['pin'],r['offset_io'],*r.get('primes',[])])
        net.extend(v['io'] for v in r['views'].values())
    for r in log['runs']:
        assert r['mode'] in ('scan','parts','flat','resident','waiting') and r['key'] in (*SHORT,'broad')
        if r['lap']:
            assert 1<=r['lap']<=6 and r['mode'] in ('resident','flat','parts') and r['key'] in SHORT
        else:
            assert r['mode']=='scan' or (r['mode']=='parts' and r['key']=='broad') or (
                r['mode']=='waiting' and r['key'] in ('rare','low'))
        assert r['epoch'] in (1,2) and r['total']>=sum(r['answer'].values())-r['prepare']
        assert set(r['answer'])==set(r['sql'])=={'Z','D'}
        for e in 'ZD':assert r['answer'][e]>=r['prepare']+r['sql'][e]
        assert r['prepare']>=r['lookup']+r['fetch']
        assert r['io']['GET']-r['io']['retries']==r['gets']
        assert r['io']['rx']>=r['volume']
        if not r['io']['retries']:assert r['io']['rx']==r['volume']
        assert not r['io']['PUT'] and not r['index']['PUT']
        if r['mode']=='scan' or r['key']=='low':
            c=controls[r['mode'] if r['mode'] in ('scan','waiting') else 'current']
            assert all(c[k]==r[k] for k in ('groups','volume','gets'))
        if r['mode']=='scan':assert not any(r['index'].values())
        cases[r['key']][r['mode']].append(r)
        net.extend((r['io'],r['index']))
    lazy={}
    for r in log['lazy']:
        k=r['key']
        assert k not in lazy and k in ('rare','low','miss')
        assert r['io']==counts(r['stats']) and r['ns']>r['lookup']>0
        if k=='miss':
            assert not r['volume'] and not r['sql'] and not any(r['io'].values())
        else:
            assert set(r['sql'])=={'D','Z'}
            assert r['stats']['query']['GET']-r['stats']['query']['retries']==r['gets']
            if cases[k]['parts']:assert all(r[t]==cases[k]['parts'][0][t] for t in ['volume','gets','groups'])
        lazy[k]=dict(both=ms(r['ns']),lookup=ms(r['lookup']),io=r['io'],index=r['index'],data=r['volume'],
                     extra=r['io']['GET']+r['io']['HEAD']-r['gets'])
        net.extend((r['io'],r['index']))
    def stats(rows):
        lead=rows[0]
        assert all(all(r[k]==lead[k] for k in ('gets','volume','groups')) for r in rows)
        out=dict(n=len(rows),volume=lead['volume'],gets=lead['gets'],groups=lead['groups'],
                 index=add(*(r['index'] for r in rows)),data=add(*(r['io'] for r in rows)))
        for e in 'ZD':
            out[e]=timings([q['answer'][e] for q in rows])
            out['sql'+e]=timings([q['sql'][e] for q in rows])
        for k in ('lookup','fetch','prepare'):out[k]=timings([q[k] for q in rows])
        return out
    table={}
    for k,entries in cases.items():
        if not entries:continue
        table[k]={m:stats(rows) for m,rows in entries.items() if rows}
        if k in SHORT and all(len(entries[m])==6 for m in ['flat','resident','parts']):
            orders=[tuple(r['mode'] for r in log['runs'] if r['lap']==i and r['key']==k) for i in range(1,7)]
            assert set(orders)==set(permutations(('flat','resident','parts')))
            for m in ('flat','resident','parts'):
                assert [r['lap'] for r in entries[m]]==list(range(1,7))
                assert sum(r['epoch']==1 for r in entries[m])==3
                assert [r['epoch'] for r in entries[m]]==[r['epoch'] for r in entries['parts']]
                assert all(table[k][m][a]==table[k]['parts'][a] for a in ('volume','gets','groups'))
                if m=='parts':continue
                table[k][m]['changeLookup']=delta([r['lookup'] for r in entries[m]],
                                                  [r['lookup'] for r in entries['parts']])
                for e in 'ZD':
                    table[k][m]['change'+e]=delta([r['answer'][e] for r in entries[m]],
                                                  [r['answer'][e] for r in entries['parts']])
        if not partial:
            if k in SHORT:
                assert all(table[k][m]['n']==6 for m in ('flat','resident','parts'))
            else:assert table[k]['parts']['n']==1
            if k!='new' or not packed:assert table[k]['scan']['n']==1
            if k in ('rare','low'):assert table[k]['waiting']['n']==1
    if not partial:
        assert set(table)==set((*SHORT,'broad')) and set(lazy)=={'rare','low','miss'}
        assert len(log['runs'])==(60 if packed else 61)
        if packed:assert log['cache']['adaptive'] and log['cache']['pages']['peak']<=4<<20
        assert table['broad']['scan']['groups']==table['broad']['parts']['groups']
    comparisons=[]
    for k in SHORT:
        for m in ('resident','flat'):
            for e in 'ZD':
                change=table.get(k,{}).get(m,{}).get('change'+e)
                if change is not None:
                    observations=change['shift']>5 and change['ms']>1
                    comparisons.append(dict(key=k,engine=e,control=m,investigate=observations,**change))
    if not partial:assert len(comparisons)==12
    return dict(cases=table,lazy=lazy,io=add(*net),answers=2*len(log['runs'])+2*sum(k!='miss' for k in lazy),
                comparisons=comparisons,
                warm_gets=sum(x['index']['GET'] for x in log['runs'] if x['lap']),
                warm_pairs=sum(int(x['lap']>0) for x in log['runs']))

def pending(data,sql,verified):
    samples=data['rows']
    assert [(r['base'],r['target']) for r in samples]==[(i,j) for i in range(1,5) for j in range(i+1,6)]
    net=[]
    series=[]
    independent={}
    for r in samples:
        assert r['target']-r['base']==r['hops'] and r['added'] and r['dropped']
        assert set(r['cases'])==set(KEYS) and r['open']>0 and r['discovery']>0
        net.append(r['setup'])
        row={k:r[k] for k in ('base','target','added','dropped','setup')}
        row['discovery']=ms(r['discovery'])
        for k,t in r['cases'].items():
            assert t['ns']>0
            net.append(t['index'])
            fresh=t['current']
            wait=t['waiting']
            snap=verified['rows'][r['target']-1]
            assert fresh==independent.setdefault((r['target'],k),fresh)
            assert all(wait[v]>=fresh[v] for v in ('bytes','groups','files'))
            assert wait['groups']<=snap['groups'] and wait['files']<=snap['files']
            assert wait['files']>=r['added']
            if k=='miss':assert not any(fresh.values()) and wait['files']==r['added']
            if k=='broad':
                # A compaction changed the grouping. One S4 group lacks
                # this key, although every S5 group contains it.
                assert wait['groups']==snap['groups']
                assert fresh['groups']==snap['groups']-int(r['target']==4)
                if fresh['groups']==snap['groups']:assert wait==fresh
            row[k]=dict(current=fresh,waiting=wait)
            if (r['base'],r['target'])==(4,5) and k in sql['cases']:
                for mode,p in [('parts',fresh),('waiting',wait)]:
                    if mode not in sql['cases'][k]:continue
                    q=sql['cases'][k][mode]
                    assert q['volume']==p['bytes'] and q['gets']==p['gets'] and q['groups']==p['groups']
        series.append(row)
    io=add(*net)
    assert not io['PUT']
    return dict(rows=series,io=io,n=len(samples)*len(KEYS))

def wait_for_index(data,packed,sql,pending):
    net=list(data['setup'])
    rows=data['rows']
    assert data['n']==32 and net and [r['key'] for r in rows]==['rare','low','low','rare','rare','low']
    cases={}
    for i,r in enumerate(rows):
        k=r['key']
        assert r['lap']==i and r['rebuilt']==packed['rebuilt']==1439
        assert r['outputs']==packed['io']['PUT'] and r['output_bytes']==packed['io']['tx']
        assert r['plan']==pending['rows'][-1][k]['current']
        assert r['stats']['dictionary']['GET']-r['stats']['dictionary']['retries']==r['rebuilt']
        assert r['stats']['would_put']['HEAD']-r['stats']['would_put']['retries']==r['outputs']
        assert r['reader']['part_root']['rx']>=packed['root']
        assert r['reader']['catalog']['GET']>=1
        assert 0<r['discover']<r['writer']
        assert r['prepare']>=r['writer']+r['lookup']+r['fetch'] and min(r['lookup'],r['fetch'])>0
        assert set(r['answer'])==set(r['sql'])=={'Z','D'}
        assert all(r['answer'][e]>=r['prepare']+r['sql'][e]>r['prepare'] for e in 'ZD')
        assert sum(r['answer'].values())-r['prepare']<=r['total']
        count=r['plan']['files']
        for request,method,n in [('file_head','HEAD',count),('header','GET',count),('footer','GET',count),
                                 ('query','GET',r['plan']['gets'])]:
            q=r['data'][request]
            assert q[method]-q['retries']==n
        q=r['data']['query']
        assert q['rx']>=r['plan']['bytes'] and (q['retries'] or q['rx']==r['plan']['bytes'])
        net.extend([counts(r[field]) for field in ('stats','reader','data')])
    for k in ('rare','low'):
        trials=[q for q in rows if q['key']==k]
        base=sql['cases'][k]['waiting']
        reader=add(*(counts(q['reader'],q['data']) for q in trials))
        writer=add(*(counts(q['stats']) for q in trials))
        assert base['volume']>trials[0]['plan']['bytes']
        cases[k]=dict(n=len(trials),writer=writer,reader=reader,
                      plan=trials[0]['plan'],rebuild=timings([q['writer'] for q in trials]),
                      **{e:timings([q['answer'][e] for q in trials]) for e in 'ZD'})
    io=add(*net)
    assert not io['PUT']
    return dict(answers=2*len(rows),io=io,cases=cases)

def traffic(data,packed):
    from shared_audit import paired
    arms=('idle','busy','priority')
    modes=('resident','flat','packed')
    blocks=data['blocks']
    assert data['n']==32 and len(blocks)==6 and {tuple(b['order']) for b in blocks}==set(permutations(arms))
    assert data['cache']['peak']<=16000000
    assert data['adaptive'] and data['pages']['peak']<=4<<20
    net=[data['setup']]
    index=defaultdict(list)
    cases={}
    def check(q):
        assert q['key'] in SHORT and q['mode'] in modes and q['epoch'] in (1,2)
        signature=q['volume'],q['gets'],q['groups']
        assert signature==cases.setdefault(q['key'],signature)
        assert q['io']['GET']-q['io']['retries']==q['gets'] and q['io']['rx']>=q['volume']
        assert q['end']-q['start']>=q['total']>max(q['answer'].values())
        assert q['prepare']>=q['lookup']+q['fetch']
        assert sum(q['answer'].values())-q['prepare']<=q['total']
        assert all(q['answer'][e]>=q['prepare']+q['sql'][e] for e in 'ZD')
        net.extend((q['io'],q['index']))
        index[q['mode']].append(q['index'])
    assert [(r['mode'],r['key']) for r in data['primed']]==[(m,'rare') for m in modes]
    for r in data['primed']:check(r)
    writers=[]
    triples=[]
    overlap=[]
    for lap,b in enumerate(blocks):
        assert b['lap']==lap
        a=b['arms']
        assert set(a)==set(arms) and set(b['order'])==set(arms)
        assert a['idle']['writer'] is None
        cap=a['priority']['gate']
        assert cap['during']==2 and 0<cap['busy_peak']<=2 and cap['blocked']>0
        assert all(cap[k]==0 for k in ('active','waiting','readers'))
        jobs=tuple(a[phase]['writer'] for phase in arms[1:])
        writers.append(jobs)
        for job in jobs:
            assert job['groups']==1439 and job['ns']==job['end']-job['start']
            assert counts(job['stats'])==job['io']
            assert job['outputs']==packed['io']['PUT'] and job['output_bytes']==packed['io']['tx']
            assert job['stats']['dictionary']['GET']-job['stats']['dictionary']['retries']==1439
            net.append(job['io'])
        rows=[a[phase]['rows'] for phase in arms]
        assert all(len(row)==13 for row in rows)
        assert all(all(x['end']<=y['start'] for x,y in zip(row,row[1:])) for row in rows)
        want={(m,k,e) for m in modes for k in ('rare','new') for e in (1,2)}
        assert {(r['mode'],r['key'],r['epoch']) for r in rows[0] if r['key']!='low'}==want
        assert rows[0][6]['key']=='low' and rows[0][6]['mode']==modes[lap%3]
        for triple in zip(*rows,strict=True):
            for q in triple:check(q)
            assert len({(q['key'],q['epoch'],q['mode']) for q in triple})==1
            triples.append(triple)
            if all(j['start']<=q['start'] and q['end']<=j['end'] for q,j in zip(triple[1:],jobs)):
                overlap.append(triple)
    def compare(sample):
        groups={}
        for label in ('short','low',*modes):
            def keep(q):return q['key']=='low' if label=='low' else q['key']!='low' and label in ('short',q['mode'])
            group=[r for r in sample if keep(r[0])]
            if not group:continue
            def split(i,j):
                pairs=[(r[i],r[j]) for r in group]
                return {**{e:paired(pairs,lambda r:r['answer'][e]) for e in 'ZD'},
                        'prepare':paired(pairs,lambda r:r['prepare'])}
            groups[label]=dict(n=len(group),busy=split(0,1),limited=split(0,2),priority=split(1,2))
        return groups
    io=add(*net)
    assert not io['PUT']
    by_policy={}
    for phase in arms:
        jobs=[b['arms'][phase] for b in blocks]
        queries=[r for job in jobs for r in job['rows']]
        by_policy[phase]=dict(data=add(*(r['io'] for r in queries)),index=add(*(r['index'] for r in queries)),
                              writer=add(*(job['writer']['io'] for job in jobs if job['writer'])))
    # Every policy runs the same physical projections. Count cache churn
    # separately. Index misses can depend on order across policy boundaries.
    assert len({p['data']['rx'] for p in by_policy.values() if not p['data']['retries']})<=1
    assert io==add(data['setup'],*(r[k] for r in data['primed'] for k in ('io','index')),
                   *(v for policy in by_policy.values() for v in policy.values()))
    return dict(n=len(triples),answers=6*len(triples)+2*len(data['primed']),io=io,
                by_policy=by_policy,
                index={mode:add(*rows) for mode,rows in index.items()},
                all=compare(triples),overlap=compare(overlap),fully=len(overlap),
                writer=paired(writers,lambda w:w['ns']))

def cache_slots(data,mixed=False,adaptive=False):
    net=[data['setup']]
    groups=defaultdict(list)
    def variant(r):
        if 'adaptive' in r:return 'adaptive'
        return 'split' if 'compressed' in r else str(r['slots'])
    modes=('256','adaptive') if adaptive else ('256','split') if mixed else ('64','256')
    for trial in data['rows']:
        profile=trial['profile']
        labels=trial['labels']
        synthetic=profile in ('edge','large')
        assert set(labels)==({'spread'} if synthetic else set(KEYS))
        assert len(labels)==len(set(labels))
        for run in trial['rows']:
            assert run['pages']['peak']<=4<<20 and run['pages']['high']<=run['slots']
            if variant(run)=='split':
                assert run['slots']==256 and run['compressed']['limit']==2<<20
                assert max(run['compressed']['peak'],run['pages']['peak'])<=2<<20
            if variant(run)=='adaptive':
                x=run['adaptive']
                assert run['slots']==256 and run['pages']['peak']<=x['upper']<=4<<20
                assert (x['activation'] is None)==(x['encoded'] is None)==(run['pages']['evictions']==0)
                if x['encoded']:
                    assert 0<=x['activation']<len(run['probes'])
                    assert x['encoded']['peak']<=x['encoded']['limit']==2<<20
                    assert x['upper']==max(run['pages']['peak'],(2<<20)+x['encoded']['peak'])
            assert run['directory']['peak']<=16_000_000
            assert run['root']['GET']-run['root']['retries']==1
            groups[(profile,variant(run))].append(run)
            rows=run['probes']
            assert [(p['turn'],p['key']) for p in rows]==[
                (i,k) for i in range(9 if synthetic else 4) for k in labels]
            net.extend([run['root'],*(r['io'] for r in rows)])
    out={}
    for profile in ('edge','large','s1','s5'):
        trials=[r for r in data['rows'] if r['profile']==profile]
        assert {tuple(variant(x) for x in t['rows']) for t in trials}==set(permutations(modes))
        assert [r['lap'] for r in trials]==[0,1]
        result=out[profile]={}
        for slots in modes:
            grp=groups[profile,slots]
            warm=[r for u in grp for r in u['probes'] if r['turn']]
            result[str(slots)]=dict(n=len(warm),peak=max(x['pages']['peak'] for x in grp),
                high=max(x['pages']['high'] for x in grp),evictions=sum(u['pages']['evictions'] for u in grp),
                times=timings([r['ns'] for r in warm]),io=add(*(r['io'] for r in warm)))
            if slots=='split':
                result[slots]['compressed']=max(x['compressed']['peak'] for x in grp)
                result[slots]['reused']=sum(x['compressed']['hits'] for x in grp)
            if slots=='adaptive':
                result[slots]['activated']=[x['adaptive']['activation'] for x in grp]
                result[slots]['upper']=max(x['adaptive']['upper'] for x in grp)
            result[slots]['last']=add(*(p['io'] for g in grp for p in g['probes']
                                        if p['turn']==g['probes'][-1]['turn']))
    io=add(*net)
    assert not io['PUT']
    return dict(cases=out,io=io)

def locality(data,baseline):
    frozen=data['choice']
    g=frozen['g']
    assert g==max(i for i,l,r in frozen['distribution'] if min(l,r)>=3)==4
    options=frozen['options']
    assert [g,sum(x['kind']=='one' for x in options),sum(x['kind']=='many' for x in options)] in frozen['distribution']
    assert all(x['groups']==g and x['parts']==(1 if x['kind']=='one' else g) for x in options)
    diff,i,j=min((abs(x['bytes']-y['bytes']),x['key'],y['key'])
                 for x in options for y in options
                 if x['kind']=='one' and y['kind']=='many' and x['gets']==y['gets'])
    assert diff==frozen['delta']
    assert [frozen['cases'][k]['key'] for k in ('one','many')]==[i,j]
    opts={r['key']:r for r in options}
    indexed={r['key']:r for r in data['index']}
    assert set(indexed)==set(opts) and len(indexed)==len(options)==len(data['index'])
    assert Counter(tuple(r['order']) for r in indexed.values())=={('flat','packed'):32,('packed','flat'):32}
    net=[r.get('ready') or r['catalog'] for r in data['openings']]
    for key,row in indexed.items():
        for m in ('flat','packed'):
            q=row[m]
            assert q['mode']==m and q['targets']==opts[key]['parts']
            assert q['io']==counts(q['stats']) and q['ns']==q['open']+q['first']
            assert q['cache']['peak']<=16_000_000 and q['pages']['peak']<=4<<20
            net.extend((q['io'],q['warm_io']))
        p=row['packed']
        assert set(p['touched'])<=set(p['opened'])<=set(p['active'])
        assert p['candidates']==len(p['opened']) and len(p['touched'])==p['targets']
    assert len(data['runs'])==14 and len(data['lazy'])==2
    assert all([r['key'] for r in data['runs'] if r['lap']==lap]==
               (['one','many'] if lap%2 else ['many','one']) for lap in range(1,7))
    result={}
    for k,entry in frozen['cases'].items():
        key=entry['key']
        ref=opts[key]
        group=[r['packed'] for n,r in indexed.items() if opts[n]['kind']==k]
        picked=indexed[key]['packed']
        st=result[k]=dict(key=key,options=len(group),parts=ref['parts'],plan=ref,opened=picked['candidates'],
                          selected=picked['io'],median_opened=median(r['candidates'] for r in group),
                          cold=timings([r['ns'] for r in group]),
                          median_bytes=median(r['io']['rx'] for r in group),
                          median_gets=median(r['io']['GET'] for r in group))
        lazy=next(x for x in data['lazy'] if x['key']==k)
        assert lazy['volume']==ref['bytes'] and lazy['groups']==g and lazy['gets']==ref['gets']
        assert set(lazy['sql'])=={'Z','D'} and lazy['total']>lazy['lookup']>0
        st['lazy']=dict(io=lazy['io'],index=lazy['index'],both=ms(lazy['total']))
        net.extend((lazy['io'],lazy['index']))
        for mode in ('packed','scan'):
            rows=[r for r in data['runs'] if (r['key'],r['mode'])==(k,mode)]
            if mode=='packed':
                assert len(rows)==6 and sum(x['epoch']==1 for x in rows)==3
                size,gets,groups=ref['bytes'],ref['gets'],g
            else:
                assert len(rows)==1
                r=baseline['cases']['rare']['scan']
                size,gets,groups=r['volume'],r['gets'],r['groups']
            for r in rows:
                assert (r['volume'],r['gets'],r['groups'])==(size,gets,groups)
                assert r['io']['GET']-r['io']['retries']==gets and r['io']['rx']>=size
                assert sum(r['answer'].values())-r['prepare']<=r['total']
                assert all(r['answer'][e]>=r['prepare']+r['sql'][e] for e in 'ZD')
                net.extend((r['io'],r['index']))
            st[mode]={e:timings([r['answer'][e] for r in rows]) for e in 'ZD'}
    return dict(cases=result,delta=diff,io=add(*net),answers=32,
                warm_gets=sum(r['index']['GET'] for r in data['runs'] if r['lap']))

def bootstrap(data,packed):
    test=data['synthetic']
    big=test['info']
    assert (big['files'],big['partitions'],big['peak_files'],big['peak_groups'])==(1953125,512,3815,15260)
    assert big['bytes']==253906250 and test['group']>0 and test['confirmed']>0
    real=data['real']
    assert real['staging']['files']==107 and real['rebuilt']==3416 and real['sequence']==1
    assert all(real[k]==packed[k] for k in ('root','directories','raw','added','changed','retired'))
    assert data['outputs']==packed['io']['PUT'] and data['output_bytes']==packed['io']['tx']
    assert data['io']==counts(data['stats']) and not data['io']['PUT']
    assert all(0<x['peak_handles']<=32 and 0<x['bytes']<=256<<20 for x in [big,real['staging']])
    return dict(io=data['io'],large=big,real=real['staging'],rss=test['rss'],build=sec(data['ns']),
                group=sec(test['group']),confirmed=sec(test['confirmed']))

def verification(data):
    rows=data['rows']
    assert len(rows)==10 and [(r['seq'],r['packed']) for r in rows]==[(i,b) for i in range(1,6) for b in [False,True]]
    out=[]
    for i in range(0,len(rows),2):
        x=rows[i]['data']
        assert rows[i+1]['data']==x
        assert x['tested']==x['groups']*x['features'] and not x['false_negative'] and not x['wrong']
        assert all(0<=a<=b<=x['parts'] and c>0 for a,b,c in x['histogram'])
        assert sum(c for a,b,c in x['histogram'])==x['features']
        assert sum(c for a,b,c in x['histogram'] if a)==x['present']==21304
        assert sum(c for a,b,c in x['histogram'] if a==x['parts'])==x['all']
        assert sum((b-a)*c for a,b,c in x['histogram'])==x['extra']
        assert sum(c for a,b,c in x['histogram'] if b>a)==x['over']
        assert max(b-a for a,b,c in x['histogram'])==x['extra_max']
        out.append({k:v for k,v in x.items() if k!='histogram'})
    return dict(rows=out,tested=sum(r['data']['tested'] for r in rows),
                io=add(*(r['io'] for r in rows),*(r['iceberg'] for r in rows if 'iceberg' in r)))

def scale(data):
    n=data['n']
    count=data['total']
    assert (count,n) in ((65536,32),(1953125,512)) and data['remote']
    assert data['metrics']['added']==count and data['groups']==data['metrics']['rebuilt']==4*count
    assert data['writer']==counts(data['stats']) and data['metrics']['fallback']==0
    assert len(data['rows'])==5
    network=[data['writer']]
    samples=[]
    for r,(key,touched,hits) in zip(data['rows'],[(-3,1,n),(-2,8,n),(-1,n,n),(1,1,1),(-4,0,0)],strict=True):
        assert r['key']==key and r['io']==counts(r['stats'])
        assert r['rejected']==(key==-1 and count>65536)
        network.append(r['io'])
        sample=dict(key=key,parts=touched,matches=hits,cold=ms(r['ns']),io=r['io'],rejected=r['rejected'])
        if r['rejected']:
            assert not r['stats'].get('directory')
        else:
            assert r['matches']==hits and r['parts']==touched
            assert r['limit']<=512 and r['size']<=32<<20
            assert r['pages']['peak']<=4<<20 and r['directories']['peak']<=16_000_000
            sample.update(warm=timings(r['warm']),warm_io=r['warm_io'],directory=r['stats'].get('directory',{}).get('rx',0))
            network.append(r['warm_io'])
        samples.append(sample)
    return dict(files=count,n=n,groups=4*count,io=add(*network),writer=data['writer'],rows=samples,
                root=data['metrics']['root'],raw=data['metrics']['raw'],directories=data['metrics']['directories'],
                seconds=sec(data['build']),rss=data['rss'])

def replays(data,ice,builds):
    rows=data['rows']
    assert len(rows)==36
    io=[data['setup']]
    for r in rows:
        i=r['seq']-1
        assert r['published']==r['discover']+r['build'] and r['visible']==r['published']+r['lookup']
        assert counts(r['stats'])==r['io'] and not r['io']['PUT'] and not r['reader']['PUT']
        get=r['stats']['dictionary']
        assert get['GET']-get['retries']==ice['jobs'][i-1]['groups']
        reference=builds[r['mode']][i]['io']
        assert r['output_bytes']==reference['tx'] and r['outputs']==reference['PUT']
        io.extend([r['io'],r['reader']])
    sets={}
    for bucket in ('small','large'):
        subset=[r for r in rows if (r['seq']==5)==(bucket=='large')]
        assert len(subset)==18
        perms=set()
        for i in range(6):
            sample=[r for r in subset if r['lap']==i]
            assert len({r['seq'] for r in sample})==1
            perms.add(tuple(r['mode'] for r in sample))
        assert perms==set(permutations(('flat','parts','packed')))
        def by(mode):return sorted((r for r in subset if r['mode']==mode),key=lambda x:x['lap'])
        s=sets[bucket]={}
        for mode in ['flat','parts','packed']:
            sample=by(mode)
            times={k:timings([x[k] for x in sample]) for k in ['discover','published','lookup','visible']}
            # Average per request within each replay. These calls overlap.
            times['dictionary']=timings([x['stats']['dictionary']['ns']/x['stats']['dictionary']['GET']
                                         for x in sample])
            s[mode]=dict(**times,vsFlat=delta([x['visible'] for x in by('flat')],[x['visible'] for x in sample]),
                         vsParts=delta([x['visible'] for x in by('parts')],[x['visible'] for x in sample]))
    return dict(n=len(rows),io=add(*io),**sets)

FILES={'first':'build32','packed':'pack32','reads':'reads32','combined':'combined32',
       'sql':'sql32','packedSQL':'packedSQL32','verify':'verify32','replay':'replay32',
       'pending':'pending32','traffic':'traffic32','slots':'slots32','mixed':'mixed32',
       'edge':'scale-edge','large':'scale-large','locality':'locality32','adaptive':'adaptive32',
       'bootstrap':'bootstrap32','wait':'wait32'}

def compute(data,complete=True):
    ice=read(RESULT/'iceberg.json',{})['summary']
    flat=read(RESULT/'capacity.json',{})['summary']['builds']
    if complete:assert set(data)==set(FILES)|{'local','repeat'}
    out={}
    for k in ['local','repeat']:
        if k in data:out[k]=control(data[k])
    for k in ('first','packed'):
        if k in data:out[k]=writer(data[k],ice)
    for k in ('reads','combined'):
        if k in data:out[k]=read_comparison(data[k],k=='combined')
    for k in ('sql','packedSQL'):
        if k in data:out[k]=sql_results(data[k],ice,k=='packedSQL',partial=not complete)
    if 'verify' in data:out['verify']=verification(data['verify'])
    if 'pending' in data:out['pending']=pending(data['pending'],out['sql'],out['verify'])
    if 'wait' in data:
        out['wait']=wait_for_index(data['wait'],out['packed']['rows'][-1],out['packedSQL'],out['pending'])
    if 'traffic' in data:out['traffic']=traffic(data['traffic'],out['packed']['rows'][-1])
    if 'slots' in data:out['slots']=cache_slots(data['slots'])
    if 'mixed' in data:out['mixed']=cache_slots(data['mixed'],mixed=True)
    if 'adaptive' in data:out['adaptive']=cache_slots(data['adaptive'],adaptive=True)
    if 'locality' in data:out['locality']=locality(data['locality'],out['sql'])
    if 'bootstrap' in data:out['bootstrap']=bootstrap(data['bootstrap'],out['packed']['rows'][0])
    if 'replay' in data:
        out['replay']=replays(data['replay'],ice,dict(parts=out['first']['rows'],packed=out['packed']['rows'],flat=flat))
    for k in ('edge','large'):
        if k in data:out[k]=scale(data[k])
    for k in ('reads','combined'):
        if k not in out:continue
        for name,case in out[k]['cases'].items():
            assert case['flat']['root']==flat[-1]['root']
            assert case['parts']['root']==out['first']['rows'][-1]['root']
            if k=='combined':assert case['packed']['root']==out['packed']['rows'][-1]['root']
    if 'sql' in out and 'packedSQL' in out:
        for label,results in out['packedSQL']['cases'].items():
            for mode,r in results.items():
                assert all(r[k]==out['sql']['cases'][label][mode][k] for k in ('gets','volume','groups'))
    out['io']=add(*(row['io'] for row in out.values() if 'io' in row))
    out['cost']=dollars(out['io'])
    out['complete']=complete
    return out

def local(folder):return {k:read(folder/(k+'.json'),{}) for k in ['plans','move','slots','comparison']}

def collect(complete=False):
    data={}
    for k,stem in FILES.items():
        path=HOME/(stem+'.json')
        if not path.exists() and not complete and k in ('sql','packedSQL'):
            path=HOME/(stem+'.partial.json')
        if path.exists():data[k]=read(path,{})
    for k in ('local','repeat'):
        p=HOME/(k+'.private')
        if p.exists():data[k]=local(WORK/'guard'/p.read_text().strip())
    return data

def audit():
    payload=(RESULT/'partitions.json').read_bytes()
    saved=json.loads(payload)
    blob=ARCHIVE.read_bytes()
    assert sha256(blob).hexdigest()==saved['sha256']
    data=json.loads(gzip.decompress(blob))
    out=compute(data)
    assert out==saved['summary']
    return out

def main():
    p=argparse.ArgumentParser()
    src=p.add_mutually_exclusive_group()
    src.add_argument('--final',action='store_true')
    src.add_argument('--archive',action='store_true')
    p.add_argument('--control',type=str,help='local directory name under .build/census/guard/')
    p.add_argument('--repeat',action='store_true')
    args=p.parse_args()
    if args.control:
        if not args.control.startswith('read-check-') or '/' in args.control:raise ValueError('bad control')
        control(local(WORK/'guard'/args.control))
        path=HOME/('repeat.private' if args.repeat else 'local.private')
        if not path.exists():path.write_text(args.control)
        elif path.read_text()!=args.control:raise ValueError('control already selected')
    if args.archive:out=audit()
    else:
        data=collect(args.final)
        out=compute(data,args.final)
        if args.final:
            if not all(out[k]['gate']['passed'] for k in ('local','repeat')):
                raise SystemExit('investigate local control slowdown before archiving')
            raw=json.dumps(data,separators=(',',':'),allow_nan=False)
            if any(s in raw for s in ('/Users/','s3://','iceberg-a1/','http://','https://','.parquet')):
                raise ValueError('trace contains storage locations')
            blob=gzip.compress(raw.encode(),mtime=0)
            if ARCHIVE.exists() or (RESULT/'partitions.json').exists():raise FileExistsError(ARCHIVE)
            ARCHIVE.write_bytes(blob)
            record('partitions',dict(sha256=sha256(blob).hexdigest(),summary=out))
            assert audit()==out
        report('partitions',out)
    print('Verified',list(out),out['io'],'estimated request cost',out['cost'])
    for k in ('local','repeat'):
        if k in out:print(k,'SQL',out[k]['answers'],'gate passed',out[k]['gate']['passed'])
    for k in ('sql','packedSQL'):
        if k in out:
            print(k,out[k]['answers'],'answers and',out[k]['warm_gets'],'warm index requests')
            flags=[r for r in out[k]['comparisons'] if r['investigate']]
            if flags:print('Investigate paired remote times',flags)
    if (args.final or args.archive) and not all(out[k]['gate']['passed'] for k in ('local','repeat')):
        raise SystemExit('investigate local control slowdown')

if __name__=='__main__':main()
