"""Network-free checks of the capacity and read-latency traces."""
import argparse,gzip,json,hashlib,math
from statistics import median
from collections import Counter
from common import WORK,RESULT,manifest,read,report,record
from ice_audit import counts

HOME=WORK/'guard'
SHORT=('rare','new','low')

def ms(ns):return round(ns/1e6,4)
def p95(seq):return sorted(seq)[math.ceil(len(seq)*.95)-1]
def timings(seq):
    return dict(n=len(seq),median=ms(median(seq)),p95=ms(p95(seq)))

def pairs(rows,get):
    assert rows and len(rows)%2==0
    before=[];after=[];delta=[]
    for a,b in zip(rows[::2],rows[1::2],strict=True):
        if b['mode']=='before':a,b=b,a
        assert (a['mode'],b['mode'])==('before','guarded')
        assert all(a[k]==b[k] for k in ['key','block','groups','volume','gets'])
        old=get(a)
        new=get(b)
        assert min(old,new)>0
        before.append(old);after.append(new)
        delta.append((new-old)/old)
    return dict(n=len(before),before=timings(before),after=timings(after),
        shift=round(100*median(delta),3),change=ms(median(b-a for a,b in zip(before,after))),
        faster=sum(d<0 for d in delta))

def compare(data):
    raw=data['probes']
    sql=data['sql']
    out=dict(probes={},sql={},rounds=data['rounds'],sqlRounds=data['sql_rounds'])
    assert len(raw)==2*6*2*data['rounds']
    assert len(sql)==3*2*data['sql_rounds']
    for i in [1,5]:
        subset=[r for r in raw if r['seq']==i]
        assert len(subset)==12*data['rounds']
        out['probes'][str(i)]={k:pairs(subset,lambda x:x[k]) for k in ('plan','lookup')}
    for name in (*SHORT,'all'):
        group=[r for r in sql if r['key']==name or name=='all']
        assert len(group)==2*data['sql_rounds']*(3 if name=='all' else 1)
        assert all(set(r['sql'])=={'D','Z'} and min(r['sql'].values())>0 for r in group)
        row=dict(combined=pairs(group,lambda r:r['total']),fetch=pairs(group,lambda r:r['fetch']))
        if 'answer' in group[0]:
            for e in 'DZ':row[e]=pairs(group,lambda r:r['answer'][e])
        out['sql'][name]=row
    return out

def baseline(data,ice):
    for r in data['probes']:
        assert r['lookup']<=r['plan'] and r['volume']>0 and r['gets']>0
        if r['key']=='low':
            point=next(p for p in ice['sql']['points'] if p['seq']==r['seq'] and p['coverage']=='current')
            assert r['volume']==point['volume'] and r['gets']==point['gets']
    assert len(data['probes'])==384 and len(data['sql'])==15
    return [dict(seq=s,**timings([r['plan'] for r in data['probes'] if r['seq']==s])) for s in (1,5)]

def build_stats(data,ice):
    out=[]
    for seq,r in enumerate(data['rows'],1):
        assert r['seq']==seq and r['elapsed']>=r['build']>0
        old=ice['initial'] if seq==1 else ice['jobs'][seq-2]
        assert r['files']==old['files']==r['added']+r['unchanged']
        assert r['added']==(old['files'] if seq==1 else old['added'])
        assert r['rebuilt']==old['groups'] and 0<r['peak_uploads']<=3
        assert r['io']==counts(r['stats'])
        d=r['stats']['dictionary']
        assert d['GET']-d['retries']==r['rebuilt']
        assert r['stats']['root']['tx']==r['root'] and r['stats']['postings']['tx']==r['packed']
        assert r['stripes']>=r['reused']+math.ceil(r['rebuilt']/256)
        out.append({k:v for k,v in r.items() if k not in ('stats','build','at','elapsed')})
        out[-1]['seconds']=round(r['elapsed']/1e9,3)
        out[-1]['residentBytes']=(old['io'] if seq==1 else old['writer'])['tx']
    return out

def page_stats(data,ice,builds):
    rows=[]
    for i,r in enumerate(data['rows'],1):
        assert r['seq']==i and r['files']==builds[i-1]['files']
        assert len(r['trials'])==6 and r['metrics']['peak']<=4<<20 and r['metrics']['high']<=64
        assert r['open_io']['rx']==builds[i-1]['root']
        low=r['trials'][0]
        target=next(t for t in ice['sql']['points'] if t['seq']==i and t['coverage']=='current')
        assert low['key']=='low' and low['plan']['bytes']==target['volume']
        assert all(low['plan'][k]==target[k] for k in ('groups','gets','files'))
        assert all(len(t['warm'])==16 and min(t['warm'])>0 and not t['io']['PUT'] for t in r['trials'])
        rows.append(dict(seq=i,packed=r['packed'],root=ms(r['opened']),cold=ms(low['cold']),
            warm=timings(low['warm']),gets=low['io']['GET'],volume=low['io']['rx'],cache=r['metrics']))
    return rows

def planner_stats(data):
    result={}
    assert data['admission']>0
    for c in manifest()['cases']:
        name=c['name']
        rows=[r for r in data['rows'] if r['key']==name]
        assert [r['block'] for r in rows]==list(range(data['rounds']))
        for r in rows:
            if c['count']:
                assert (r['volume'],r['gets'])==(r['after_bytes'],r['after_gets'])
            else:assert not r['after_bytes'] and not r['after_gets']
        diff=[r['guarded']/r['before']-1 for r in rows]
        result[name]=dict(before=timings([r['before'] for r in rows]),
            after=timings([r['guarded'] for r in rows]),shift=round(100*median(diff),3),
            change=ms(median(r['guarded']-r['before'] for r in rows)))
    return dict(cases=result,admission=ms(data['admission']))

def wire_stats(data,ice):
    rows=data['rows']
    assert len(rows)==40 and data['cache']['peak']<=4<<20
    assert all(not x['io']['PUT'] for x in data['opens'].values())
    controls={q['coverage']:q for q in ice['sql']['points'] if q['seq']==5}
    cases={c['name']:c for c in manifest()['cases']}
    for r in rows:
        assert r['io']['GET']-r['io']['retries']==r['gets'] and r['io']['rx']>=r['volume']
        if not r['first']:assert not any(r['index'].values())
        assert r['mode'] in ('scan','resident','paged')
        assert r['first']==(r['mode']=='paged' and r['trial']==0)
        assert set(r['answer'])==set(r['sql'])=={'Z','D'}
        assert r['prepare']>=r['lookup']+r['fetch']
        assert all(r['prepare']<t<=r['total'] for t in r['answer'].values())
        if r['key']=='low':
            target=controls['scan' if r['mode']=='scan' else 'current']
            assert all(r[k]==target[k] for k in ('groups','gets','volume'))
    def summarize(group):
        r=group[0]
        assert all(all(x[k]==r[k] for x in group) for k in ('gets','volume','groups'))
        out={k:r[k] for k in ('mode','gets','groups','volume')}
        for k in ('lookup','fetch','prepare'):out[k]=timings([x[k] for x in group])
        for e in 'ZD':
            out[e]=timings([x['answer'][e] for x in group])
            out['sql'+e]=timings([x['sql'][e] for x in group])
        out['io']=counts(*[dict(data=x['io'],index=x['index']) for x in group])
        out['index']=counts(*[dict(index=x['index']) for x in group])
        return out
    assert rows[0]['mode']=='scan' and rows[0]['key']=='low'
    result=dict(scan=summarize(rows[:1]),opens=data['opens'],metadata=data['metadata'],cases={},setup=data['setup'])
    for name in SHORT:
        result['cases'][name]=g={}
        for mode in ('resident','paged','first'):
            selected=[r for r in rows if r['key']==name and ('first' if r['first'] else r['mode'])==mode]
            assert [r['trial'] for r in selected]==([0] if mode=='first' else list(range(1,7)))
            g[mode]=summarize(selected)
        assert all(len({x[k] for x in g.values()})==1 for k in ('volume','groups','gets'))
    lazy=[]
    assert len(data['lazy'])==6
    for r in data['lazy']:
        c=cases[r['key']]
        if not c['count']:
            assert not r['stats'] and r['expected']==[0,None] and not r['sql'] and r['volume']==0
        else:
            target=result['cases'][r['key']]['resident']
            assert all(r[k]==target[k] for k in ('volume','groups','gets'))
            assert r['expected']==[c['count'],c['total']] and len(r['sql'])==2
            assert r['stats']['file_head']['HEAD']==r['files']
        lazy.append(dict(key=r['key'],mode=r['mode'],io=counts(r['stats']),index=r['index'],
            files=r['files'],volume=r['volume'],gets=r['gets'],ms=ms(r['elapsed'])))
    r=data['waiting']
    assert r['files']==1 and r['groups']>1 and len(r['sql'])==2
    assert r['expected']==[cases['rare']['count'],cases['rare']['total']]
    result['waiting']=dict(files=1,groups=r['groups'],volume=r['volume'],io=counts(r['stats']))
    result['lazy']=lazy
    result['io']=counts(*[dict(open=o['io']) for o in data['opens'].values()],
        *[dict(query=r['io'],index=r['index']) for r in rows],
        *[dict(query=r['io'],index=r['index']) for r in lazy],
        dict(metadata=data['metadata'],setup=data['setup']),r['stats'])
    return result

def queue_stats(data,ice,builds):
    assert data['metrics']==dict(peak=2,published=2,coalesced=2,failed=0,running=0,pending=0)
    assert not any(data['during'].values()) and data['busy'] and len(data['idle'])==48
    assert [s['seq'] for s in data['tickets']]==[2,3,4,5]
    assert [bool(s['process']) for s in data['tickets']]==[True,False,False,True]
    assert data['offer']<data['tickets'][0]['wait']<data['elapsed']
    stages=data['stages']
    assert [(s['seq'],s['hops']) for s in stages]==[(2,1),(5,3)]
    for r in stages:
        ref=builds[r['seq']-1]
        assert r['io']==counts(r['stats'])
        assert all(r[k]==ref[k] for k in ('added','unchanged','files','rebuilt','packed','reused'))
        assert r['stats']['dictionary']['GET']-r['stats']['dictionary']['retries']==r['rebuilt']
    fresh=next(q for q in ice['sql']['points'] if q['seq']==5 and q['coverage']=='current')
    assert data['current']['bytes']==fresh['volume'] and data['current']['gets']==fresh['gets']
    assert data['lagged']['bytes']>=fresh['volume']
    return dict(seconds=round(data['elapsed']/1e9,3),offer=ms(data['offer']),metrics=data['metrics'],
        loaded=timings(data['busy']),idle=timings(data['idle']),tickets=data['tickets'],
        io=counts(*(s['stats'] for s in stages),dict(catalog=data['catalog'])),
        prep=data['prep'],verification=data['verification'],lagged=data['lagged'],current=data['current'],
        groups=sum(s['rebuilt'] for s in stages),original=sum(s['rebuilt'] for s in builds[1:]),
        dictionary=sum(s['stats']['dictionary']['rx'] for s in stages))

def scale_stats(data,routed=False):
    rows=[]
    for r in data['rows']:
        assert r['root']<=16000000 and r['groups']==256*r['blocks']<=1048576
        assert r['usage']['peak']<=4194304 and r['usage']['high']<=64
        test=r['checks'][0]
        reject=test['rejected']
        if reject:
            assert r['kind']=='interleaved' and r['blocks']>512 and test['gets']==test['volume']==0
            assert not r['usage']['loads']
        else:
            assert len(r['checks'])==3
            assert all(len(c['warm'])==24 and min(c['warm'])>0 for c in r['checks'])
            if routed and r['kind']=='interleaved':
                assert r['routes']>0 and 0<test['gets']<r['blocks'] and test['gets']<=512
            else:
                assert not r.get('routes') and test['gets']==(1 if r['kind']=='clustered' else r['blocks'])
        rows.append(dict(files=r['files'],groups=r['groups'],kind=r['kind'],root=r['root'],packed=r['packed'],
            blocks=r['blocks'],routes=r.get('routes',0),seconds=round(r['build']/1e9,4),open=ms(r['open']),first=ms(test['first']),
            rejected=reject,gets=test['gets'],volume=test['volume'],peak=r['usage']['peak'],
            warm=None if reject else timings(test['warm'])))
    cache=[]
    for r in data.get('cache',[]):
        assert len(r['laps'])==3 and all(x['usage']['peak']<=r['size'] for x in r['laps'])
        last=r['laps'][-1]
        cache.append(dict(size=r['size'],peak=last['usage']['peak'],evictions=last['usage']['evictions'],
                          gets=[v['gets'] for v in r['laps']],volume=[v['volume'] for v in r['laps']]))
    return dict(rows=rows,cache=cache)

def load_stats(data):
    assert not any(data['warm'].values()) and data['peak']['peak']<=4<<20
    assert data['prime']['one']['io']==data['prime']['many']['io']
    assert data['update']['rebuilt']==1439 and not data['update']['io']['PUT']
    groups={}
    for p in ['before','during','after']:
        subset=[x for x in data['rows'] if x['phase']==p]
        assert subset and len(subset)%6==0
        for i in range(0,len(subset),6):
            batch=subset[i:i+6]
            assert {r['key'] for r in batch}=={c['name'] for c in manifest()['cases']}
            assert len({tuple(r['order']) for r in batch})==6
            for x in batch:
                assert set(x['order'])==set(x['ns'])=={'resident','one','many'}
        groups[p]={name:timings([x['ns'][name] for x in subset]) for name in ['resident','many','one']}
        groups[p]['change']=round(100*median(x['ns']['one']/x['ns']['many']-1 for x in subset),3)
    return dict(phases=groups,requests=len(data['rows'])*3,period=data['period'],prime=data['prime'],
                warm=data['warm'],update=data['update']['io'],seconds=round(data['update']['ns']/1e9,4),
                prep=data['prep'],peak=data['peak']['peak'])

def proof_stats(data):
    assert data['sha']=='02f08a083e5e2ced57c42ea004ba0880dfd3bff6165450896291527f1d313a63'
    assert data['bytes']==4752 and data['instructions']==164 and data['coverage']==656
    assert data['code']=='verified' and data['syscalls']==['exit','mmap','munmap','read','write']
    assert (data['short_io'],data['truncated'],data['invalid'])==(5,39,13)
    return data

def triplet_stats(data):
    rows=data['rows']
    assert data['rounds']==72 and len(rows)==216
    assert all(0<i<data['rounds'] for i in data['restarts'])
    def describe(part,get):
        old=[];active=[];shifts=[];deltas=[];noise=[]
        for r in part:
            values={p['mode']:get(p) for p in r['runs']}
            assert all(v>0 for v in values.values())
            a,b,v=values['original'],values['control'],values['current']
            old.extend([a,b]);active.append(v)
            # Compare with each repeat. Averaging the two controls before
            # taking a ratio would penalize them on long-tailed timings.
            shifts.extend([v/a-1,v/b-1])
            deltas.extend([v-a,v-b])
            noise.append(b/a-1)
        return dict(before=timings(old),after=timings(active),shift=round(100*median(shifts),3),
                    change=ms(median(deltas)),noise=round(100*median(noise),3),
                    original=round(100*median(shifts[::2]),3),control=round(100*median(shifts[1::2]),3),
                    wins=sum(s<0 for s in shifts),n=len(part),pairs=len(shifts))
    for block in range(72):
        triple=rows[3*block:3*block+3]
        assert {row['key'] for row in triple}==set(SHORT)
        for row in triple:
            runs=row['runs']
            assert len(runs)==3 and {p['mode'] for p in runs}=={'control','current','original'}
            assert row['block']==block and row['order']==1+(block//6)%2
            assert all(len({p[k] for p in runs})==1 for k in ['key','gets','groups','volume'])
            assert all(p['key']==row['key'] and set(p['answer'])==set(p['sql'])=={'D','Z'} for p in runs)
    out={}
    for name in (*SHORT,'all'):
        group=[r for r in rows if name=='all' or r['key']==name]
        order=Counter((r['order'],tuple(x['mode'] for x in r['runs'])) for r in group)
        assert len(order)==12 and len(set(order.values()))==1
        cell={e:describe(group,lambda p:p['answer'][e]) for e in 'ZD'}
        cell['fetch']=describe(group,lambda p:p['fetch'])
        cell['lookup']=describe(group,lambda p:p['lookup'])
        cell['plan']=describe(group,lambda p:p['prepare']-p['fetch']-p['lookup'])
        cell['load']=round(median(x['load'] for x in group),2)
        for e in 'DZ':
            cell['sql'+e]=describe(group,lambda p:p['sql'][e])
        out[name]=cell
    return dict(cases=out,restarts=data['restarts'],rounds=data['rounds'],answers=6*len(rows))

def stage_stats(data,ice):
    out=[]
    for i,r in enumerate(data['rows'],1):
        old=ice['jobs'][i-1]
        assert r['job']==old['job']==i and r['bytes']==old['change']
        assert r['order']==('AB' if i%2 else 'BA')
        p=r['prepare']
        assert r['files']==p['added']==old['added'] and p['unchanged']==old['reused']
        assert r['checked']==p['rebuilt']==old['groups'] and 0<r['scratch']<=256<<20
        assert r['local_dictionary']==old['dictBytes'] and 0<p['peak_uploads']<=3
        assert r['proof']==dict(staged=True,hops=1,rebuilt=0)
        assert r['upload']['tx']==p['packed'] and r['upload']['PUT'] and not r['upload']['rx']
        assert r['bind']['PUT']==1 and r['bind']['GET']>0 and r['bind']['tx']>0
        assert r['read']['GET']>0 and r['read']['PUT']==0
        assert r['verify']['GET']>0 and r['verify']['PUT']==0
        assert r['pre']>=r['rewrite']+r['fold']>0 and r['baseline']>0
        assert 0<r['capture']<r['rewrite'] and r['visible']>=r['post']>0
        out.append(dict(job=i,bytes=r['bytes'],checked=r['checked'],files=r['files'],order=r['order'],
            scratch=r['scratch'],dictionary=r['local_dictionary'],extra=ms(r['pre']-r['baseline']),
            writer=counts(dict(upload=r['upload'],commit=r['bind'])),reader=r['read'],
            **{k:ms(r[k]) for k in ('baseline','rewrite','capture','pre','fold','post','visible')}))
    if 'cache' in data:assert data['cache']['peak']<=4<<20 and data['cache']['high']<=64
    return out

def handoff_stats(data,ice,builds,stage):
    rows=data['rows']
    assert len(rows)==32 and data['cache']['peak']<=4<<20
    result=[]
    for j in range(1,5):
        old=ice['jobs'][j-1]
        exact=builds[j]
        group=[r for r in rows if r['job']==j]
        assert [(r['lap'],r['label']) for r in group]==[(lap,k) for lap,pair in enumerate(('AB','BA','BA','AB')) for k in pair]
        for r in group:
            side=r['label']=='B'
            assert r['proof']==dict(staged=side,hops=1,rebuilt=0 if side else old['groups'])
            assert r['io']==counts(r['stats']) and r['io']['PUT']==r['read']['PUT']==0
            assert r['stats']['root']['HEAD']==1
            assert r['visible']>=r['publish']>0 and r['read']['GET']>0
            # With only one primed ID, all surviving leaves are warm.
            # The stage trial instead touched six keys between changes,
            # evicting some or all surviving leaves from its 4 MiB LRU.
            assert r['read']['GET']-r['read']['retries']==1+math.ceil(old['groups']/256)
            if side:
                assert not {'dictionary','file_head','footer','postings'}&r['stats'].keys()
                assert r['read']['rx']<=stage[j-1]['reader']['rx']
            else:
                assert r['stats']['dictionary']['rx']==old['dictBytes']
                assert r['stats']['dictionary']['GET']-r['stats']['dictionary']['retries']==old['groups']
                assert r['stats']['postings']['HEAD']==exact['io']['PUT']-1
        trial=dict(job=j)
        for mode in 'AB':
            part=[r for r in group if r['label']==mode]
            assert len({r['read']['rx'] for r in part})==1
            trial[mode]=dict(publish=timings([r['publish'] for r in part]),visible=timings([r['visible'] for r in part]),
                read=part[0]['read'],io=counts(*[dict(update=r['io'],read=r['read']) for r in part]))
        result.append(trial)
    return result

def slot_stats(data):
    assert [r['kind'] for r in data]==['fresh','link','move','parent']
    out={}
    for r in data:
        k=r['kind']
        rows=r['rows']
        assert len(rows)==96 and all(type(a) is int and a>0 and type(b) is int and type(c) is bool for a,b,c in rows)
        assert [a for a,b,c in rows]==[1935,1935,4021,2007,4124,4001,65536,2048]*12
        if k!='parent':
            assert all(a==b and c for a,b,c in rows)
            assert r['inodes']==(96 if k=='fresh' else 1)
        out[k]=dict(samples=len(rows),stale=sum(a!=b for a,b,c in rows),
                    wrong=sum(not c for a,b,c in rows),inodes=r['inodes'])
    return out

def read_gate(control,answers):
    tests=[]
    def check(name,row,absolute):
        tests.append(dict(name=name,shift=row['shift'],change=row['change'],floor=absolute,
                          investigate=row['shift']>5 and row['change']>absolute))
    for seq in ('1','5'):check('plan S'+seq,control['probes'][seq]['plan'],.05)
    for name in SHORT:
        for e in 'ZD':check(name+' '+e,answers['cases'][name][e],1)
    return dict(percent=5,tests=tests,passed=not any(r['investigate'] for r in tests))

TRACES=('before','initial','tuned','noise','final','confirm','builds','pages','planner','wire','queue',
        'scale','check','load','triplet','routes','settled','fast','repeat','stage','handoff',
        'bounded','reuse','directory','slots','move','confirmation','bounded_wire')

def compute(data,complete=True):
    if complete and set(data)!=set(TRACES):raise ValueError('missing or unexpected trials: '+str(set(TRACES)^data.keys()))
    ice=read(RESULT/'iceberg.json',{})['summary']
    out=dict(baseline=baseline(data['before'],ice))
    out['passes']={k:compare(data[k]) for k in ['initial','tuned','noise','final','confirm','bounded'] if k in data}
    if 'builds' in data:out['builds']=build_stats(data['builds'],ice)
    if 'pages' in data:out['pages']=page_stats(data['pages'],ice,out['builds'])
    if 'planner' in data:out['planner']=planner_stats(data['planner'])
    if 'wire' in data:out['wire']=wire_stats(data['wire'],ice)
    for tag in ('fast','bounded_wire'):
        if tag not in data:continue
        assert data[tag]['mode']=='single' and (tag=='bounded_wire')==data[tag].get('reuse',False)
        out[tag]=wire_stats(data[tag],ice)
        for name in SHORT:
            a=out['wire']['cases'][name]
            b=out[tag]['cases'][name]
            for mode in a:
                assert all(a[mode][k]==b[mode][k] for k in ['gets','volume','groups'])
                assert a[mode]['index']['rx']==b[mode]['index']['rx']
    if 'queue' in data:out['queue']=queue_stats(data['queue'],ice,out['builds'])
    if 'scale' in data:out['scale']=scale_stats(data['scale'])
    if 'check' in data:out['check']=proof_stats(data['check'])
    if 'load' in data:out['load']=load_stats(data['load'])
    if 'repeat' in data:out['repeat']=load_stats(data['repeat'])
    if 'triplet' in data:out['triplet']=triplet_stats(data['triplet'])
    if 'settled' in data:
        assert data['settled']['cleanup']=='truncate-both'
        out['settled']=triplet_stats(data['settled'])
    if 'reuse' in data:
        assert data['reuse']['cleanup']=='recycle'
        out['reuse']=triplet_stats(data['reuse'])
    if 'directory' in data:
        # Explicitly rejected. Repeated input sizes in the timing workload
        # masked a stale guest stat caught by two independent integration tests.
        assert data['directory']['cleanup']=='directory'
        out['rejectedDirectory']=triplet_stats(data['directory'])
    if 'slots' in data:out['slots']=slot_stats(data['slots'])
    if 'move' in data:
        assert data['move']['cleanup']=='move'
        out['move']=triplet_stats(data['move'])
    if 'routes' in data:out['routes']=scale_stats(data['routes'],True)
    if 'stage' in data:out['stage']=stage_stats(data['stage'],ice)
    if 'handoff' in data:out['handoff']=handoff_stats(data['handoff'],ice,out['builds'],out['stage'])
    if 'settled' in out and 'confirm' in out['passes']:
        out['firstGate']=read_gate(out['passes']['confirm'],out['settled'])
    if 'reuse' in out and 'bounded' in out['passes']:
        out['linkGate']=read_gate(out['passes']['bounded'],out['reuse'])
    if 'move' in out and 'slots' in out and 'bounded' in out['passes']:
        out['gate']=read_gate(out['passes']['bounded'],out['move'])
    if 'confirmation' in data:
        again=data['confirmation']
        assert again['move']['cleanup']=='move' and not again['move']['restarts']
        assert again['plans']['rounds']==160 and again['plans']['sql_rounds']==12
        a=compare(again['plans'])
        b=triplet_stats(again['move'])
        out['confirmation']=dict(slots=slot_stats(again['slots']),plans=a,sql=b,gate=read_gate(a,b))
    if complete:
        assert len(out['builds'])==len(out['pages'])==5
        assert len(out['stage'])==len(out['handoff'])==4
        assert len(out['gate']['tests'])==len(out['confirmation']['gate']['tests'])==8
        assert len(out['scale']['rows'])==7 and len(out['routes']['rows'])==3 and len(out['scale']['cache'])==3
    return out

def audit():
    meta=read(RESULT/'capacity.json',{})
    archive=(RESULT/'capacity.json.gz').read_bytes()
    assert hashlib.sha256(archive).hexdigest()==meta['sha256']
    value=compute(json.loads(gzip.decompress(archive)))
    assert value==meta['summary']
    return value

def collect(final=False):
    data={}
    for k in TRACES:
        src=HOME/(k+'.json')
        if src.exists():data[k]=read(src,None)
        elif not final and k in ('builds','pages','scale','routes','stage') and (HOME/(k+'.partial.json')).exists():
            data[k]=dict(rows=read(HOME/(k+'.partial.json'),[]))
    out=compute(data,final)
    if final:
        body=json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
        if any(v in body for v in (b's3://',b'/Users/',b'iceberg-a1/',b'http://',b'https://')):
            raise ValueError('private trace contains locations')
        z=gzip.compress(body,mtime=0)
        with (RESULT/'capacity.json.gz').open('xb') as f:f.write(z)
        record('capacity',dict(sha256=hashlib.sha256(z).hexdigest(),summary=out))
        assert audit()==out
    report('capacity',out)
    print('Capacity',list(out),list(out['passes']),len(out.get('builds',[])),'builds')
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser()
    source=p.add_mutually_exclusive_group()
    source.add_argument('--final',action='store_true')
    source.add_argument('--archive',action='store_true',help='verify the saved, sanitized results offline')
    p.add_argument('--check-fast',action='store_true',help='exit nonzero on a missing or slow paired control')
    args=p.parse_args()
    if not __debug__:p.error('checks require Python assertions')
    output=audit() if args.archive else collect(args.final)
    if args.check_fast:
        if 'gate' not in output:raise SystemExit('missing paired read timings')
        controls=[output['gate']]
        if 'confirmation' in output:controls.append(output['confirmation']['gate'])
        for i,g in enumerate(controls,1):
            for t in g['tests']:
                print(i,t['name'],f"{t['shift']:+.3f}% {t['change']:+.4f} ms",'investigate' if t['investigate'] else 'ok')
        if not all(g['passed'] for g in controls):raise SystemExit('investigate read performance')
