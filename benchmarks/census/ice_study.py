"""Option A, private R2 study. All locations stay under the private build tree."""
import argparse,secrets,subprocess
from common import manifest,step,write,now
from ice_catalog import OneTable,validate_snapshot
from ice_store import BASE,connect,digest,clock

def init(create=False):
    file=BASE/'run'
    if not file.exists():
        if not create:
            raise FileNotFoundError('Missing private Iceberg run ID. Restore it or register a new study first.')
        BASE.mkdir(parents=True,exist_ok=True)
        with file.open('x') as fp:fp.write(secrets.token_hex(8))
    run=file.read_text().strip()
    if len(run)!=16 or any(ch not in '0123456789abcdef' for ch in run):
        raise ValueError('Unexpected Iceberg run ID')
    return run

def arm(run):return BASE/run

def register(run):
    result=arm(run)/'registration.json'
    if result.exists():raise FileExistsError(result)
    layout=manifest()
    step('Iceberg · reading the metadata of 107 existing private R2 files')
    with connect(run) as (w,details):
        cat=OneTable(w)
        paths=[w.base+'census-v1/'+f['sha']+'.parquet' for f in layout['files']]
        start=clock()
        table=cat.load_table() if cat.table_exists(('zeroduck','cells')) else cat.register(paths)
        files=validate_snapshot(table)
        s=table.current_snapshot()
        assert s.parent_snapshot_id is None and s.summary.operation.value=='append'
        assert set(paths)==set(files)
        for k,f in zip(paths,layout['files'],strict=True):
            df=files[k]
            assert df.file_size_in_bytes==f['bytes'] and df.record_count==f['rows']
        # Separate Wrangler path verifies R2 storage beyond the local binding.
        wr,env,cwd=details
        target=cwd/'verify.metadata.json'
        obj=w.head(table.metadata_location,'confirm')
        subprocess.run([*wr,'r2','object','get',env['ZERODUCK_R2_BUCKET']+'/'+obj.key,'--remote','--file',str(target)],
           env=env,cwd=cwd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=100)
        assert digest(target.read_bytes())==obj.sha
        w.meter('independent',GET=1,rx=obj.size,tx=0,failed=0,miss=0,retries=0)
        r=dict(at=now(),files=len(files),rows=sum(f.record_count for f in files.values()),
            size=sum(f.file_size_in_bytes for f in files.values()),stats=w.stats(),snapshot=s.snapshot_id,
            ns=clock()-start,version=table.metadata.format_version,uuid=str(table.metadata.table_uuid))
        write(result,r)
        print(r,flush=True)
        step(f"Iceberg v2 · registered {len(files)} files and verified the table metadata on private R2")

def seed(run):
    from ice_index import bootstrap,publish
    from ice_guest import guest
    out=arm(run)/'seed.json'
    if out.exists():raise FileExistsError(out)
    with connect(run) as (w,_),guest('build') as builder:
        start=clock()
        t,s,files=bootstrap(w)
        assert s.sequence_number==1
        def announce(i,n,g):
            step(f'Iceberg · initial index · {i}/{n} files and {g:,} groups from private R2')
        r=publish(w,t,s,files,{},builder,announce)
        r.update(stats=w.stats(),at=now(),elapsed=r['published']-start)
        write(out,r)
        print('Baseline',r['elapsed']/1e9,r['stats'])

def seed_check(run):
    from ice_index import bootstrap,read_index
    from ice_guest import guest
    from ice_read import install,masks,check_probes
    out=arm(run)/'seed-check.json'
    if out.exists():raise FileExistsError(out)
    with connect(run) as (w,_),guest('read') as reader:
        start=clock()
        t,s,files=bootstrap(w)
        assert s.sequence_number==1
        idx=read_index(w,t,s,files)
        active,_=install(w,reader,{},idx,s.sequence_number)
        keys=[c['key'] for c in manifest()['cases']]
        hits=masks(reader,active,keys)
        end=clock()
        verified=check_probes(active,hits)
        layout=manifest()
        for f in layout['files']:
            path=w.base+'census-v1/'+f['sha']+'.parquet'
            groups=layout['groups'][f['first']:f['first']+f['groups']]
            assert verified[path]==[dict(sha=g['sha'],rows=g['rows'],count=(g['index_bytes']-8)//4) for g in groups]
        write(out,dict(elapsed=end-start,stats=w.stats(),files=len(files),groups=sum(map(len,verified.values())),keys=keys))
        print('Cold reader validated all lists and six probes',round((end-start)/1e9,3),'s')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('op',choices=['register','verify','seed','seed-check'])
    o=p.parse_args()
    run=init(create=o.op=='register')
    if o.op=='register':register(run)
    elif o.op=='seed':seed(run)
    elif o.op=='seed-check':seed_check(run)
    else:
        with connect(run) as (w,_):
            t=OneTable(w).load_table()
            print(len(validate_snapshot(t)),t.current_snapshot().summary.model_dump(),w.stats())
