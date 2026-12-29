"""Replay actual local and storage acknowledgements at each burst boundary.

Use the same immutable 64 data objects for each reader. Hydrate from a
verified R2 manifest once, then expose only the acknowledged slots. Equal
masks are timed once and shared across the matching update schedules.
"""
import argparse,random,tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from live import RESULTS,read,write,now
from prepare import TARGET
from remote_audit import metrics
from remote_data import HERE
from remote_guest import build,guest,install
from remote_publish import PATH as WRITES,FULL,COUNT,known,fetch_vectors,audit as check_writes
from remote_run import progress,do_query
from remote_store import Transport
from remote_window import fixtures,OBSERVATIONS

PATH=RESULTS/'remote-controls/movie-boundary.json'

def levels(record):
    masks={FULL}
    for t in record['trials']:
        masks.update((known(t,True),known(t,False)))
    return {format(m,'x'):m for m in sorted(masks)}

def schedule(masks):
    rng=random.Random(262015)
    cases=list(range(8))
    rng.shuffle(cases)
    for i in cases:
        states=['scan',*masks]
        rng.shuffle(states)
        for j,state in enumerate(states):
            for engine in ('DZ' if (i+j)%2 else 'ZD'):
                yield i,state,engine

def audit(data,writes,reference):
    assert __debug__ and data['route']==writes['route']==reference['route']
    assert data['fixture']==writes['fixture'] and writes['summary']==check_writes(writes)
    source='R2' if data['route']=='r2' else 'local'
    if source=='R2':
        assert data['objects']['head']==64 and data['objects']['check_get']==1
        trial=next(t for t in writes['trials'] if t['width']==16)
        assert data['index']['vectors']==COUNT and data['index']['gets']==data['index']['heads']==5
        assert data['index']['bytes']==trial['restored']['bytes']
    assert data['setup']['gets']-data['setup']['retry']==2*COUNT
    assert set(data['setup']['responses'])=={source}
    masks=levels(writes)
    cases={r['case']:r for r in reference['panels']['append'] if r['arm']=='DI' and r['lag']=='0'}
    rows={}
    for pos,((i,level,engine),r) in enumerate(zip(schedule(masks),data['runs'],strict=True),1):
        assert (r['case'],r['lag'],r['arm'],r['step'])==(i,level,engine if level=='scan' else engine+'I',pos)
        covered=masks.get(level,0)
        selected=int(cases[i]['mask'],16)|(FULL^covered)
        assert r['units']==64 and r['band']==cases[i]['band'] and r['hits']==cases[i]['hits']
        assert int(r['mask'],16)==selected and selected.bit_count()==r['files']==r['selected']
        assert r['uncovered']==(None if level=='scan' else 64-covered.bit_count())
        assert r['responses']=={source:r['selected']} and r['gets']==r['selected']+r['retry']
        size=sum(s for j,s in enumerate(reference['spans'][:COUNT]) if selected>>j&1)
        assert r['bytes']>=size and (r['retry'] or r['bytes']==size)
        assert 0<=r['probe_ns']<=r['route_ns'] and r['sql_ns']>0 and r['wait_ns']>0
        assert r['total_ns']==sum(r[k] for k in ('route_ns','wait_ns','stage_ns','sql_ns','ipc_ns'))
        rows[i,level,engine]=r
    def pair(states):
        return {e:metrics([rows[i,l,e] for l in states for i in range(8)]) for e in 'DZ'}
    schedules=[]
    for g in writes['summary']:
        trials=[t for t in writes['trials'] if (t['width'],t['rate'])==(g['width'],g['rate'])]
        for local in (True,False):
            states=[format(known(t,local),'x') for t in trials]
            schedules.append(dict(rate=g['rate'],width=g['width'],local=local,
                pending=g['local_pending' if local else 'remote_pending'],**pair(states)))
    return dict(scan=pair(['scan']),current=pair([format(FULL,'x')]),schedules=schedules,
        answers=len(rows),masks=len(masks),**{k:sum(r[k] for r in rows.values()) for k in ('gets','bytes','retry')})

def run(mode):
    real=mode=='r2'
    path=PATH if real else HERE/PATH.name
    partial=HERE/'boundary.partial.json'
    if real and (path.exists() or partial.exists()):raise RuntimeError('review boundary trial')
    writes=read(WRITES if real else HERE/WRITES.name,{})
    ref=read(OBSERVATIONS if real else HERE/OBSERVATIONS.name,{})
    assert writes['route']==mode==ref['route'] and check_writes(writes)==writes['summary']
    masks=levels(writes)
    schedule_rows=list(schedule(masks))
    if real:from r2_private import private
    with tempfile.TemporaryDirectory(dir=TARGET,prefix='r2-') as tmp:
        root=Path(tmp)
        sources,cases,hashes=fixtures(root,True,include_ratings=True)
        ids=list(range(COUNT))
        data=dict(started=now(),route=mode,fixture=sha256(''.join(o.sha for o in sources).encode()).hexdigest(),runs=[])
        assert data['fixture']==writes['fixture']
        if real:progress('Opening a saved index and verifying private data')
        with (private(sources,ids) if real else nullcontext(None)) as ep:
            if real:
                data['objects']=ep.stats
                tokens=read(HERE/'publish-roots.json',[])
                assert len(tokens)==len(writes['trials'])
                i=next(i for i,t in enumerate(writes['trials']) if t['width']==16)
                with ThreadPoolExecutor(max_workers=4) as pool:
                    data['index']=fetch_vectors(ep,bytes.fromhex(tokens[i]),writes['trials'][i],pool,sources,hashes,root)
            else:data['index']=build(root,'movie',hashes)
            with guest(root,'movie',COUNT) as invoke,Transport(sources,mode,4,ep) as store:
                data['setup']=store.admit(ids,None)
                for step,(i,level,engine) in enumerate(schedule_rows,1):
                    if real and step%2:
                        progress(f'Private R2 · verified index reload · {step}–{step+1} of {len(schedule_rows)}')
                    c=replace(cases['append'][i],known=masks)
                    if level!='scan':install(invoke,c,masks[level])
                    row=do_query(store,root,invoke,c,step,engine,level,save_mask=True)
                    row.update(step=step,case=i,band=c.family)
                    data['runs'].append(row)
                    if real:write(partial,data)
                for field in ('gets','bytes'):
                    assert getattr(store,field)==data['setup'][field]+sum(r[field] for r in data['runs'])
    data.update(finished=now(),summary=audit(data,writes,ref))
    write(path,data)
    if real:
        partial.unlink()
        progress('')
    print(mode,'verified',len(schedule_rows),'queries',data['summary']['gets'],'GETs',data['summary']['bytes'],'bytes')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['local','r2'])
    run(p.parse_args().mode)
