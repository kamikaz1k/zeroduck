"""Matched R2 reads with a fixed snapshot and deliberately delayed coverage.

Only verified observations leave the local work directory. Timing begins
after pinning an index version, and includes the lookup, range reads,
staging, IPC, SQL, planning and result. Input hashes are checked again
after the timer stops. Run remote_audit.py to recalculate statistics.
"""
import argparse
from contextlib import nullcontext
from hashlib import sha256
from pathlib import Path
import random, re, tempfile
from time import perf_counter_ns, sleep
from live import RESULTS, WORK, now, write
from remote_data import TARGET,HERE,order_cases,movie_cases
from remote_guest import build,guest,install,route
from remote_store import Transport
from remote_audit import summarize

def progress(msg):
    print(msg,flush=True)
    write(WORK/'progress.json',dict(text=msg,at=now()) if msg else {})

def plan(cases,passes):
    # Share each freshly downloaded unindexed baseline across lag comparisons
    # within its own block. Each arm fetches its own bytes, even on a tie.
    rng=random.Random(722163)
    for cycle in range(passes):
        order=list(enumerate(cases))
        rng.shuffle(order)
        for i,c in order:
            steps=['scan',*c.known]
            rng.shuffle(steps)
            for j,lag in enumerate(steps):
                for engine in ('ZD' if (i+j+cycle)%2 else 'DZ'):
                    yield cycle,i,lag,engine

def do_query(storage,folder,invoke,c,attempt,engine,lag,save_mask=False):
    full=(1<<len(c.active))-1
    known=c.known.get(lag,0)
    start=perf_counter_ns()
    if lag!='scan':
        mask,probe=route(invoke,c,known)
        routed=perf_counter_ns()
    else:
        mask,probe,routed=full,0,start
    with storage.project(folder,attempt,c,mask) as (n,stats):
        staged=perf_counter_ns()
        reply,execution,answer=invoke(f'{engine} {c.key} {attempt} {n}')
        stop=perf_counter_ns()
        if reply!='answer' or answer!=c.answer:
            raise AssertionError((attempt,engine,lag,'SQL differs from independent reference'))
    selected=mask.bit_count()
    if save_mask:stats['mask']=format(mask,'x')
    return dict(arm=engine+('I' if lag!='scan' else ''),lag=lag,
                total_ns=stop-start,route_ns=routed-start,probe_ns=probe,
                stage_ns=staged-routed-stats['wait_ns'],sql_ns=int(execution),
                ipc_ns=stop-staged-int(execution),units=len(c.active),selected=selected,
                files=n,uncovered=None if lag=='scan' else (full^known).bit_count(),
                hits=c.hit.bit_count(),**stats)

def run(tag,kind,mode,rate,passes,workers,limit,private=None,observed=False):
    if not __debug__:raise RuntimeError('checks required, disable optimized Python')
    assert re.fullmatch(r'[a-z0-9-]{1,48}',tag)
    assert (kind=='orders')==(mode=='public') or mode=='local'
    assert not observed or kind=='movie'
    assert (mode=='r2')==(private is not None)
    assert 1<=passes<=8
    if mode=='public':assert passes==1
    base=WORK/'remote' if mode=='local' else RESULTS/'remote'
    output=base/(tag+'.json')
    if output.exists():raise ValueError('measurement exists, choose a new tag')
    HERE.mkdir(parents=True,exist_ok=True)
    partial=HERE/(tag+'.partial.json')
    if partial.exists():raise ValueError('review the incomplete measurements first')
    with tempfile.TemporaryDirectory(dir=TARGET,prefix='r2-') as tmp:
        folder=Path(tmp)
        sources,layout,cases,expected=order_cases(folder) if kind=='orders' else movie_cases(folder,rate,limit,observed)
        tasks=list(plan(cases,passes))
        indices=[0] if layout else sorted({idx for c in cases for idx in c.active})
        info=dict(tag=tag,dataset=kind,route=mode,rate=rate if kind=='movie' else None,
                  lag_unit='groups' if layout else 'ms',workers=workers,passes=passes,queries=len(cases),
                  started=now(),fixture=sha256(''.join(sources[i].sha for i in indices).encode()).hexdigest(),
                  index=build(folder,kind,expected),runs=[])
        if kind=='movie':
            info.update(observed=observed,pins=[case.clock for case in cases])
        if private:
            progress(f'Private R2 · {rate} changes/s · checking and uploading {len(indices)} private files')
        client=nullcontext(None) if private is None else private(sources,indices)
        with client as endpoint,guest(folder,kind,len(expected)) as invoke:
            if endpoint:info['objects']=endpoint.stats
            with Transport(sources,mode,workers,endpoint) as storage:
                if private:progress(f'Private R2 · {rate} changes/s · checking {len(indices)} Parquet headers and footers')
                info['setup']=storage.admit(indices,layout)
                for step,(cycle,i,lag,engine) in enumerate(tasks,1):
                    c=cases[i]
                    if step%2==1:
                        msg='Full scan' if lag=='scan' else ('Current index' if lag=='0' else
                             f'{lag} group{"s" if lag!="1" else ""} pending' if layout else
                             f'{lag} ms behind' if lag.isdigit() else f'{lag} update trace')
                        label=f'MovieLens at {rate} changes/s' if kind=='movie' else 'orders'
                        progress(f'{"R2" if mode!="local" else "Local check"} · {label} · {step}–{step+1} of {len(tasks)} · {msg}')
                    if lag!='scan':install(invoke,c,c.known[lag])
                    row=do_query(storage,folder,invoke,c,step,engine,lag)
                    row.update(case=i,band=c.family,cycle=cycle,step=step)
                    info['runs'].append(row)
                    write(partial,info)
                    if mode=='public':
                        # Small published example, capped request count and
                        # bandwidth, with a quiet interval between queries.
                        assert storage.gets<1000 and storage.bytes<800_000_000
                        sleep(.8)
                assert storage.gets==info['setup']['gets']+sum(r['gets'] for r in info['runs'])
                assert storage.bytes==info['setup']['bytes']+sum(r['bytes'] for r in info['runs'])
    info['finished']=now()
    info['summary']=summarize(info)
    write(output,info)
    partial.unlink()
    progress('')
    print(tag,'verified',len(info['runs']),'queries',info['summary']['gets'],'GETs',info['summary']['bytes'],'bytes')
    return info

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('tag')
    p.add_argument('kind',choices=['orders','movie'])
    p.add_argument('--mode',choices=['local','public','r2'],default='local')
    p.add_argument('--rate',type=int,choices=[100,500],default=100)
    p.add_argument('--passes',type=int,default=1)
    p.add_argument('--workers',type=int,default=4)
    p.add_argument('--limit',type=int,default=2)
    p.add_argument('--observed',action='store_true',help='also replay the two recorded MovieLens update schedules')
    a=p.parse_args()
    private=None
    if a.mode=='r2':
        from r2_private import private
    try:run(**vars(a),private=private)
    except Exception:
        progress('Checking a remote measurement before publishing it')
        raise
