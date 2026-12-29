"""Interleave the two remote rebuilds to check for changes in network speed."""
from time import perf_counter_ns as clock
from statistics import median
import secrets
from common import SHARED,RESULT,manifest,step,report,record,now
from guest import server
from storage import remote,FAN,check_head
from pipeline import stage,check_vectors
from remote import Transport,sources

def order(layout):
    first=layout['jobs']['bulk']['first']
    width=len(layout['files'])-first
    pairs=[(first+(2*j+1)*width//16,j%2) for j in range(8)]
    assert len(set(i for i,_ in pairs))==8
    return pairs+[(i,1-reverse) for i,reverse in pairs[::-1]]

def audit(l,d):
    assert d['route']=='r2' and d['workers']==FAN
    m=d['metadata']
    assert m['heads']==8 and m['gets']-m['retry']==16 and m['responses']=={'R2':16}
    times=[[],[]]
    costs=[0,0]
    counts=[0,0]
    wins=0
    ratios=[]
    checks=0
    for (i,reverse),pair in zip(order(l),d['pairs'],strict=True):
        f=l['files'][i]
        for which,trial in zip((reverse,1-reverse),pair,strict=True):
            assert trial['id']==i and trial['dictionary']==bool(which)
            tr=trial['transfer']
            assert tr['gets']-tr['retry']==f['groups']
            assert 0<=tr['start']<tr['end']<=trial['elapsed']
            assert trial['guest']>0 and trial['index_bytes']==f['index_bytes']
            assert tr.get('dict_pages',0)==f['groups']*which
            if not which:
                assert tr['bytes']-tr['failed_bytes']==sum(g['feature_bytes'] for g in
                    l['groups'][f['first']:f['first']+f['groups']])
            costs[which]+=tr['bytes']
            counts[which]+=tr['gets']
            times[which].append(trial['elapsed'])
            checks+=f['groups']
        ratio=times[0][-1]/times[1][-1]
        ratios.append(ratio)
        wins+=int(ratio>1)
    return dict(pairs=len(ratios),wins=wins,checks=checks,bytes=costs,gets=counts,
                median_ms=[round(median(ts)/1e6,3) for ts in times],ratio=round(median(ratios),3),
                summed=round(sum(times[0])/sum(times[1]),3),min=round(min(ratios),3),max=round(max(ratios),3))

def inputs(l):
    first=l['jobs']['bulk']['first']
    units=sorted({i for i,_ in order(l)})
    step('Verifying paired remote inputs')
    src,parts=sources(l,[],first,True)
    lookup={}
    for i in units:
        f=l['files'][i]
        lookup[i]=[parts[i,g['lo'],g['lo']+g['feature_bytes']] for g in l['groups'][f['first']:f['first']+f['groups']]]
    return src,parts,lookup

def admit(store,parts,lookup):
    store.dictionaries=parts
    ep=store.private
    for i in lookup:
        o=store.sources[i]
        tag=check_head(ep,o.key,o.sha,o.size)
        assert tag
        ep.etags[o.key]=tag
    setup=store.admit(list(lookup),None)
    setup['heads']=len(lookup)
    return setup

def run():
    if (RESULT/'paired.json').exists():raise FileExistsError('paired')
    l=manifest()
    schedule=order(l)
    src,parts,lookup=inputs(l)
    rows=[]
    with server(l) as reader,remote() as (ep,*_),Transport(src,'r2',FAN,ep) as store:
        reader.begin_stream()
        setup=admit(store,parts,lookup)
        for j,(i,rev) in enumerate(schedule):
            step(f'Paired key reads · {j+1} of {len(schedule)} · file {i}')
            pair=[]
            f=l['files'][i]
            for flag in (rev,1-rev):
                reader.pin(0)
                attempt=secrets.randbelow(2**32-1)+1
                folder=SHARED/'project'/f'q{attempt}'
                folder.mkdir(parents=True,exist_ok=False)
                target=folder/f['name']
                try:
                    start=clock()
                    transfer=stage(store,lookup,i,target,start,bool(flag))
                    raw,guest=reader.create(i,attempt)
                    check_vectors(raw,i,f,l)
                    elapsed=clock()-start
                    pair.append(dict(id=i,dictionary=bool(flag),transfer=transfer,
                                     elapsed=elapsed,guest=guest,index_bytes=len(raw)))
                finally:
                    target.unlink(missing_ok=True)
                    folder.rmdir()
            rows.append(pair)
    data=dict(route='r2',workers=FAN,metadata=setup,pairs=rows,finished=now())
    data['summary']=audit(l,data)
    record('paired',data)
    report('paired',data['summary'])
    print(data['summary'],flush=True)
    step('')

if __name__=='__main__':run()
