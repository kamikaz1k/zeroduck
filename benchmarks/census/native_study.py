"""Compare the SQL guest to shared-adapter SQL and complete scans on identical commits."""
import argparse,math,secrets
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
from statistics import median
from threading import Event
import numpy as np

from common import manifest,now,write
from guest import server
from ice_catalog import OneTable,replace,validate_snapshot
from ice_guest import guest,page_session
from ice_inflight import ReadWire
from ice_parts import Writer,DirectoryCache,PartitionReader
from ice_sql import selective
from ice_store import connect,digest,clock,Wire
from live_commits import subset,oracle
from live_roles import stats,total
from native_io import Rejected
from native_reader import native,unindexed,Schedule
from native_pipe import relay


def statement(key):
    return f'SELECT count(*),sum(value_count) FROM t WHERE feature_id = {key}'


def expected(case):
    return f"{case['count']},{case['total'] if case['count'] else 'NULL'}"


def describe(numbers):
    v=sorted(numbers)
    return dict(n=len(v),p50=median(v),p95=v[math.ceil(.95*len(v))-1],maximum=v[-1])


def rollup(out):
    result={}
    for q in out['queries']:
        if q['phase']!='warm':continue
        for name,run in q['paths'].items():
            result.setdefault(q['case'],{}).setdefault(name,[]).append(run)
    return {k:{name:{field:describe([r[field] for r in rows])
            for field in ('ms','sql_ms','index_gets','data_gets','data_bytes','GET','HEAD','rx')}
            for name,rows in group.items()} for k,group in result.items()}


def record(w,ns,sql,gets,size,index_gets,groups):
    return dict(ms=ns/1e6,sql_ms=sql/1e6,data_gets=gets,data_bytes=size,index_gets=index_gets,
                groups=groups,**total(stats(w)))


class Observed(ReadWire):
    """Comparison resets individual queries. Preserve physical totals too."""
    def __init__(self,w):
        super().__init__(w.ep,w.run,w.base.split('/')[2])
        self.all=Counter()
    def meter(self,kind,**terms):
        with self.lock:self.all.update(terms)
        return super().meter(kind,**terms)


class Comparison:
    """Within a shared pair both engines are charged the common I/O once each."""
    def __init__(self,w,t,db,pipe):
        self.w,self.t,self.db,self.pipe=w,t,db,pipe

    def native(self,view,s,case,*,schedule=Schedule(),waiter=None):
        w=self.w
        w.data.clear()
        if view is None:
            z,plan=unindexed(w,self.t,s,statement(case['key']),pipe=self.pipe)
        else:
            z,plan=native(view,self.t,s,statement(case['key']),pipe=self.pipe,schedule=schedule,waiter=waiter)
        if z['answer']!=expected(case):raise Rejected('native SQL mismatch')
        r=record(w,z['ns'],z['sql_ns'],z['data_gets'],z['data_bytes'],z['index_gets'],z['groups'])
        r.update(wait_ms=z['waited_ns']/1e6,plan_ms=z['planning_ns']/1e6,
                 lag=z['lag'],partitions=z['partitions'],index_bytes=z['index_bytes'])
        return r,plan.masks

    def pair(self,view,s,inv,case):
        w=self.w
        w.data.clear()
        start=clock()
        if view:
            q=view.follow(self.t,s).lookup(case['key'])
            masks,reads=q.masks,q.reads
            result=q.query(w,self.db,s,case)
        else:
            masks,reads=None,0
            result=selective(w,self.db,s,inv,case,{},'scan')
        elapsed=clock()-start
        z=result['sql'].get('Z',0)
        d=result['sql'].get('D',0)
        runs={}
        for engine,t,other in [('ZeroDuck',z,d),('DuckDB',d,z)]:
            runs[engine+(' shared' if view else ' scan')]=record(w,elapsed-other,t,
                result['gets'],result['volume'],reads,result['groups'])
        return runs,masks

    def compare(self,views,s,inv,case,name,phase,order,*,expected_masks=None):
        rv,zv=views
        paths={}
        choices={}
        for task in order:
            if task=='n':
                paths['ZeroDuck native'],choices['n']=self.native(zv,s,case)
            else:
                entries,choices[task]=self.pair(rv if task=='i' else None,s,inv,case)
                paths.update(entries)
        if choices['n']!=choices['i']:raise ValueError('independent SQL selections differ')
        if expected_masks is not None and choices['n']!=expected_masks:
            raise ValueError('right sum at the wrong physical location')
        a,b=paths['ZeroDuck native'],paths['DuckDB shared']
        assert (a['data_bytes'],a['data_gets'],a['groups'])==(b['data_bytes'],b['data_gets'],b['groups'])
        if phase=='warm' and (a['index_gets'] or b['index_gets']):raise ValueError('warm index read')
        return dict(phase=phase,sequence=s.sequence_number,key=case['key'],case=name,
                    count=case['count'],total=case['total'],order=order,paths=paths)


def caches(stack):
    result=[]
    for _ in range(2):
        proc=stack.enter_context(page_session())
        cache=DirectoryCache.for_guest(proc,adaptive=True)
        stack.callback(cache.pages.close)
        result.append(cache)
    return result


def study(w,path,reps):
    new,old,groups,data=subset()
    common=None
    for blocks in groups.values():
        for block in blocks:
            keys=block.column(1).to_numpy()
            common=np.unique(keys) if common is None else np.intersect1d(common,keys)
    broad=int(common[len(common)//2])
    keys=dict(new=new,retained=old,absent=22301,broad=broad)
    bucket=w.base.split('/')[2]
    service=Wire(w.ep,w.run,bucket)
    def put(i):
        raw=data[i]
        p=w.root+'/data/'+digest(raw)+'.parquet'
        service.put(p,raw,'rewrite_write')
        return p
    paths=[put(i) for i in range(5)]
    catalog=OneTable(service)
    t=catalog.register(paths[:2])
    out=dict(at=now(),storage=w.ep.mode,source='four 32768-row Census samples, two rewritten together',
             queries=[],lag={},admission=[],keys=keys,iterations=reps,
             methods='Both shared paths charge the same measured fetch and subtract only the other SQL timer. Native runs separately. Snapshot admission excluded.')
    def save():
        out['writer']=total(stats(service))
        out['warm']=rollup(out)
        write(path,out)
    with ExitStack() as stack:
        caches2=caches(stack)
        wr=Writer(service,stack.enter_context(guest('build')),stack.enter_context(guest('post')),packed=True)
        pipe=stack.enter_context(relay())
        db=stack.enter_context(server(manifest(),reuse=False))
        def pin():
            nonlocal reader
            ro=OneTable(w).load_table()
            s=ro.current_snapshot()
            assert t.current_snapshot()==s
            reader=Comparison(w,ro,db,pipe)
            return s,validate_snapshot(ro)
        def openviews(s):
            w.data.clear()
            v=[PartitionReader.open(w,reader.t,s,c,packed=True) for c in caches2]
            out['admission'].append(dict(sequence=s.sequence_number,readers=2,**total(stats(w))))
            return v
        reader=None
        a,inv=pin()
        def case(name):
            return oracle(inv,groups,keys[name])[0]
        out['lag']['no_index']=reader.native(None,a,case('retained'))[0]
        assert out['lag']['no_index']['groups']==2
        wr(t,a)
        va=openviews(a)
        t.add_files(paths[2:4])
        b,inv=pin()
        print('Append visible before publication',flush=True)
        for name in ['new','broad']:
            out['queries'].append(reader.compare(va,b,inv,case(name),name,'lag','nis'))
        n,z=reader.native(va[1],b,case('new'),schedule=Schedule(30,5000,1))
        assert n['lag'] and n['wait_ms']>=29 and n['miss']==1 and n['groups']==2
        out['lag']['timeout']=n
        full,_=reader.native(va[1],b,case('broad'),schedule=Schedule(50,5000,1))
        assert full['lag'] and full['wait_ms']==0 and full['groups']==4
        out['lag']['broad']=full
        save()
        # Artificially low rate exercises the waiting policy on a very small fixture.
        # The notification only wakes the reader. The guest still authenticates the pin.
        with ThreadPoolExecutor(max_workers=1) as pool:
            notice=Event()
            def publish():
                wr(t,b)
                notice.set()
            pub=pool.submit(publish)
            n,z=reader.native(va[1],b,case('new'),schedule=Schedule(15000,30000,1),waiter=notice.wait)
            pub.result()
        assert not n['lag'] and n['groups']==1
        out['lag']['published']=n
        vb=openviews(b)
        replace(t,[inv[paths[1]],inv[paths[2]]],[paths[4]])
        c,inv=pin()
        out['queries'].append(reader.compare(vb,c,inv,case('new'),'new','compaction','sin'))
        wr(t,c)
        for cache in caches2:cache.clear()
        vc=openviews(c)
        out['rows']=sum(f.record_count for f in inv.values())
        out['bytes']=sum(f.file_size_in_bytes for f in inv.values())
        orders=['ins','nsi','sin','isn','sni','nis']
        for i in range(reps+1):
            for j,name in enumerate(keys):
                phase='warm' if i else 'first'
                row=reader.compare(vc,c,inv,case(name),name,phase,orders[(i+j)%6])
                out['queries'].append(row)
                print(phase,i,name,{k:round(r['ms'],1) for k,r in row['paths'].items()},flush=True)
                save()
        out['finished']=now()
        save()
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--repeats',type=int,default=6)
    p.add_argument('--r2',action='store_true')
    a=p.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    if not 1<=a.repeats<=30:p.error('1 through 30 repeats')
    with connect(secrets.token_hex(8),local=not a.r2) as (w,_):
        study(w,a.save,a.repeats)


if __name__=='__main__':main()
