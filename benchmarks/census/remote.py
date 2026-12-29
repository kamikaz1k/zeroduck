"""Read the same committed matrix using pinned private R2 byte ranges.

Both engines use the same external transport. A fresh projection contains
the selected groups and only the two columns consumed by the SQL query.
"""
from concurrent.futures import wait,FIRST_COMPLETED
from contextlib import contextmanager,nullcontext,ExitStack
from hashlib import sha256
from time import perf_counter_ns
from collections import defaultdict
import os,secrets,argparse
import pyarrow.parquet as pq
from common import SHARED,WORK,RESULT,manifest,step,report,read,write,record,now
from fetch import digest
from guest import files_for,server
from planning import selected,coverage,plan,payload
from storage import remote,check_head,name,FAN
from remote_data import Source,Part,Groups
from remote_store import Transport

# Alternate the engine that goes first. Include the controls before testing
# heavy reads. A different path and brand new body GETs for every trial.
TRIALS=[('low','current','D'),('new','current','Z'),
        ('low','bulk','Z'),('low','scan','D'),('low','gigabyte','D'),
        ('low','gigabyte','Z'),('low','scan','Z'),('low','bulk','D'),
        ('new','current','D'),('low','current','Z')]

def sources(layout,trials,keys_from=None,dict_pages=False):
    # Prepare only metadata and reference digests here. No locally read
    # column bodies are available to the R2 data path.
    needed=defaultdict(set)
    for key,level,_ in trials:
        mask=selected(layout,key,coverage(layout,level))
        for i,lo,hi in plan(layout,mask):needed[i].add((lo,hi))
    if keys_from is not None:
        assert not trials and 0<=keys_from<len(layout['files'])
        for i,f in enumerate(layout['files']):
            if i<keys_from:continue
            for g in layout['groups'][f['first']:f['first']+f['groups']]:
                needed[i].add((g['lo'],g['lo']+g['feature_bytes']))
    objects=[]
    parts={}
    for i,f in enumerate(layout['files']):
        if keys_from is not None and i<keys_from:
            objects.append(None)
            continue
        path=SHARED/'data'/f['name']
        d=path.read_bytes()
        assert f['name']==f'{i:04d}.parquet' and len(d)==f['bytes'] and sha256(d).hexdigest()==f['sha']
        meta=pq.ParquetFile(path).metadata
        n=meta.serialized_size+8
        objects.append(Source(path,name(f['sha']),len(d),f['sha'],d[-n:],[]))
        if dict_pages:
            assert keys_from is not None
            for j in range(meta.num_row_groups):
                c=meta.row_group(j).column(1)
                if c.has_dictionary_page and c.data_page_offset>c.dictionary_page_offset:
                    needed[i].add((c.dictionary_page_offset,c.data_page_offset))
        for lo,hi in needed[i]:
            assert 4<=lo<hi<=len(d)-n
            parts[i,lo,hi]=Part(i,lo,hi,sha256(memoryview(d)[lo:hi]).digest())
    return objects,parts

def setup(layout,store):
    ep=store.private
    start=perf_counter_ns()
    if ep:
        assert ep.mode=='R2'
        def head(o):
            tag=check_head(ep,o.key,o.sha,o.size)
            if not tag:raise ValueError('missing immutable object')
            return o.key,tag
        ep.etags=dict(store.pool.map(head,store.sources))
        assert len(ep.etags)==len(store.sources)
    ready=perf_counter_ns()
    stats=store.admit(range(len(store.sources)),None)
    tables=[]
    for i,meta in enumerate(layout['files']):
        groups=layout['groups'][meta['first']:meta['first']+meta['groups']]
        tables.append(Groups(store.meta[i][1],[g['rows'] for g in groups]))
    stats.update(heads=len(store.sources) if ep else 0,head_ns=ready-start,total_ns=perf_counter_ns()-start)
    return tables,stats

def spool(store,parts,files,label,meter,blocks=None):
    """Bound data in flight, meter overlapped time, hash before handing off."""
    it=iter(parts)
    pending={}
    def add():
        p=next(it,None)
        if p is not None:pending[store.pool.submit(store.get,p)]=p
    for _ in range(2*FAN):add()
    size=sum(p.hi-p.lo for p in parts)
    until=0
    expected='R2' if store.mode=='r2' else 'local'
    while pending:
        tick=perf_counter_ns()
        ready,_=wait(pending,return_when=FIRST_COMPLETED)
        meter['wait_ns']+=perf_counter_ns()-tick
        for future in ready:
            p=pending.pop(future)
            block,backend,extra,failed=future.result()
            meter['retry']+=extra
            meter['gets']+=1+extra
            meter['bytes']+=len(block)+failed
            meter['failed_bytes']+=failed
            if backend!=expected or len(block)!=p.hi-p.lo or sha256(block).digest()!=p.sha:
                raise ValueError('range verification failed')
            add()
            t=perf_counter_ns()
            if blocks is not None:blocks[p.lo]=block
            elif os.pwrite(files[p.object],block,p.lo)!=len(block):raise OSError('short staging write')
            meter['stage_ns']+=perf_counter_ns()-t
            if meter['bytes']>=until and size>200_000_000:
                step(f"{label} · {meter['bytes']/1e9:.2f} / {size/1e9:.2f} GB")
                until=meter['bytes']+200_000_000
    assert meter['bytes']-meter['failed_bytes']==size

@contextmanager
def project(layout,tables,store,parts,mask,label,meter):
    spans=plan(layout,mask)
    files={}
    attempt=secrets.randbelow(2**32-1)+1
    folder=SHARED/'project'/f'q{attempt}'
    with ExitStack() as cleanup:
        folder.mkdir(parents=True,exist_ok=False)
        cleanup.callback(folder.rmdir)
        start=perf_counter_ns()
        for i,f in enumerate(layout['files']):
            use=[j for j in range(f['groups']) if mask>>(j+f['first'])&1]
            if not use:continue
            target=folder/f['name']
            h,t=store.meta[i]
            footer=tables[i].choose(use)
            pos=f['bytes']-len(t)
            fd=os.open(target,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
            files[i]=fd
            cleanup.callback(target.unlink,missing_ok=True)
            cleanup.callback(os.close,fd)
            cleanup.callback(os.ftruncate,fd,0)
            assert os.pwrite(fd,h,0)==len(h) and os.pwrite(fd,footer,pos)==len(footer)
        meter['stage_ns']+=perf_counter_ns()-start
        spool(store,[parts[x] for x in spans],files,label,meter)
        assert {i for i,_,_ in spans}==set(files)
        yield attempt,sum(1<<i for i in files)

def run_one(layout,reader,tables,store,parts,trial,label,meter):
    key,level,engine=trial
    case=next(c for c in layout['cases'] if c['name']==key)
    cover=coverage(layout,level)
    # The snapshot is pinned before charging lookup, just as a resident
    # serving process would have a local directory before accepting a query.
    if level!='scan' and reader.known!=cover:reader.pin(cover)
    step(label)
    start=perf_counter_ns()
    mask,probe=reader.probe(case) if level!='scan' else (reader.full,0)
    indexed=perf_counter_ns()
    assert mask==selected(layout,key,cover)
    with project(layout,tables,store,parts,mask,label,meter) as (attempt,files):
        assert files==files_for(mask,layout)
        prepared=perf_counter_ns()
        sql=reader.sql(engine,case,files,'R',attempt)
        elapsed=perf_counter_ns()-start
    return dict(key=key,level=level,engine=engine,files=files.bit_count(),groups=mask.bit_count(),
                probe_ns=probe,lookup_ns=indexed-start,io_ns=prepared-indexed,sql_ns=sql,
                total_ns=elapsed,finished=now(),**meter)

def audit_rows(layout,rows,trials):
    result=[]
    for r,(key,level,engine) in zip(rows,trials,strict=True):
        mask=selected(layout,key,coverage(layout,level))
        check=payload(layout,mask)
        assert (r['key'],r['level'],r['engine'])==(key,level,engine)
        assert (r['files'],r['groups'])==(check['files'],check['groups'])
        assert r['gets']-r['retry']==check['gets'] and r['bytes']-r['failed_bytes']==check['bytes']
        assert r['failed_bytes']>=0 and r['retry']>=0
        assert r['io_ns']>=r['wait_ns']+r['stage_ns']>0 and r['total_ns']>=r['lookup_ns']+r['io_ns']+r['sql_ns']
        assert r['sql_ns']>0 and (r['probe_ns']>0)==(level!='scan')
        result.append(dict(key=key,level=level,engine=engine,arm=engine+('I' if level!='scan' else ''),
                           **{k:r[k] for k in ('gets','retry','bytes','groups','files')},
                           **{k:round(r[k+'_ns']/1e9,4) for k in ('lookup','io','stage','sql','total')}))
    return result

def audit(layout,result):
    assert result['mode']=='r2' and result['workers']==FAN
    assert result['reference']==layout['input']['reference']
    sessions=result['setups']
    for s in sessions:
        assert s['checks']==len(layout['cases'])*7 and s['heads']==len(layout['files'])
        assert s['responses']=={'R2':len(layout['files'])*2} and s['gets']==2*len(layout['files'])+s['retry']
        assert s['total_ns']>=s['head_ns']+s['wait_ns'] and s['bytes']>0
    rows=audit_rows(layout,result['rows'],TRIALS)
    assert sessions and sum(r['bytes'] for r in rows)>=19*10**9
    counters={k:sum(s[k] for s in sessions) for k in ('heads','gets','retry','bytes','total_ns')}
    return dict(rows=rows,setup=counters,attempt_errors=len(result['failures']),sessions=len(sessions),
                **{k:sum(r[k] for r in rows) for k in ('bytes','retry','gets')})

def run(mode):
    layout=manifest()
    partial=WORK/'wire.partial.json'
    real=mode=='r2'
    result_path=RESULT/'wire.json'
    if real and result_path.exists():raise FileExistsError(result_path)
    trials=TRIALS if mode!='smoke' else TRIALS[:2]+TRIALS[-2:]
    result=dict(mode=mode,workers=FAN,started=now(),rows=[],setups=[],failures=[],reference=layout['input']['reference'])
    if real and partial.exists():
        result=read(partial,{})
        assert result['mode']==mode and result['reference']==layout['input']['reference']
        audit_rows(layout,result['rows'],trials[:len(result['rows'])])
    step('Verifying immutable file versions and reference hashes')
    if real:
        if digest(SHARED/'restored')!=result['reference']:raise ValueError('missing reconstructed R2 index')
        assert read(RESULT/'admission.json',{})['summary']['files']==len(layout['files'])
    objects,parts=sources(layout,trials)
    step(f'Checking lookup coverage on the {mode} path')
    with server(layout,'restored' if real else 'local') as reader:
        checks=reader.checks()
        with (remote() if real else nullcontext((None,))) as (ep,*_),Transport(
                objects,'r2' if ep else 'local',FAN,ep) as store:
            step(f'Pinning {len(objects)} versions and fetching headers and footers')
            tables,meta=setup(layout,store)
            result['setups'].append(dict(checks=checks,**meta))
            if real:write(partial,result)
            for pos,trial in enumerate(trials,1):
                if pos<=len(result['rows']):continue
                meter=dict(wait_ns=0,stage_ns=0,bytes=0,failed_bytes=0,gets=0,retry=0)
                label=f"{mode.upper()} · {pos} of {len(trials)} · "+' · '.join(trial)
                try:
                    row=run_one(layout,reader,tables,store,parts,trial,label,meter)
                    audit_rows(layout,[row],[trial])
                except Exception as e:
                    result['failures'].append(dict(trial=pos,type=type(e).__name__,**meter))
                    if real:write(partial,result)
                    raise
                print(row,flush=True)
                result['rows'].append(row)
                if real:
                    write(partial,result)
                    report('reading',audit_rows(layout,result['rows'],trials[:pos]))
    result['finished']=now()
    if real:
        result['summary']=audit(layout,result)
        record('wire',result)
        report('wire',result['summary'])
        partial.unlink()
    else:
        audit_rows(layout,result['rows'],trials)
        write(WORK/(mode+'.json'),result)
    step('')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['r2','local','smoke'])
    run(**vars(p.parse_args()))
