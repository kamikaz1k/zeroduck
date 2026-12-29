"""Offline verification of paired SQL readings over a shared R2 connection."""
from collections import Counter
from itertools import permutations
from statistics import median
import argparse,json
from common import WORK,RESULT,manifest,record,read,report
from guard_audit import ms,timings
from ice_audit import counts
from planning import payload
from guest import bits

def paired(pairs,metric):
    a=[metric(x) for x,_ in pairs]
    b=[metric(y) for _,y in pairs]
    assert len(a)==len(b) and min(a)>0 and min(b)>0
    return dict(idle=timings(a),busy=timings(b),change=ms(median(y-x for x,y in zip(a,b))),
                shift=round(100*median(y/x-1 for x,y in zip(a,b)),3),
                slower=sum(y>x for x,y in zip(a,b)))

def describe(fully,all_pairs):
    queries={}
    for k in ['short','low','rare','new','resident','paged','all']:
        def match(q):
            if k=='all':return True
            if k=='low':return q['key']==k
            return q['key']!='low' and k in ('short',q['mode'],q['key'])
        subset=[p for p in (all_pairs if k=='all' else fully) if match(p[0])]
        assert subset
        detail={engine:paired(subset,lambda r:r['answer'][engine]) for engine in 'ZD'}
        for metric in ('lookup','prepare','fetch'):detail[metric]=paired(subset,lambda r:r[metric])
        queries[k]=detail
    return queries

def audit(data,priority=False,samples=None):
    table=manifest()
    targets={k:payload(table,bits(table['expected'][k])) for k in ['rare','new','low']}
    assert data['fan']==10 and not any(data['warm'].values())
    assert data['cache']['peak']<=4<<20 and data['cache']['high']<=64
    blocks=data['blocks']
    other='priority' if priority else 'write'
    assert len(blocks)==6 and {tuple(b['order']) for b in blocks}==set(permutations(('read',other,'both')))
    fully=[];all_pairs=[];writers=[]
    guarded=[];normal=[];caps=[]
    io=[dict(setup=data['setup'])]
    def query(r):
        ref=targets[r['key']]
        assert r['mode'] in ('resident','paged') and r['epoch'] in (1,2)
        assert r['volume']==ref['bytes'] and r['groups']==ref['groups'] and r['gets']==ref['gets']
        assert r['end']-r['start']>=r['total']>max(r['answer'].values())
        assert set(r['answer'])==set(r['sql'])=={'D','Z'}
        assert min(r['answer'].values())>=r['prepare']>=r['lookup']+r['fetch']
        # Each engine pays the complete shared preparation interval and
        # exactly one SQL call. The enclosing batch contains both calls.
        assert all(0<r['sql'][e]<=r['answer'][e]-r['prepare'] for e in 'ZD')
        assert sum(r['answer'].values())-r['prepare']<=r['total']
        assert not r['io']['HEAD'] and not r['io']['failed']
        assert r['io']['GET']-r['io']['retries']==r['gets'] and r['io']['rx']>=r['volume']
        if not r['io']['retries']:assert r['io']['rx']==r['volume']
        io.append(dict(query=r['io']))
    assert len(data['primed'])==2
    for r in data['primed']:query(r)
    for lap,block in enumerate(blocks):
        assert block['lap']==lap
        trial=block['arms']
        idle=trial['read']['queries']
        busy=trial['both']['queries']
        assert trial['read']['work'] is None
        if priority:
            policy=trial[other]['admission']
            assert not any(policy[k] for k in ['active','waiting','readers'])
            assert 0<policy['busy_peak']<=policy['during']==2
            assert policy['busy_requests']>0 and policy['blocked']>0 and policy['peak']>2
            assert policy['started']==1484+45+6
            caps.append(policy)
            protected=trial[other]['queries']
            assert len(protected)==17
        else:assert not trial[other]['queries']
        assert len(idle)==len(busy)==17
        assert idle[4]['key']=='low' and idle[4]['mode']==('paged' if lap%2 else 'resident')
        assert Counter((r['key'],r['mode'],r['epoch']) for r in idle if r['key']!='low')=={
            (key,mode,e):2 for key in ('rare','new') for mode in ('resident','paged') for e in (1,2)}
        work=trial['both']['work']
        second=trial[other]['work']
        writers.append((work,second) if priority else (second,work))
        for h in writers[-1]:
            assert h['ns']==h['end']-h['start']>0 and h['groups']==1439
            assert h['io']['GET']>=1484 and h['io']['HEAD']>=51 and h['io']['rx']>=92911371
            assert h['io']['GET']+h['io']['HEAD']-h['io']['retries']==1484+51
            assert not h['io']['failed']
            if not h['io']['retries']:assert h['io']['rx']==92911371
            io.append(dict(update=h['io']))
        for i,(a,b) in enumerate(zip(idle,busy,strict=True)):
            for row in [a,b]:query(row)
            assert all(a[k]==b[k] for k in ('key','mode','epoch','gets','volume','groups'))
            assert b['start']>=work['start']
            if priority:
                c=protected[i]
                query(c)
                assert all(a[k]==c[k] for k in ('key','mode','epoch','gets','volume','groups'))
                assert c['start']>=second['start']
                all_pairs.append((b,c))
                if b['end']<=work['end'] and c['end']<=second['end']:
                    fully.append((b,c))
                    guarded.append((a,c))
                    normal.append((a,b))
                    if samples is not None:samples['triples'].append((a,b,c))
            else:
                all_pairs.append((a,b))
                if b['end']<=work['end']:fully.append((a,b))
        for timeline in ([idle,busy,protected] if priority else [idle,busy]):
            assert all(x['end']<=y['start'] for x,y in zip(timeline,timeline[1:]))
    result=dict(fan=data['fan'],pairs=len(all_pairs),complete=len(fully),answers=(6 if priority else 4)*len(all_pairs)+4,
                writer=paired(writers,lambda r:r['ns']),io=counts(*io),cache=data['cache'],
                queries=describe(fully,all_pairs))
    assert result['io']['PUT']==0
    if priority:
        result.update(normal=describe(normal,normal),guarded=describe(guarded,guarded),caps=caps)
        if samples is not None:samples['writers'].extend(writers)
    return result

def saved():
    """Rebuild each result. Only combine matched samples, never averages of medians."""
    out={}
    samples=dict(triples=[],writers=[])
    orders=[]
    for key in ('shared10','priority','priorityRepeat'):
        path=RESULT/(key+'.json')
        if not path.exists():continue
        item=read(path,{})
        trace=item['trace']
        out[key]=audit(trace,key!='shared10',samples)
        assert out[key]==item['summary'],key
        if key!='shared10':orders.append([b['order'] for b in trace['blocks']])
    if 'priorityRepeat' not in out:return out
    assert len(orders)==2 and orders[0]!=orders[1]
    trials=out['priority'],out['priorityRepeat']
    matches=samples['triples']
    writers=samples['writers']
    assert len(matches)==sum(r['complete'] for r in trials)
    assert len(writers)==12
    def compare(i,j):
        pairs=[(t[i],t[j]) for t in matches]
        return {k:v for k,v in describe(pairs,pairs).items() if k in ('short','low')}
    out['priorityCombined']=dict(
        pairs=sum(r['pairs'] for r in trials),complete=len(matches),answers=sum(r['answers'] for r in trials),
        normal=compare(0,1),guarded=compare(0,2),queries=compare(1,2),writer=paired(writers,lambda w:w['ns']),
        during=trials[0]['caps'][0]['during'],io=counts(dict(enumerate(r['io'] for r in trials))),
        readTraffic=[counts(dict(enumerate(t[i]['io'] for t in matches))) for i in range(3)],
        writeTraffic=[counts(dict(enumerate(p[i]['io'] for p in writers))) for i in range(2)])
    return out

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--priority',action='store_true')
    parser.add_argument('--repeat',action='store_true')
    parser.add_argument('--archive',action='store_true',help='check all saved comparisons without a network or VM')
    parser.add_argument('--save',action='store_true')
    args=parser.parse_args()
    if args.archive:
        if args.save or args.priority or args.repeat:parser.error('--archive always verifies all saved controls')
        checked=saved()
        if not {'shared10','priority','priorityRepeat'}<=checked.keys():
            raise SystemExit('missing archived shared-link trial')
        for key in ('shared10','priority','priorityRepeat'):
            print(key,checked[key]['answers'],'answers verified')
        print('Combined changes vs unthrottled and idle for 1–2 matches')
        for e in 'ZD':
            print(e,[(k,checked['priorityCombined'][k]['short'][e]['shift']) for k in ['queries','guarded']])
        raise SystemExit()
    if args.repeat and not args.priority:parser.error('--repeat requires --priority')
    key='priorityRepeat' if args.repeat else 'priority' if args.priority else 'shared10'
    data=read(WORK/'guard'/(key+'.json'),{})
    result=audit(data,args.priority)
    if args.save:
        body=json.dumps(data,allow_nan=False)
        if any(w in body for w in ('s3://','/Users/','iceberg-a1/','http://','https://')):
            raise ValueError('trace includes private locations')
        record(key,dict(summary=result,trace=data))
        report(key,result)
    print('SQL answers',result['answers'],'fully concurrent',result['complete'],'of',result['pairs'],result['io'])
    print('Writer',result['writer'])
    for name,row in result['queries'].items():
        print(name,[(e,row[e]['idle']['n'],row[e]['idle']['median'],row[e]['busy']['median'],row[e]['shift'])
                   for e in ['Z','D','fetch']])
