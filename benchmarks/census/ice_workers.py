"""Per-file ZeroLang workers, bounded staging, and one coverage-checking publisher.

Each worker owns one ZeroLang process. Network slots can be private or shared.
Only the publisher receives a write-capable object store. The data-plane
prototype uses local scratch shared by all workers. No distributed queue.
"""
from concurrent.futures import ThreadPoolExecutor,wait
from contextlib import ExitStack
from dataclasses import dataclass,asdict
from pathlib import Path
from queue import Queue
from tempfile import TemporaryDirectory
from threading import Lock
import shutil

from ice_catalog import check_table
from ice_guest import guest
from ice_handoff import inventory_hash
from ice_index import checked_build,file_spans,read_frames,runs,lists
from ice_limits import DEFAULT,CapacityError,directory,windowed,FRAME
from ice_pages import file_id,HEX
from ice_parts import delta,reconcile,root_id,validate_root
from ice_store import digest,dump,clock


@dataclass(frozen=True)
class Job:
    label:str
    task:str
    path:str
    groups:int
    rows:int


class Assignment:
    def __init__(self,t,s,n,added,removed,prior,budget=DEFAULT):
        if added.keys()&removed.keys():raise ValueError('conflicting changes')
        directory(added,budget)
        directory(removed,budget)
        self.label=digest(dump([1,root_id(t,s,n),digest(dump(prior)) if prior else None,
                                inventory_hash(added),inventory_hash(removed)]))
        self.tasks={}
        for p,f in added.items():
            if p!=f.file_path:raise ValueError('mismatched task path')
            job=Job(self.label,digest(dump([self.label,p,file_id(f)])),p,len(f.split_offsets),f.record_count)
            self.tasks[p]=job
        self.files=added
        self.budget=budget


@dataclass(frozen=True)
class Segment:
    start:int
    rows:tuple
    size:int
    sha:str|None


@dataclass(frozen=True)
class Reply:
    job:Job
    pieces:tuple
    check:str


def packet(job,pieces):
    return digest(dump([job.task,[asdict(i) for i in pieces]]))


def verify(job,reply):
    if (reply.job!=job or type(reply.job.groups) is not int or type(reply.job.rows) is not int
            or not reply.pieces or reply.check!=packet(job,reply.pieces)):
        raise ValueError('worker identity or output mismatch')
    cursor=total=0
    for m in reply.pieces:
        if (type(m.start) is not int or m.start!=cursor or type(m.size) is not int or
                not 1<=len(m.rows)<=30 or any(type(r) is not int or r<1 for r in m.rows) or
                not (m.size==0 and m.sha is None or
                     8<=m.size<FRAME and isinstance(m.sha,str) and HEX.fullmatch(m.sha))):
            raise ValueError('invalid or noncontiguous response')
        cursor+=len(m.rows)
        total+=sum(m.rows)
    if cursor!=job.groups or total!=job.rows:raise ValueError('incomplete row coverage')


class Results:
    """A job's verified receipt is made visible only after the last piece."""
    def __init__(self,assignment,parent=None):
        self.work=assignment
        self.lock=Lock()
        self.done={}
        self.reservations={}
        self.active=set()
        self.total=self.peak=0
        self.parent=parent

    def __enter__(self):
        self.tmp=TemporaryDirectory(prefix='zd-workers-',dir=self.parent)
        self.path=Path(self.tmp.name)
        return self

    def __exit__(self,*args):self.tmp.cleanup()

    def reserve(self,task,amount):
        with self.lock:
            if (self.total+amount>self.work.budget.staging
                    or shutil.disk_usage(self.path).free<(256<<20)+amount):
                raise CapacityError('worker staging budget exceeded')
            self.total+=amount
            self.peak=max(self.peak,self.total)
            self.reservations[task]=self.reservations.get(task,0)+amount

    def write(self,job,first,rows,body):
        if body is None:return Segment(first,tuple(rows),0,None)
        self.reserve(job.task,len(body))
        path=self.path/f'{job.task}-{first}'
        with path.open('xb') as f:
            if f.write(body)!=len(body):raise OSError('short stage write')
        return Segment(first,tuple(rows),len(body),digest(body))

    def accept(self,reply):
        job=self.work.tasks.get(reply.job.path)
        if not job:raise ValueError('unexpected response')
        verify(job,reply)
        with self.lock:
            prior=self.done.get(job.path)
            if prior and prior!=reply:raise ValueError('conflicting worker responses')
            if self.reservations.get(job.task,0)!=sum(p.size for p in reply.pieces):
                raise ValueError('staged byte mismatch')
            self.done[job.path]=reply

    def complete(self):
        if self.active or self.done.keys()!=self.work.tasks.keys():raise ValueError('missing worker result')
        for p,r in self.done.items():verify(self.work.tasks[p],r)

    def source(self,paths):
        self.complete()
        if len(paths)!=len(set(paths)) or set(paths)!=self.work.tasks.keys():raise ValueError('incorrect work set')
        for p in paths:
            r=self.done[p]
            for m in r.pieces:
                raw=None
                if m.sha is not None:
                    path=self.path/f'{r.job.task}-{m.start}'
                    if path.stat().st_size!=m.size:raise ValueError('bad piece size')
                    raw=path.read_bytes()
                    if digest(raw)!=m.sha:raise ValueError('damaged worker bytes')
                    for _ in lists(raw,m.rows):pass
                yield p,m.start,list(m.rows),raw

    def perform(self,w,job,engine,reads,*,fault=None):
        with self.lock:
            if self.work.tasks.get(job.path)!=job:raise ValueError('stale assignment')
            if job.path in self.done:return 'reused'
            if job.task in self.active:raise ValueError('task already running')
            self.active.add(job.task)
        try:
            f=self.work.files[job.path]
            if job.task!=digest(dump([self.work.label,job.path,file_id(f)])):
                raise ValueError('changed task file')
            obj,rows,spans=reads.layout(w,f,self.work.budget.per_file)
            pieces=[]
            for first,end in runs(spans):
                data=None
                if spans[first] is not None:
                    frames,_=read_frames(w,obj,spans[first:end],reads)
                    data=checked_build(engine,end-first,frames)
                pieces.append(self.write(job,first,rows[first:end],data))
                if fault=='partial':raise Retry('interrupted file')
            self.accept(Reply(job,tuple(pieces),packet(job,pieces)))
            if fault=='ack':raise Retry('lost worker acknowledgement')
            return 'built'
        finally:
            # The filenames are derived only from the immutable task ID.
            # A failing task can discard exactly its own unpublished temp files.
            with self.lock:
                if job.path not in self.done:
                    for f in self.path.glob(job.task+'-*'):f.unlink()
                    self.total-=self.reservations.pop(job.task,0)
                self.active.remove(job.task)


class Retry(Exception):pass


class FileReads:
    """One worker thread submits, the I/O pool only runs leaf operations.

    A common pool charges file discovery to the same limit as dictionaries.
    Keep the original private-pool path synchronous for HEAD and footer
    while that worker's dictionary threads are idle. Drain failed requests
    before admitting another file on this worker.
    """
    def __init__(self,pool,shared):
        self.pool,self.shared=pool,shared
        self.pending=[]

    def layout(self,w,f,limit):
        if self.shared:
            return self.pool.submit(file_spans,w,f,limit,partial=True).result()
        return file_spans(w,f,limit,partial=True)

    def submit(self,fn,span):
        # read_frames submits at most one window. Do not retain payloads
        # from earlier windows in a file with thousands of groups.
        self.pending=[f for f in self.pending if not f.done()]
        f=self.pool.submit(fn,span)
        self.pending.append(f)
        return f

    def __enter__(self):return self

    def __exit__(self,kind,*args):
        if kind is not None:
            for f in self.pending:f.cancel()
            wait([f for f in self.pending if not f.done()])
        self.pending.clear()


class Workers:
    def __init__(self,count,fan=4,*,shared=False):
        if count not in (1,2,4) or not 1<=fan<=16 or count*fan>32:
            raise CapacityError('worker or network concurrency')
        self.count,self.fan,self.shared=count,fan,shared
        self.available=Queue()

    def __enter__(self):
        self.stack=ExitStack()
        try:
            common=(self.stack.enter_context(ThreadPoolExecutor(max_workers=self.count*self.fan))
                    if self.shared else None)
            for i in range(self.count):
                engine=self.stack.enter_context(guest('build'))
                reads=common or self.stack.enter_context(ThreadPoolExecutor(max_workers=self.fan))
                self.available.put((i,engine,reads))
            self.pool=self.stack.enter_context(ThreadPoolExecutor(max_workers=self.count))
            return self
        except BaseException:
            self.stack.close()
            raise

    def __exit__(self,*args):self.stack.close()

    def run(self,w,results,*,faults=None,retries=1):
        start=clock()
        if not 0<=retries<=2:raise ValueError('retry limit')
        counters=[dict(files=0,groups=0,ns=0,retries=0,reused=0) for _ in range(self.count)]
        inputs=sorted(results.work.tasks.values(),key=lambda j:(-j.groups,j.path))
        if faults and not faults.keys()<=results.work.tasks.keys():raise ValueError('unknown worker fault')
        def one(job):
            i,engine,reads=self.available.get()
            before=clock()
            c=counters[i]
            try:
                for attempt in range(retries+1):
                    try:
                        fault=faults.get(job.path) if faults and not attempt else None
                        with FileReads(reads,self.shared) as io:
                            outcome=results.perform(w,job,engine,io,fault=fault)
                        c['files']+=1
                        c['groups']+=job.groups
                        c['reused']+=int(outcome=='reused')
                        return
                    except Retry:
                        if attempt==retries:raise
                        c['retries']+=1
            finally:
                c['ns']+=clock()-before
                self.available.put((i,engine,reads))
        # Drain all running writers before leaving their scratch lifetime.
        errors=[]
        def guarded(job):
            try:one(job)
            except Exception as exc:return exc
        for exc in windowed(self.pool,guarded,inputs,self.count*2):
            if exc is not None:errors.append(exc)
        if errors:raise errors[0]
        results.complete()
        elapsed=clock()-start
        groups=sum(j.groups for j in inputs)
        return dict(workers=self.count,fan=self.fan,shared=self.shared,ns=elapsed,tasks=len(inputs),groups=groups,
                    groups_per_second=1e9*groups/elapsed,staged=results.total,peak=results.peak,
                    distribution=counters)


def plan(t,s,writer):
    """Caller must supply the authoritative catalog pin and an admitted parent."""
    check_table(t)
    if t.current_snapshot()!=s or not writer.packed:raise ValueError('worker target mismatch')
    if writer.base:validate_root(writer.prior,t,writer.base,writer.n,writer.budget)
    elif writer.prior is not None:raise ValueError('orphaned parent')
    plus,minus,hops=delta(t,writer.base,s,budget=writer.budget)
    jobs=Assignment(t,s,writer.n,plus,minus,writer.prior,writer.budget)
    return jobs,minus,hops


def assemble(wr,t,s,results):
    # Independently derive the assignment, never accept a worker-provided
    # roster or an event's list of mutated files as proof of coverage.
    wanted,minus,hops=plan(t,s,wr)
    if results.work.label!=wanted.label or results.work.tasks!=wanted.tasks:
        raise ValueError('wrong snapshot or task assignment')
    results.complete()
    doc,report=reconcile(wr.w,t,s,wr.n,wanted.files,minus,wr.prior,wr.folder,
                         source=results.source,budget=wr.budget,packed_layout=True,publish=False,
                         with_lists=wr.with_lists)
    return doc,dict(hops=hops,**report)


def finish(wr,t,s,results,ticket):
    from ice_fence import seal,install
    doc,report=assemble(wr,t,s,results)
    seal(wr.w,t,s,wr.n,ticket,results.work.label,doc,wr.budget)
    confirmed=install(wr.w,t,s,wr.n,wr.budget)
    if confirmed!=doc:raise ValueError('unexpected winner')
    wr.base,wr.prior=s,confirmed
    return report
