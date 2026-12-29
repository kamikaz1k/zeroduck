"""Identical pinned SQL with grouping decisions and physical metadata prepared once per path.

Both engines receive identical Parquet contents and benefit from the same
file metadata reuse. No cached row data and no reuse across snapshot changes.
"""
import argparse,secrets
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path
import numpy as np
from common import manifest,now,write,read
from guest import server
from ice_catalog import OneTable,descriptors,validate_snapshot
from ice_guest import guest
from ice_parts import Writer,PartitionReader,stamp
from ice_sql import _batch,metadata,prepare
from ice_store import Wire,connect,digest,clock
from live_commits import subset,oracle
from live_roles import stats,total,ReadWire
from native_reader import Prepared
from native_pipe import relay
from native_study import caches,expected,statement,record,rollup


class Shared:
    """Comparison only. A common fetch plus one engine's complete call time."""
    def __init__(self,w,t,s,db,view,inventory,case):
        self.w,self.s,self.db,self.case=w,s,db,case
        self.indexed=bool(view)
        self.nf=db.nf
        self.round=0
        self.started=clock()
        if view:
            assert view.s==s and view.table is t
            q=view.lookup(case['key'])
            self.files,self.masks,self.reads=q.files,q.masks,q.reads
        else:self.files,self.masks,self.reads=inventory,{},0
        with ThreadPoolExecutor(max_workers=8) as pool:
            self.meta=dict(zip(self.files,pool.map(lambda f:metadata(w,f),self.files.values()),strict=True))
        self.layout,self.chosen,self.parts,self.batches,self.size=prepare(db,self.meta,self.files,self.masks)
        if len(self.batches)>1:raise ValueError('prepared comparison limited to one SQL invocation')
        if not self.chosen and case['count']:raise ValueError('omitted a hit')

    def sql(self,engine,*args,**kwargs):
        before=clock()
        value=self.db.sql(engine,*args,**kwargs)
        self.calls[engine]=clock()-before
        return value

    def run(self):
        w=self.w
        if self.round:w.data.clear()
        start=clock() if self.round else self.started
        self.calls={'Z':0,'D':0}
        n=self.reads if not self.round else 0
        if self.chosen:
            parts,ids=self.batches[0]
            size,_,sql=_batch(w,self,self.meta,self.layout,self.chosen,parts,ids,self.case,
                              'DZ' if self.round%2 else 'ZD',False)
            assert size==self.size
        else:sql={'Z':0,'D':0}
        elapsed=clock()-start
        self.round+=1
        return {name+(' shared' if self.indexed else ' scan'):record(w,elapsed-self.calls[other],sql[e],
                len(self.parts),self.size,n,self.chosen.bit_count())
                for name,e,other in (('ZeroDuck','Z','D'),('DuckDB','D','Z'))}


def run(w,path,reps,large=None,*,head=False):
    source='four 32768-row Census samples, two rewritten together'
    setup=Wire(w.ep,w.run,w.base.split('/')[2])
    with ExitStack() as stack:
        if large:
            source='3.60 GB, retained snapshot 2, selective queries only'
            w=ReadWire(w.ep,w.run,w.base.split('/')[2])
            t=OneTable(w).load_table()
            payload=read(large/'result.json',{})
            if head:
                # No full-scan control uses the inventory in this targeted
                # replay. Check the inventory independently in history_scan.
                source='3.60 GB, latest committed rewrite, no enumeration'
                s=t.current_snapshot()
                if (s.sequence_number<100 or not payload['large'] or
                        stamp(s)!=[payload['output_files'],payload['rows'],payload['output_bytes']]):
                    raise ValueError('expected the repeated 45-file study output')
                inv=None
            else:
                s=next(x for x in t.metadata.snapshots if x.sequence_number==2)
                inv=descriptors(t,s)[0]
                assert payload['large'] and payload['output_bytes']==sum(f.file_size_in_bytes for f in inv.values())
                assert payload['output_files']==len(inv)
            cases={'rare':dict(name='rare',key=6975,count=1,total=1),
                   'absent':dict(name='absent',key=22301,count=0,total=0)}
        else:
            new,old,groups,data=subset()
            paths=[]
            for i in (0,3,4):
                raw=data[i]
                p=setup.root+'/data/'+digest(raw)+'.parquet'
                setup.put(p,raw,'rewrite_write')
                paths.append(p)
            cat=OneTable(setup).register(paths)
            wr=Writer(setup,stack.enter_context(guest('build')),stack.enter_context(guest('post')),packed=True)
            wr(cat,cat.current_snapshot())
            t=OneTable(w).load_table()
            s=t.current_snapshot()
            inv=validate_snapshot(t)
            common=None
            for g in groups.values():
                for block in g:
                    keys=block.column(1).to_numpy()
                    common=np.unique(keys) if common is None else np.intersect1d(common,keys)
            broad=int(common[len(common)//2])
            cases={k:oracle(inv,groups,key)[0] for k,key in
                   dict(new=new,retained=old,absent=22301,broad=broad).items()}
        pipe=stack.enter_context(relay())
        db=stack.enter_context(server(manifest(),reuse=False))
        ca,cb=caches(stack)
        v=PartitionReader.open(w,t,s,ca,packed=True)
        ref=PartitionReader.open(w,t,s,cb,packed=True)
        out=dict(at=now(),source=source,storage=w.ep.mode,iterations=reps,
                 methods='One plan per path, full engine round trip charged, fresh data GETs and SQL on hits, common fetch shared by paired controls.',
                 writer=total(stats(setup)),admission=total(stats(w)),queries=[],
                 rows=stamp(s)[1] if head else sum(f.record_count for f in inv.values()),
                 bytes=stamp(s)[2] if head else sum(f.file_size_in_bytes for f in inv.values()))
        if head:
            if set(stats(w))!={'catalog','metadata','part_root'}:
                raise ValueError('unexpected request while opening the current root')
            out.update(sequence=s.sequence_number,admission_detail=stats(w))
        orders=['ins','nsi','sin','isn','sni','nis']
        for j,(name,c) in enumerate(cases.items()):
            text=statement(c['key'])
            controls={}
            for i in range(reps+1):
                paths={}
                order=orders[(i+j)%len(orders)]
                for task in order:
                    if task=='s' and large:continue
                    w.data.clear()
                    if task=='n':
                        if not i:
                            bound=Prepared(v,t,s,text,pipe)
                            z=bound.first
                        else:z=bound.run(v,t,s,text)
                        assert z['answer']==expected(c)
                        paths['ZeroDuck native']=record(w,z['ns'],z['sql_ns'],z['data_gets'],
                                                         z['data_bytes'],z['index_gets'],z['groups'])
                    else:
                        if not i:controls[task]=Shared(w,t,s,db,ref if task=='i' else None,inv,c)
                        paths.update(controls[task].run())
                assert controls['i'].masks==bound._plan.masks
                for field in ('data_gets','data_bytes','groups'):
                    assert paths['ZeroDuck native'][field]==paths['DuckDB shared'][field]
                if i:
                    assert all(r['GET']==r['data_gets'] and r['rx']==r['data_bytes']
                               and not r['HEAD'] and not r['index_gets'] for r in paths.values())
                out['queries'].append(dict(phase='warm' if i else 'first',case=name,order=order,paths=paths,
                                           count=c['count'],total=c['total'],key=c['key']))
                out['warm']=rollup(out)
                write(path,out)
            print(name,{k:round(v['ms']['p50'],2) for k,v in out['warm'][name].items()},flush=True)
        out['finished']=now()
        write(path,out)
        return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--r2',action='store_true')
    p.add_argument('--large',type=Path,help='private area of stage_bench.py, read-only large study')
    p.add_argument('--head',action='store_true',help='latest matching version after the large history study')
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--repeats',type=int,default=12)
    a=p.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    if not 1<=a.repeats<=30 or (a.large and not a.r2):p.error('invalid study parameters')
    if a.head and not a.large:p.error('--head requires --large')
    run_id=(a.large/'run').read_text().strip() if a.large else secrets.token_hex(8)
    with connect(run_id,local=not a.r2) as (w,_):run(w,a.save,a.repeats,a.large,head=a.head)
