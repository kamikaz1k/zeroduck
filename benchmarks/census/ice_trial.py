"""Measure three distinct processes from Iceberg commit acknowledgement.

Each observer can only see the storage binding and a start barrier. They
poll R2, independently of the commit. The warm-up is charged separately.
"""
import argparse,multiprocessing as mp,os,time
from common import read,write,now,step,manifest
from ice_store import BASE,clock,Wire,connect
from ice_study import init
from ice_catalog import OneTable,validate_snapshot,replace
from ice_index import bootstrap,publish,advance,read_index,sha
from ice_read import install,masks,check_probes
from ice_guest import guest

PERIOD=.5

def until(fn,abort):
    deadline=clock()+300_000_000_000
    calls=0
    while not abort.is_set() and clock()<deadline:
        start=clock()
        seen=fn()
        calls+=1
        if seen is not None:return seen,calls
        abort.wait(max(0,PERIOD-(clock()-start)/1e9))
    raise TimeoutError('poll cancelled or deadline exceeded')

def observe(role,ep,run,bucket,path,keys,ready,go,abort):
    with guest(role) as engine:
        prepare=Wire(ep,run,bucket)
        warm_start=clock()
        table,prior,files=bootstrap(prepare)
        old=read_index(prepare,table,prior,files)
        if role=='read':
            resident,_=install(prepare,engine,{},old,prior.sequence_number)
            initial=masks(engine,resident,keys)
            check_probes(resident,initial)
        w=Wire(ep,run,bucket)
        catalog=OneTable(w)
        def changed():
            _,loc=catalog.current()
            if loc!=table.metadata_location:return loc
        result=dict(warm=prepare.stats(),warm_ns=clock()-warm_start,pid=os.getpid(),
                    previous=prior.snapshot_id,period=PERIOD)
        ready.set()
        if not go.wait(180) or abort.is_set():return
        destination,polls=until(changed,abort)
        result.update(detected=clock(),polls=polls)
        t=catalog.open(destination)
        s=t.current_snapshot()
        assert t.metadata.table_uuid==table.metadata.table_uuid and s.snapshot_id!=prior.snapshot_id
        current,hops=advance(t,prior,files,s)
        result.update(planned=clock(),snapshot=s.snapshot_id,steps=hops,
                      files=len(current),changed=len(current.keys()-files.keys()))
        if role=='build':
            def progress(i,n,groups):
                step(f'Iceberg · indexing {i}/{n} new files from R2 · {groups:,} groups')
            result.update(publish(w,t,s,current,old,engine,progress))
            step('Iceberg · index published · checking the independent reader')
        else:
            def latest():
                try:return read_index(w,t,s,current)
                except FileNotFoundError:return None
            # Uncovered files would all be eligible until the new root is available.
            result['uncovered']=sum(current[k].file_size_in_bytes for k in current.keys()-files.keys())
            index,n=until(latest,abort)
            result.update(found=clock(),checks=n)
            active,setup=install(w,engine,resident,index,s.sequence_number)
            hits=masks(engine,active,keys[:1])
            result.update(visible=clock(),installation=setup)
            hits.update(masks(engine,active,keys[1:]))
            verified=check_probes(active,hits)
            result.update(proofs=verified,keys=len(keys),match_groups=[
                sum(mask.bit_count() for mask in hits[k].values()) for k in keys])
        result.update(stats=w.stats(),at=now())
        write(path,result)

def commit(w,descriptor,out):
    c=OneTable(w)
    table=c.load_table()
    assert table.current_snapshot().snapshot_id==descriptor['started_at']
    fs=validate_snapshot(table)
    before=clock()
    inputs=[fs[p] for p in descriptor['inputs']]
    outputs=[f['path'] for f in descriptor['outputs']]
    snap=replace(table,inputs,outputs)
    assert snap.summary.operation.value=='replace' and c.commit_ns
    item=dict(snapshot=snap.snapshot_id,previous=snap.parent_snapshot_id,sequence=snap.sequence_number,
              stats=w.stats(),at=now(),start=before,committed=c.commit_ns,summary=snap.summary.model_dump())
    write(out,item)
    print('Iceberg replacement committed',item['summary'],flush=True)

def verify_files(run,job,observed):
    l=manifest()
    checks={f['sha']:[dict(sha=g['sha'],rows=g['rows'],count=(g['index_bytes']-8)//4)
                         for g in l['groups'][f['first']:f['first']+f['groups']]] for f in l['files']}
    for k in range(1,job+1):
        rewrite=read(BASE/run/f'rewrite-{k}.json',{})
        for p in rewrite['inputs']:del checks[sha(p)]
        for f in rewrite['outputs']:
            key=sha(f['path'])
            assert key not in checks
            checks[key]=f['proof']
    assert {sha(p):proof for p,proof in observed.items()}==checks and len(checks)==len(observed)
    return sum(len(x) for x in checks.values())

def trial(run,job):
    home=BASE/run
    descriptor=read(home/f'rewrite-{job}.json',{})
    assert descriptor['job']==job
    path=lambda role:home/f'{role}-{job}.json'
    if any(path(r).exists() for r in ['commit','read','build']):raise FileExistsError(job)
    keys=[c['key'] for c in manifest()['cases']]
    ctx=mp.get_context('spawn')
    go,abort=ctx.Event(),ctx.Event()
    roles=['build','read']
    with connect(run) as (w,_):
        processes=[]
        try:
            step(f'Iceberg · warming an independent reader on the previous snapshot for job {job}')
            for role in roles:
                ready=ctx.Event()
                proc=ctx.Process(target=observe,args=(role,w.ep,run,os.environ['ZERODUCK_R2_BUCKET'],
                    path(role),keys,ready,go,abort))
                proc.start()
                processes.append((proc,ready))
            limit=clock()+180_000_000_000
            while not all(flag.is_set() for _,flag in processes):
                if any(not p.is_alive() for p,_ in processes) or clock()>=limit:
                    raise RuntimeError('observer did not warm')
                time.sleep(.1)
            step(f'Iceberg · independent polling live · committing compaction {job}')
            go.set()
            commit(w,descriptor,path('commit'))
            limit=clock()+360_000_000_000
            while any(p.is_alive() for p,_ in processes):
                if any(p.exitcode not in (0,None) for p,_ in processes) or clock()>=limit:
                    raise RuntimeError('observer failed')
                time.sleep(.1)
            for p,_ in processes:
                p.join()
                assert p.exitcode==0
        finally:
            abort.set()
            go.set()
            for proc,_ in processes:
                proc.join(15)
                if proc.is_alive():
                    proc.terminate()
                    proc.join()
        commit_info,writer,reader=[read(path(r),{}) for r in ['commit','build','read']]
        assert writer['snapshot']==reader['snapshot']==commit_info['snapshot']
        assert writer['pid']!=reader['pid']
        count=verify_files(run,job,reader['proofs'])
        check=Wire(w.ep,run,os.environ['ZERODUCK_R2_BUCKET'])
        fresh=OneTable(check).load_table()
        assert fresh.current_snapshot().snapshot_id==commit_info['snapshot']
        assert set(validate_snapshot(fresh))==reader['proofs'].keys()
        total=(reader['visible']-commit_info['committed'])/1e9
        published=(writer['published']-commit_info['committed'])/1e9
        write(path('validation'),dict(checked=count,stats=check.stats(),verified=now()))
        print(job,'verified',count,'groups, published',published,'s, visible',total,'s',writer['stats'])
        step(f'Iceberg · job {job} reached the reader in {total:.2f} s · verified all {count:,} groups')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('job',type=int)
    trial(init(),parser.parse_args().job)
