"""A/B one reader per group versus persistent workers on the same pages."""
from statistics import median
from time import perf_counter_ns as clock
import secrets
import closed,paired
from common import SHARED,RESULT,manifest,step,report,record,now
from guest import server
from storage import remote,FAN
from pipeline import stage,check_vectors
from remote import Transport

def pairs(l,workers,store=None,lookup=None):
    rows=[]
    for k,(i,reverse) in enumerate(paired.order(l)):
        step(f'Checking worker reuse · {"R2" if store else "local file"} · pair {k+1} of 16')
        pair=[]
        f=l['files'][i]
        for flag in (reverse,1-reverse):
            use=bool(flag)
            r=workers[flag]
            r.pin(0)
            num=secrets.randbelow(2**32-1)+1
            folder=SHARED/'project'/f'q{num}'
            folder.mkdir(parents=True,exist_ok=False)
            path=folder/f['name']
            try:
                begin=clock()
                if store:
                    meta=stage(store,lookup,i,path,begin,True,use)
                else:
                    meta=closed.stage(l,i,path,begin,use)
                assert meta.get('dict_pages')==f['groups']
                raw,t=r.create(i,num,stream=use)
                check_vectors(raw,i,f,l)
                elapsed=clock()-begin
                pair.append(dict(id=i,stream=use,transfer=meta,elapsed=elapsed,guest=t,bytes=len(raw)))
            finally:
                path.unlink(missing_ok=True)
                folder.rmdir()
        rows.append(pair)
    return rows

def audit(l,d):
    setup=d['setup']
    assert d['workers']==FAN and setup['heads']==8 and setup['gets']-setup['retry']==16
    assert setup['responses']=={'R2':16}
    out={}
    for mode in ['local','r2']:
        ratios=[];guest=[];body=0;gets=0;retry=0
        slow=[];fast=[]
        for (i,reverse),pair in zip(paired.order(l),d[mode],strict=True):
            f=l['files'][i]
            for flag,row in zip((reverse,1-reverse),pair,strict=True):
                assert row['id']==i and row['stream']==bool(flag)
                assert row['bytes']==f['index_bytes'] and 0<row['guest']<=row['elapsed']
                t=row['transfer']
                assert 0<t['start']<t['end']<row['elapsed'] and t['dict_pages']==f['groups']
                if mode=='local':
                    closed.check(f,t,bool(flag))
                    body+=t['source']
                else:
                    assert t['gets']-t['retry']==f['groups']
                    old=d['local'][len(ratios)][int(flag)^reverse]
                    assert t['bytes']-t['failed_bytes']==old['transfer']['dict_bytes']
                    body+=t['bytes'];gets+=t['gets'];retry+=t['retry']
            a,b=pair[reverse],pair[1-reverse]
            ratios.append(a['elapsed']/b['elapsed'])
            guest.append(a['guest']/b['guest'])
            slow.append(a['elapsed'])
            fast.append(b['elapsed'])
        out[mode]=dict(n=len(ratios),wins=sum(v>1 for v in ratios),
            median=round(median(ratios),3),summed=round(sum(slow)/sum(fast),3),
            guest=round(median(guest),3),old_ms=round(median(slow)/1e6,3),new_ms=round(median(fast)/1e6,3),
            low=round(min(ratios),3),high=round(max(ratios),3),bytes=body,gets=gets,retries=retry)
    return out

def run():
    if (RESULT/'stream-pairs.json').exists():raise FileExistsError('stream-pairs')
    l=manifest()
    with server(l) as a,server(l) as b:
        a.begin_stream()
        b.begin_stream(compressed=True)
        local=pairs(l,(a,b))
        sources,parts,lookup=paired.inputs(l)
        with remote() as (ep,*_),Transport(sources,'r2',FAN,ep) as store:
            setup=paired.admit(store,parts,lookup)
            wire=pairs(l,(a,b),store,lookup)
    d=dict(setup=setup,local=local,r2=wire,workers=FAN,finished=now())
    d['summary']=audit(l,d)
    record('stream-pairs',d)
    report('streamPairs',d['summary'])
    print(d['summary'])
    step('')

if __name__=='__main__':run()
