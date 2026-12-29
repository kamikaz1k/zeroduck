"""Separate worker throughput from serial folding, remote traffic and setup.

The same 45 physical 3.60 GB output files form one work unit. Each repetition
builds every key list from Parquet and constructs a fresh private, in-memory
index. Never publishes an experimental root into the producer's namespace.
"""
import argparse,hashlib,os,time
from collections import Counter,defaultdict,deque
from contextlib import ExitStack
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import median
from threading import Lock
from types import SimpleNamespace as NS
import pyarrow.parquet as pq
from common import now,read,write,progress_message
from guard_scale import Store
from ice_catalog import OneTable,descriptors
from ice_guest import guest,page_session
from ice_index import first_page,sha
from ice_limits import DEFAULT
from ice_store import Object,connect,clock,dump,digest
from ice_workers import Workers,Results,Assignment
from ice_parts import DirectoryCache,PartitionReader,File,reconcile,open_directory
from live_roles import stats,total,ReadWire


class PreparedInputs:
    """Pin verified descriptors outside timing. Each query really reads the requested bytes."""
    def __init__(self,area,order):
        self.folder=area/'closed'
        self.files={}
        self.data=defaultdict(Counter)
        self.lock=Lock()
        self.versions={}
        for name in order:
            path=self.folder/name
            with path.open('rb') as f:
                v=os.fstat(f.fileno())
                if hashlib.file_digest(f,'sha256').hexdigest()!=name:raise ValueError('changed prepared file')
            m=pq.read_metadata(path)
            p='file://local/'+name+'.parquet'
            self.files[p]=File(p,v.st_size,m.num_rows,tuple(first_page(m.row_group(j).column(0))
                                                   for j in range(m.num_row_groups)))
            self.versions[p]=(v.st_ino,v.st_size,v.st_mtime_ns)
    def head(self,p):
        with self.lock:self.data['file_head']['HEAD']+=1
        return Object(p,self.files[p].file_size_in_bytes,sha(p),sha(p))
    def span(self,obj,a,b,kind):
        with (self.folder/obj.sha).open('rb') as f:
            v=os.fstat(f.fileno())
            if (v.st_ino,v.st_size,v.st_mtime_ns)!=self.versions[obj.key]:raise ValueError('changed input')
            data=os.pread(f.fileno(),b-a,a)
        if len(data)!=b-a or not 0<=a<b<=obj.size:raise ValueError('short input')
        with self.lock:self.data[kind].update(GET=1,rx=len(data))
        return data
    def stats(self):
        with self.lock:return {k:dict(v) for k,v in self.data.items()}


class Study:
    def __init__(self,options,stack):
        self.args=options
        self.area,self.saved=options.area,options.save
        initial=read(self.area/'result.json',None)
        meta=read(self.area/'outputs.json',None)
        assert initial['large'] and initial['finished'] and len(meta['order'])==45
        self.hits=meta['hits']
        begin=clock()
        if options.r2:
            w,_=stack.enter_context(connect((self.area/'run').read_text().strip()))
            self.src=ReadWire(w.ep,w.run,w.base.split('/')[2])
            t=OneTable(self.src).load_table()
            s=next(x for x in t.metadata.snapshots if x.sequence_number==2)
            files=descriptors(t,s)[0]
        else:
            self.src=PreparedInputs(self.area,meta['order'])
            files=self.src.files
            t=NS(metadata=NS(table_uuid='local-closed-files'))
            s=NS(snapshot_id=2002,sequence_number=2,manifest_list='prepared-2',
                 summary={'total-data-files':len(files),'total-records':initial['rows'],
                          'total-files-size':initial['output_bytes']})
        assert {sha(p) for p in files}==set(meta['order'])
        assert len(files)==initial['output_files'] and sum(f.record_count for f in files.values())==initial['rows']
        assert sum(f.file_size_in_bytes for f in files.values())==initial['output_bytes']
        self.t,self.s,self.files=t,s,files
        self.out=dict(at=now(),source='R2' if options.r2 else 'prepared local',
                      method='independent ZeroLang processes in one offline VM, controller on one Mac, in-memory publication and probes. Per-file scratch shared by the workers.',
                      files=len(files),rows=initial['rows'],bytes=initial['output_bytes'],groups=initial['output_groups'],
                      catalog=total(stats(self.src)),setup_ns=clock()-begin,builds=[],load=[])
        self.folder=stack.enter_context(guest('post'))
        self.proc=stack.enter_context(page_session())
        self.pool={i:stack.enter_context(Workers(i,options.limit//i if options.limit else options.fan))
                   for i in options.workers}
        self.out['concurrency']={i:i*self.pool[i].fan for i in self.pool}
        self.fingerprint=None

    def once(self,n,*,pool=None,meter=None):
        source=self.src
        source.data.clear()
        start=clock()
        jobs=Assignment(self.t,self.s,32,self.files,{},None)
        store=Store()
        with Results(jobs) as ready:
            workers=pool if pool is not None else self.pool[n]
            data=workers.run(source if meter is None else meter,ready)
            built=clock()
            # Independent of the work label and location. Equal bits, row
            # counts and group boundaries on local and remote files.
            receipt=digest(dump([[sha(p),[[m.start,m.rows,m.sha] for m in r.pieces]]
                                 for p,r in sorted(ready.done.items())]))
            if not self.fingerprint:self.fingerprint=receipt
            assert self.fingerprint==receipt
            doc,report=reconcile(store,self.t,self.s,32,self.files,{},None,self.folder,source=ready.source,
                                 budget=DEFAULT,packed_layout=True)
            assert open_directory(store,self.t,self.s,32,DEFAULT,packed=True)==doc
            published=clock()
            c=DirectoryCache.for_guest(self.proc,adaptive=True)
            try:
                view=PartitionReader(store,self.t,self.s,32,c,doc)
                assert {sha(p):v for p,v in view.lookup(6975).masks.items()}==self.hits
                assert not view.lookup(22301).masks
            finally:c.pages.close()
        elapsed=clock()-start
        m=stats(source)
        assert m['dictionary']['GET']>=self.out['groups'] and m['dictionary']['rx']>=89962251
        assert data['groups']==self.out['groups']
        return dict(at=now(),n=n,elapsed_ns=elapsed,build=data,proof=receipt,
                    serial_ns=published-built,through_publication_ns=published-start,
                    rate=1e9*data['groups']/elapsed,traffic=m,objects=len(store.blobs),
                    bytes=sum(obj.size for obj,_ in store.blobs.values()),summary=report)

    def save(self):
        out=self.out
        out['summary']={}
        for n in self.pool:
            rows=[r for r in out['builds'] if r['n']==n]
            if not rows:continue
            s=lambda key:median(x[key] for x in rows)
            out['summary'][str(n)]=dict(samples=len(rows),build_s=median(r['build']['ns'] for r in rows)/1e9,
                 worker_rate=median(r['build']['groups_per_second'] for r in rows),serial_s=s('serial_ns')/1e9,
                 elapsed_s=s('elapsed_ns')/1e9,throughput=s('rate'),
                 payload=median(total(r['traffic'])['rx'] for r in rows))
        write(self.saved,out)

    def build(self):
        order=self.args.workers
        for i in range(self.args.repeats):
            for n in order:
                print(now(),'trial',i+1,'workers',n,flush=True)
                row=self.once(n)
                self.out['builds'].append(row)
                self.save()
                print(now(),self.out['summary'][str(n)],flush=True)
            order=order[1:]+order[:1]

    def continuous(self):
        """Two balanced pairs of triples, with no idle gap between jobs."""
        blocks=[]
        self.out['blocks']=blocks
        for i,n in enumerate((1,4,4,1)):
            message=f'Continuous builds · block {i+1} of 4 · {n} worker'+('' if n==1 else 's')
            print(now(),message,flush=True)
            if self.args.progress:progress_message(message)
            # Only the measurements themselves are inside the block clock.
            start=clock()
            rows=[self.once(n) for _ in range(3)]
            end=clock()
            blocks.append(dict(workers=n,ns=end-start,groups=len(rows)*self.out['groups']))
            self.out['builds'].extend(rows)
            self.save()
            print(now(),'block rate',blocks[-1]['groups']*1e9/(end-start),'groups/s',flush=True)

    def load(self,interval,jobs,workers):
        # Open-loop timestamps do not depend on completion. At most one
        # running and two waiting jobs. An overflow is explicitly rejected.
        pending=deque()
        report=dict(interval_s=interval,offered=jobs,workers=workers,rejected=0,completed=[],queue=[],
                    dispatch_delay_ns=[])
        self.out['load'].append(report)
        def service(due):
            t=clock()
            run=self.once(workers)
            end=clock()
            return dict(wait_s=(t-due)/1e9,wall_s=(end-t)/1e9,lag_s=(end-due)/1e9,
                        worker_s=run['build']['ns']/1e9,serial_s=run['serial_ns']/1e9,
                        bytes=total(run['traffic'])['rx'],proof=run['proof'],io=total(run['traffic']))
        def finish():
            row=pending.popleft().result()
            report['completed'].append(row)
            self.save()
        cadence=f'Every {interval} s' if interval else 'Simultaneous'
        print(now(),'load',interval,'s',jobs,'arrivals',workers,'workers',flush=True)
        with ThreadPoolExecutor(max_workers=1) as scheduler:
            origin=clock()
            for i in range(jobs):
                due=origin+int(interval*1e9)*i
                remaining=(due-clock())/1e9
                if remaining>0:time.sleep(remaining)
                while pending and pending[0].done():finish()
                report['dispatch_delay_ns'].append(clock()-due)
                report['queue'].append(len(pending))
                if len(pending)>=3:report['rejected']+=1
                else:pending.append(scheduler.submit(service,due))
                if self.args.progress and (interval or i+1==jobs):
                    progress_message(f"{cadence} · received {i+1} of {jobs} jobs · "
                                     f"{len(pending)} active or queued · {report['rejected']} refused at arrival")
            while pending:finish()
        report['drain_s']=(clock()-due)/1e9
        report['achieved_groups_s']=len(report['completed'])*self.out['groups']/((clock()-origin)/1e9)
        report['max_lag_s']=max(r['lag_s'] for r in report['completed'])
        report['io']=total({i:r['io'] for i,r in enumerate(report['completed'])})
        if len(report['completed'])+report['rejected']!=jobs:raise ValueError('unaccounted arrival')
        self.save()
        print(now(),'queue',report['queue'],'drain',report['drain_s'],'s',flush=True)
        if self.args.progress:
            progress_message(f"{cadence} · {len(report['completed'])} of {jobs} finished · "
                             f"worst lag {report['max_lag_s']:.1f} seconds")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--area',type=Path,required=True)
    p.add_argument('--save',type=Path,required=True)
    p.add_argument('--r2',action='store_true')
    p.add_argument('--workers',nargs='+',type=int,default=[1,2,4])
    p.add_argument('--repeats',type=int,default=3)
    p.add_argument('--fan',type=int,default=4)
    p.add_argument('--limit',type=int,choices=[4,8,12,16],help='fix aggregate dictionary concurrency')
    p.add_argument('--load',type=int,nargs='*',default=[])
    p.add_argument('--continuous',action='store_true',help='two balanced pairs of uninterrupted three-job blocks')
    p.add_argument('--arrivals',type=int,default=4)
    p.add_argument('--progress',action='store_true',help='show arrival counts on the dashboard')
    a=p.parse_args()
    if a.save.exists():raise FileExistsError(a.save)
    if (not 1<=a.repeats<=6 or not 1<=a.arrivals<=10 or any(k not in (1,2,4) for k in a.workers)
            or len(set(a.workers))!=len(a.workers) or any(i<0 or i>120 for i in a.load)):
        p.error('invalid bounded workload')
    if a.continuous and (a.workers!=[1,4] or a.repeats!=3 or a.load or a.limit!=16):
        p.error('continuous requires --workers 1 4 --limit 16 --repeats 3 with no arrivals')
    with ExitStack() as stack:
        bench=Study(a,stack)
        if a.continuous:bench.continuous()
        else:bench.build()
        for interval in a.load:bench.load(interval,a.arrivals,max(a.workers))
        bench.out['finished']=now()
        bench.save()


if __name__=='__main__':main()
