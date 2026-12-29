"""Private study roles. Independent catalog IO, memories, guests and clocks.

The supervisor sends event identities, not inventories, selections or keys
to the writer. An optional injected crash is always at the publication
boundary. No data, catalog or transport secret is mounted in a reader VM.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from dataclasses import asdict
from pathlib import Path
import json,os,selectors,subprocess,sys,traceback

from common import NODE,manifest
from guest import MACHINE,server
from ice_catalog import OneTable,check_table,parent_of,require_ancestor
from ice_guest import guest,page_session
from ice_inflight import ReadWire,JoinedReadWire
from ice_limits import CapacityError
from ice_parts import DirectoryCache,PartitionReader,Writer,key_for,scan_inventory
from ice_queue import Latest
from ice_sql import selective
from ice_store import Wire,clock
from r2_private import Endpoint


def stats(w):
    return {k:{t:x.get(t,0) for t in ('GET','PUT','HEAD','rx','tx','miss','retries','failed','joined') if x.get(t)}
            for k,x in w.stats().items()}


def total(charges):
    return {k:sum(x.get(k,0) for x in charges.values()) for k in ('GET','PUT','HEAD','rx','tx','miss','retries','failed')}


def event_key(ev):
    # JSON floats and booleans can compare equal to Python integers. Reject
    # them before looking up a handle or consuming a prepared snapshot.
    if (not isinstance(ev,(list,tuple)) or len(ev)!=3 or type(ev[0])!=str or not ev[0] or
            type(ev[1])!=str or not ev[1].isascii() or not ev[1].isdigit() or
            len(ev[1])>19 or ev[1]!=str(int(ev[1])) or int(ev[1])>2**63-1 or
            type(ev[2])!=int or not 0<ev[2]<=2**63-1):
        raise ValueError('malformed snapshot event')
    return tuple(ev)


def snapshot(t,event):
    event_key(event)
    check_table(t)
    if event[0]!=str(t.metadata.table_uuid):raise ValueError('wrong table event')
    s=t.snapshot_by_id(int(event[1]))
    if s is None or s.sequence_number!=event[2]:raise ValueError('unknown event')
    return s


def event(t,s=None):
    s=s or t.current_snapshot()
    return [str(t.metadata.table_uuid),str(s.snapshot_id),s.sequence_number]


def checkpoint(t,s,writer,depth=32):
    """Only walk direct ancestors. No listing, mutable latest or foreign branch."""
    for _ in range(depth):
        try:
            writer.restore(t,s)
            return s
        except FileNotFoundError:
            if s.parent_snapshot_id is None:return None
            s=parent_of(t,s)
            if s is None:break
    raise ValueError('no retained checkpoint within restart budget')


class Interrupted(Exception):pass


class PublicationWire(Wire):
    fault=None
    def put(self,path,body,kind,previous=None,identical=False):
        if kind=='part_root' and self.fault=='before':
            self.fault=None
            raise Interrupted('before')
        obj=super().put(path,body,kind,previous,identical)
        if kind=='part_root' and self.fault=='after':
            self.fault=None
            raise Interrupted('after')
        return obj


class Publisher:
    def __init__(self,w,stack):
        self.w=w
        engine=stack.enter_context(guest('build'))
        folder=stack.enter_context(guest('post'))
        self.writer=Writer(w,engine,folder,packed=True)
        self.queue=stack.enter_context(Latest(self.writer))
    def apply(self,ev,*,fault=None,draft=None,adopt=False,overlap=False):
        if overlap and draft is not None and not (fault or adopt):
            from ice_handoff import fetch_draft
            with ThreadPoolExecutor(max_workers=1) as io:
                pending=io.submit(fetch_draft,self.writer,draft)
                return self._apply(ev,draft=draft,pending=pending)
        return self._apply(ev,fault=fault,draft=draft,adopt=adopt)

    def _apply(self,ev,*,fault=None,draft=None,adopt=False,pending=None):
        w=self.w
        t=OneTable(w).load_table()
        s=snapshot(t,ev)
        # Validate the branch before mutating the in-memory checkpoint, including
        # cold starts where a foreign snapshot might already have a valid root.
        require_ancestor(t,t.current_snapshot(),s,budget=self.writer.budget)
        recovered=None
        if adopt:
            if s!=t.current_snapshot() or (self.writer.base and s.sequence_number<=self.writer.base.sequence_number):
                raise ValueError('bad admission checkpoint')
            self.writer.restore(t,s)
            return dict(status='adopted',sequence=s.sequence_number)
        if self.writer.base is None:
            base=checkpoint(t,s,self.writer)
            if base:recovered=base.sequence_number
        base=self.writer.base
        if base and s.sequence_number<=base.sequence_number:
            if s==base:return dict(status='restored' if recovered else 'duplicate',sequence=base.sequence_number)
            # Confirm it is an ancestor, not an unrelated snapshot.
            require_ancestor(t,base,s,budget=self.writer.budget)
            return dict(status='stale',sequence=base.sequence_number)
        if t.current_snapshot()!=s:raise ValueError('reconcile current head before publishing')
        w.fault=fault
        try:
            if draft is not None:
                from ice_handoff import publish
                result=publish(self.writer,t,s,draft,pending=pending)
            else:result=self.queue.submit(t,s).result(1800)
            return dict(status='published',recovered=recovered,build=result)
        except Interrupted as exc:
            if self.writer.base!=base:raise ValueError('advanced after failed write')
            return dict(status='interrupted-'+str(exc),sequence=base.sequence_number if base else 0)


class Subscriber:
    # Per single-threaded study actor. Never evict an in-use snapshot to
    # make space for a newer one. The caller must release pins explicitly.
    max_pins=32

    def admit(self,key):
        if len(self.views)>=self.max_pins and key not in self.views:
            raise CapacityError('release an older pin before opening another snapshot')

    def __init__(self,w,stack):
        self.w=w
        self.views={}
        self.prefetched=None
        self.cache=DirectoryCache.for_guest(stack.enter_context(page_session()),adaptive=True)
        stack.callback(self.cache.pages.close)
        self.db=stack.enter_context(server(manifest(),'remote' if NODE else 'local'))
    def pin(self,ev,allow_lag):
        # Old handles remain usable until explicitly released. Only an absent
        # root can fall back. Integrity errors never become an empty answer.
        w=self.w
        pending,self.prefetched=self.prefetched,None
        key=event_key(ev)
        if key in self.views:return self.views[key]
        self.admit(key)
        if pending and pending[0]==key:
            _,t,s=pending
        else:
            t=OneTable(w).load_table()
            s=snapshot(t,ev)
        try:view=PartitionReader.open(w,t,s,self.cache,packed=True)
        except FileNotFoundError:
            if not allow_lag:raise
            parent=s
            for _ in range(32):
                parent=parent_of(t,parent)
                if not parent:break
                old=self.views.get(tuple(event(t,parent)))
                if old:return t,s,old[2].follow(t,s)
            return t,s,None
        self.views[key]=pin=(t,s,view)
        return pin
    def apply(self,ev,*,case=None,full=False,allow_lag=False,sql=True,release=False,reset=False,prepare=False):
        w=self.w
        if release:
            if prepare or reset:raise ValueError('cannot combine release with prepare or reset')
            key=event_key(ev)
            if self.prefetched and self.prefetched[0]==key:self.prefetched=None
            self.views.pop(key,None)
            return dict(status='released')
        if reset:
            event_key(ev)
            self.prefetched=None
            self.views.clear()
            self.cache.clear()
        if prepare:
            # A single-use hint for one pinned version. It carries no index data.
            self.prefetched=None
            self.admit(event_key(ev))
            t=OneTable(w).load_table()
            s=snapshot(t,ev)
            self.prefetched=(tuple(ev),t,s)
            return dict(status='prepared',sequence=s.sequence_number,traffic=stats(w))
        if case is None:raise ValueError('lookup needs a case')
        start=clock()
        t,s,v=self.pin(ev,allow_lag)
        if v is None:
            files,_=scan_inventory(t,s,self.cache.budget)
            indexed=None
            masks={p:(1<<len(f.split_offsets))-1 for p,f in files.items()}
        else:
            indexed=v.lookup(case['key'])
            masks=indexed.masks
        verified=clock()
        result=dict(status=indexed.coverage if indexed else 'scan',sequence=s.sequence_number,
                    matched={p.split('/')[-1][:-8]:hex(m) for p,m in masks.items()},
                    lookup_ns=verified-start,index=stats(w),groups=sum(m.bit_count() for m in masks.values()),
                    partitions=len(indexed.candidates) if indexed else None)
        if sql:
            def measure(call):
                w.data.clear()
                began=clock()
                out=call()
                return dict(ns=clock()-began,groups=out['groups'],gets=out['gets'],
                            volume=out['volume'],sql=out['sql'],traffic=stats(w))
            if indexed:result['indexed']=measure(lambda:indexed.query(w,self.db,s,case))
            if full or not indexed:
                result['scan']=measure(lambda:selective(w,self.db,s,
                    scan_inventory(t,s,self.cache.budget)[0] if indexed else files,case,{},'scan'))
        return result


def serve():
    args=json.loads(sys.stdin.readline())
    role=args['role']
    reader=JoinedReadWire if args.get('share_metadata') else ReadWire
    wire=(PublicationWire if role=='publisher' else reader)(
        Endpoint(**args['endpoint']),args['run'],args['bucket'])
    kernel=subprocess.check_output(['container','exec',MACHINE,'cat','/proc/sys/kernel/random/boot_id'],text=True).strip()
    with ExitStack() as stack:
        if args.get('early') and role!='publisher':
            from early_study import Arrivals
            worker=Arrivals(wire,stack)
        else:worker=(Publisher if role=='publisher' else Subscriber)(wire,stack)
        print(json.dumps(dict(ready=role,kernel=kernel)),flush=True)
        for line in sys.stdin:
            req=json.loads(line)
            if req.get('exit'):return
            wire.data.clear()
            begin=clock()
            try:
                result=worker.apply(**req)
                if role=='publisher':result['traffic']=stats(wire)
                result['ns']=clock()-begin
            except Exception as exc:
                traceback.print_exc(file=sys.stderr,limit=8)
                print(json.dumps(dict(error=type(exc).__name__)),flush=True)
                return
            print(json.dumps(result),flush=True)


class Actor:
    """The local supervisor only carries small JSON test messages over pipes."""
    def __init__(self,w,role,*,isolated=True,early=False,share_metadata=False):
        if role not in ('reader-a','reader-b','publisher'):raise ValueError('bad role')
        self.role=role
        env=dict(os.environ,ZERODUCK_TEST_NODE=role if isolated and role!='publisher' else '',CENSUS_SILENT='1')
        self.proc=subprocess.Popen([sys.executable,'-u',str(Path(__file__).resolve())],env=env,
            stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        try:
            self.send(dict(role=role,early=early,share_metadata=share_metadata,endpoint=asdict(w.ep),
                           run=w.run,bucket=w.base.split('/')[2]))
            reply=self.receive(90)
            if reply.get('ready')!=role:raise RuntimeError('role not ready')
            self.kernel=reply['kernel']
        except BaseException:
            self.close()
            raise
    def send(self,req):
        self.proc.stdin.write(json.dumps(req)+'\n')
        self.proc.stdin.flush()
    def receive(self,timeout):
        with selectors.DefaultSelector() as sel:
            sel.register(self.proc.stdout,selectors.EVENT_READ)
            if not sel.select(timeout):raise TimeoutError(self.role)
        while True:
            line=self.proc.stdout.readline()
            if not line:raise RuntimeError(f'{self.role} exited')
            if line.startswith('{'):break
            if not line.startswith('Iceberg '):raise ValueError('unexpected role output')
        result=json.loads(line)
        if 'error' in result:raise RuntimeError(self.role+' failed: '+result['error'])
        return result
    def call(self,ev,**kwargs):
        self.send(dict(ev=ev,**kwargs))
        return self.receive(2000)
    def close(self):
        if self.proc.poll() is None:
            try:
                self.send({'exit':True})
                self.proc.wait(timeout=45)
            except (BrokenPipeError,subprocess.TimeoutExpired):
                if self.proc.poll() is None:self.proc.terminate()
                self.proc.wait(timeout=15)
        self.proc.stdin.close()
        self.proc.stdout.close()
    def __enter__(self):return self
    def __exit__(self,kind,*_):
        self.close()
        if kind is None and self.proc.returncode:raise RuntimeError(self.role+' shutdown')


def both(readers,ev,**opts):
    def run(actor):
        result=actor.call(ev,**opts)
        result['observed']=clock()
        return result
    with ThreadPoolExecutor(max_workers=2) as pool:
        return list(pool.map(run,readers))


if __name__=='__main__':serve()
