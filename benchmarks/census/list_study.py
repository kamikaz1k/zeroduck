"""Repack only existing index objects and replay synthetic scale queries on R2.

Every object produced is a content-addressed study blob. The original
synthetic root is immutable and no synthetic table enters the live catalog.
"""
from contextlib import ExitStack
from dataclasses import replace
from statistics import median
from pathlib import Path
import argparse
from common import read,write,now
from ice_guest import guest,page_session
from ice_parts import DirectoryCache,PartitionReader,open_directory
from ice_limits import DEFAULT,CapacityError
from ice_lists import attach,build
from ice_store import connect,clock,dump
from ice_study import init
from live_roles import ReadWire,stats,total
from native_study import describe
from part_scale import Blobs,PROFILES,synthetic,expected,T,HOME


def sample(w,s,n,root,ref,proc,k,mode,*,budget=DEFAULT,fan=8):
    q=ReadWire(w.ep,w.run,w.base.split('/')[2])
    client=Blobs(q,s,n,root)
    cache=DirectoryCache.for_guest(proc,budget)
    try:
        start=clock()
        doc=open_directory(client,T,s,n,packed=True)
        v=PartitionReader(client,T,s,n,cache,doc)
        if mode!='prior':
            if ref:attach(v,doc,ref,force=mode=='force',fan=fan)
            elif not v.lists:raise ValueError('missing embedded receipt')
            elif mode=='force':v.lists.force=True
        opened=clock()
        spent=[1,client.length]
        try:
            a=v.lookup(k,spent=spent)
        except CapacityError as e:
            if k!=0 and (k!=-1 or mode!='prior'):raise
            return dict(key=k,mode=mode,blocked=str(e),io=total(stats(q)),
                        ns=clock()-start,stats=stats(q))
        end=clock()
        assert k!=0 and not (k==-1 and mode=='prior' and n==512)
        assert a.masks==expected(k,n) and a.masks.keys()==a.files.keys()
        cold=stats(q)
        io=total(cold)
        assert io['GET']-io['retries']==a.reads<=budget.index_reads
        assert a.size<=budget.index_bytes and (io['rx']==a.size or io['retries'])
        assert io['GET']<=DEFAULT.index_reads and io['rx']<=DEFAULT.index_bytes
        details=v.lists.metrics if v.lists else None
        warm=[]
        q.data.clear()
        for i in range(12):
            t=clock()
            m=v.lookup(k)
            warm.append((clock()-t)/1e6)
            assert m.masks==a.masks
        repeats=total(stats(q))
        if mode!='prior' and (repeats['GET'] or repeats['rx']):
            raise ValueError('unexpected warm index requests')
        return dict(key=k,mode=mode,ns=end-start,open_ns=opened-start,plan_ns=end-opened,
                    warm_ms=describe(warm),warm=repeats,files=len(a.files),groups=sum(
                    x.bit_count() for x in a.masks.values()),parts=len(a.candidates),io=io,
                    lists=details,stats=cold)
    finally:cache.pages.close()


def sweep(w,s,n,receipt,proc,r,a):
    """Vary the logical request target and concurrent list GETs independently.

    The original hard gates still apply to measured bytes and attempts.
    A tighter target can be infeasible if its gap bytes exceed the cap.
    """
    order=[(512,8),(384,16),(512,16),(384,8),(480,16)]
    r['summary']={}
    for i in range(a.repeats):
        for goal,fan in order:
            try:
                row=sample(w,s,n,receipt['root'],receipt['ref'],proc,-1,'auto',
                           budget=replace(DEFAULT,index_reads=goal),fan=fan)
                assert not row['warm']['GET'] and row['groups']==n and row['parts']==n
            except CapacityError as exc:
                if goal>=512:raise
                row=dict(blocked=str(exc))
            row.update(target=goal,fan=fan,trial=i+1)
            r['cases'].append(row)
            trials=[q for q in r['cases'] if (q['target'],q['fan'])==(goal,fan) and 'blocked' not in q]
            if trials:
                r['summary'][f'{goal}/{fan}']=dict(n=len(trials),s=median(q['ns'] for q in trials)/1e9,
                    rx=median(q['io']['rx'] for q in trials),requests=median(q['io']['GET'] for q in trials),
                    retries=sum(q['io']['retries'] for q in trials))
            print(now(),goal,fan,row.get('blocked','ok'),r['summary'].get(f'{goal}/{fan}'),flush=True)
            write(a.save,r)
        order=order[2:]+order[:2]
    r['finished']=now()
    write(a.save,r)


def study(a):
    volume,n=PROFILES[a.profile]
    s=synthetic(volume,n)
    state=read(HOME/('scale-'+a.profile+'.private.json'),None)
    if not state or state['n']!=n or state['total']!=volume:raise ValueError('missing R2 pilot')
    with ExitStack() as stack:
        w,_=stack.enter_context(connect(init()))
        receipt=read(a.receipt,None)
        if not receipt:
            c=Blobs(w,s,n,state['root'])
            fold=stack.enter_context(guest('post'))
            start=clock()
            doc=open_directory(c,T,s,n,DEFAULT,packed=True)
            def progress(i):
                if i%8==0:print(now(),i,'regions',total(stats(w))['rx'],'bytes read',flush=True)
            ref,metrics=build(c,T,s,n,doc,fold,progress=progress)
            terms=stats(w)
            assert not any(k in terms for k in ['query','dictionary','footer','file_head'])
            receipt=dict(root=state['root'],ref=ref,source=a.profile,build=dict(
                        at=now(),ns=clock()-start,io=total(terms),traffic=terms,metrics=metrics))
            write(a.receipt,receipt)
        assert receipt['source']==a.profile and receipt['root']==state['root']
        r=dict(at=now(),profile=a.profile,scope='synthetic metadata on private R2, no Parquet data reads',
               files=volume,groups=volume*4,partitions=n,build=receipt['build'],cases=[])
        proc=stack.enter_context(page_session())
        if a.sweep:return sweep(w,s,n,receipt,proc,r,a)
        base=state['root']
        attached=base
        ref=receipt['ref']
        extra=0
        if a.embedded:
            c=Blobs(w,s,n,base)
            doc=open_directory(c,T,s,n,DEFAULT,packed=True)
            body=dump(dict(doc,lists=list(ref)))
            extra=len(body)-c.length
            c.put(c.name,body,'part_root',identical=True)
            attached=c.root
            r['embedded_bytes']=extra
            # Only supply the immutable directory. No separate list identity.
            ref=None
        for i in range(a.repeats):
            for k in (-1,-3,-2,1,-4,0):
                order=['prior','auto'] if not i%2 else ['auto','prior']
                if not i and k in (-3,-2,1):order.append('force')
                cases={}
                for mode in order:
                    if k==0 and n!=512:continue
                    row=sample(w,s,n,base if mode=='prior' else attached,ref,proc,k,mode)
                    print(k,mode,row.get('blocked','ok'),row['io']['GET'],row['io']['rx'],
                          round(row['ns']/1e9,3),row.get('lists'),flush=True)
                    r['cases'].append(row)
                    cases[mode]=row
                    write(a.save,r)
                if k in (-3,-2,1,-4):
                    prior=cases['prior']['io']
                    assert dict(prior,rx=prior['rx']+extra)==cases['auto']['io'] and cases['auto']['lists'] is None
        r['finished']=now()
        write(a.save,r)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profile',choices=['edge','large'],default='large')
    p.add_argument('--receipt',type=Path,required=True)
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--repeats',type=int,default=3)
    p.add_argument('--sweep',action='store_true',help='run the scattered network sensitivity study only')
    p.add_argument('--embedded',action='store_true',help='publish the receipt in a new synthetic root')
    opt=p.parse_args()
    if opt.embedded and opt.sweep:p.error('choose either discovery or a concurrency sweep')
    if opt.sweep and opt.profile!='large':p.error('sweep requires large inventory')
    if opt.save.exists():raise FileExistsError(opt.save)
    if not 1<=opt.repeats<=5:p.error('too many trials')
    study(opt)
