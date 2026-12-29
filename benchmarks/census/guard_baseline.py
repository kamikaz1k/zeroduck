"""Record the unmodified Iceberg fast path before testing guarded and paged reads."""
from pathlib import Path
import hashlib,importlib.util,inspect,os,random,time
from types import SimpleNamespace
from statistics import median
from common import WORK,SHARED,manifest,read,write,now,step
from ice_store import BASE
from ice_study import init
from ice_guest import guest
from guest import server
from planning import plan,payload
import ice_read,ice_sql
import read_reference

HOME=WORK/'guard'
V1=HOME/'v1'
BEFORE=('guest','ice_guest','planning','ice_index','ice_read','ice_sql')
clock=time.perf_counter_ns

def reference(name):
    path=V1/(name+'.py')
    mod=importlib.util.spec_from_file_location('original_'+name,path)
    source=importlib.util.module_from_spec(mod)
    mod.loader.exec_module(source)
    return source

def verified_reference():
    """When available, compare the portable control to the original local copies."""
    if V1.is_dir():
        original=read(HOME/'before.json',{})
        for name,h in original.get('sources',{}).items():
            if hashlib.sha256((V1/(name+'.py')).read_bytes()).hexdigest()!=h:
                raise ValueError('original baseline changed')
        for name,functions in [('planning',['plan']),('ice_read',['masks']),
                               ('ice_sql',['mapping','mask','fetch','query'])]:
            source=reference(name)
            for fn in functions:
                expected=inspect.getsource(getattr(source,fn))
                if fn=='query':
                    expected=expected.replace('cleanup.callback(os.close,h)\n',
                        'cleanup.callback(os.close,h)\n            cleanup.callback(os.ftruncate,h,0)\n')
                if expected!=inspect.getsource(getattr(read_reference,fn)):
                    raise ValueError('reference mismatch '+fn)
    return read_reference

def inputs():
    d=BASE/init()/'plans'
    return d,[read(d/f'snapshot-{i}.json',{}) for i in range(1,6)]

def load_resident(engine,folder,layout):
    objects={}
    total=0
    for i,f in enumerate(layout['files']):
        k=f['path']
        raw=(folder/(k+'.lists')).read_bytes()
        counts=[g['rows'] for g in layout['groups'][f['first']:f['first']+f['groups']]]
        info=dict(sha=k,bytes=f['bytes'],rows=counts,index_bytes=len(raw))
        engine.install(f['groups'],raw,i*32,1)
        total+=len(raw)
        objects[k]=ice_read.Resident(i,info,raw)
    return objects

def reference_cases(engine,resident,cases):
    expected=ice_read.masks(engine,resident,[x['key'] for x in cases])
    ice_read.check_probes(resident,expected)
    return expected

class LocalData:
    """Direct reads of original local Parquet pages, independent of R2."""
    def __init__(self,table):
        self.paths={f['sha']:SHARED/'data'/f['name'] for f in table['files']}
    def span(self,obj,a,b,kind):
        with self.paths[obj.key].open('rb') as fp:
            data=os.pread(fp.fileno(),b-a,a)
        assert len(data)==b-a
        return data
    def stats(self):return {}
    def cache(self,layout):
        cache={}
        for f in layout['files']:
            k=f['path']
            obj=SimpleNamespace(key=k,size=f['bytes'])
            with self.paths[k].open('rb') as fp:
                end=fp.seek(-8,2)
                n=int.from_bytes(fp.read(4),'little')
                fp.seek(end-n)
                data=fp.read(n+8)
            groups=layout['groups'][f['first']:f['first']+f['groups']]
            parser=ice_sql.mapped_groups(data,[g['rows'] for g in groups])
            cache[k]=(obj,parser,end-n,[(g['lo'],g['hi']) for g in groups])
        assert ice_sql.mapping(cache,cache)==layout
        return cache

def timed_probe(router,case,layout,expected,planner=plan,choose=ice_sql.mask):
    key=case['key']
    start=clock()
    choices=router(key)
    lookup=clock()
    selected=choose(layout,choices)
    spans=planner(layout,selected)
    end=clock()
    assert choices==expected[key]
    return dict(key=case['name'],lookup=lookup-start,plan=end-start,groups=selected.bit_count(),
        gets=len(spans),volume=sum(b-a for _,a,b in spans))

def timed_sql(module,router,case,layout,expected,source,db,cache,epoch=1,**opts):
    calls={}
    class Measured:
        nf=db.nf
        scratch=getattr(db,'scratch',None)
        def sql(self,engine,*args,**kwargs):
            begin=clock()
            value=db.sql(engine,*args,**kwargs)
            calls[engine]=(begin,clock())
            return value
    source.stats()
    t=SimpleNamespace(sequence_number=epoch)
    start=clock()
    choices=router(case['key'])
    lookup=clock()
    result=module.query(source,Measured(),t,cache,cache,case,choices,'current',**opts)
    end=clock()
    first=min(a for a,b in calls.values())
    # Both requests share one physical transfer. Charge that whole interval
    # to each engine, then time only its own SQL round trip and result check.
    answer={e:first-start+b-a for e,(a,b) in calls.items()}
    assert choices==expected[case['key']]
    size=payload(layout,ice_sql.mask(layout,choices))
    assert result['volume']==size['bytes'] and all(result[k]==size[k] for k in ('files','groups','gets'))
    return dict(key=case['name'],lookup=lookup-start,fetch=result['fetch'],total=end-start,
        answer=answer,prepare=first-start,
        sql=result['sql'],volume=result['volume'],gets=result['gets'],groups=result['groups'])

def sample():
    result=HOME/'before.json'
    if result.exists():raise FileExistsError('baseline already recorded')
    HOME.mkdir(parents=True,exist_ok=True)
    original=verified_reference()
    folder,layouts=inputs()
    table=manifest()
    cases=table['cases']
    short=[x for x in cases if x['name'] in ('rare','low','new')]
    rows=[];sql=[]
    rng=random.Random(951)
    for i in (1,5):
        l=layouts[i-1]
        step(f'Read baseline · snapshot {i} · {len(l["files"])} files')
        with guest('read') as engine:
            cur=load_resident(engine,folder,l)
            expected=reference_cases(engine,cur,cases)
            def route(key):return original.masks(engine,cur,[key])[key]
            for n in range(33):
                for case in rng.sample(cases,len(cases)):
                    r=timed_probe(route,case,l,expected,original.plan,original.mask)
                    if n:rows.append(dict(seq=i,block=n,**r))
            print('Snapshot',i,'median probe µs',median(x['lookup'] for x in rows if x['seq']==i)/1000)
            if i==1:
                source=LocalData(table)
                cache=source.cache(l)
                with server(table) as db:
                    for block in range(6):
                        for c in rng.sample(short,len(short)):
                            r=timed_sql(original,route,c,l,expected,source,db,cache,1+block%2)
                            if block:sql.append(dict(block=block,**r))
    write(result,dict(probes=rows,sql=sql,at=now(),reference=hashlib.sha256(Path(original.__file__).read_bytes()).hexdigest()))
    step('Baseline recorded · 384 plans and 30 checked SQL answers')
if __name__=='__main__':
    sample()
