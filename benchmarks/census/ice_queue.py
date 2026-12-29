"""Bound writer backlog by reconciling from the last verified Iceberg root.

Events identify snapshots. They never carry file deltas and an acknowledged
event never implies the root for that event was published. Only a successful
ticket does. Readers use the root for their pinned snapshot or search any
uncovered immutable files, independently of the state of this queue.
"""
from dataclasses import dataclass
from threading import Condition,Event,Thread
from ice_catalog import descriptors
from ice_index import advance
from ice_limits import DEFAULT
from ice_pages import open_root,update
from ice_store import clock

class Superseded(Exception):
    """The pending snapshot was replaced by a newer request."""

class Receipt:
    def __init__(self,sequence):
        self.sequence=sequence
        self.queued=clock()
        self.started=None
        self._done=Event()
    def finish(self,value=None,error=None):
        self.ended=clock()
        self._value=value
        self._error=error
        self._done.set()
    def result(self,timeout=None):
        if not self._done.wait(timeout):raise TimeoutError('still waiting for index writer')
        if self._error:raise self._error
        return self._value

class Latest:
    """One worker and one replaceable pending target. Submit does no I/O."""
    def __init__(self,apply):
        self.apply=apply
        self.lock=Condition()
        self.closed=False
        self.high=0
        self.uid=self.target=self.current=self.pending=None
        self.ok=self.failed=self.coalesced=self.peak=0
        self.worker=Thread(target=self._loop,name='snapshot-writer')
        self.worker.start()

    def submit(self,table,snap):
        uid=str(table.metadata.table_uuid)
        sequence=snap.sequence_number
        with self.lock:
            if self.closed:raise RuntimeError('writer already closed')
            if self.uid is not None and uid!=self.uid:raise ValueError('wrong table')
            if sequence<self.high or sequence<1:raise ValueError('stale snapshot')
            if sequence==self.high:
                if self.target!=snap.snapshot_id:raise ValueError('conflicting sequence')
                for job in (self.pending,self.current):
                    if job and job[1].snapshot_id==self.target:return job[2]
                # Retrying a failed readback is allowed. A successful
                # duplicate is acknowledged without a second publication.
                if self.completed is not None:return self.completed
            self.uid=uid
            self.high=sequence
            self.target=snap.snapshot_id
            self.completed=None
            if self.pending:
                self.coalesced+=1
                self.pending[2].finish(error=Superseded(sequence))
            receipt=Receipt(sequence)
            self.pending=table,snap,receipt
            self.peak=max(self.peak,1+int(self.current is not None))
            self.lock.notify()
            return receipt

    def _loop(self):
        while True:
            with self.lock:
                self.lock.wait_for(lambda:self.pending or self.closed)
                if not self.pending:return
                self.current,self.pending=self.pending,None
                t,s,receipt=self.current
                receipt.started=clock()
            error=result=None
            try:result=self.apply(t,s)
            except Exception as exc:error=exc
            with self.lock:
                if error is None:
                    self.ok+=1
                    if receipt.sequence==self.high:self.completed=receipt
                else:self.failed+=1
                self.current=None
                receipt.finish(result,error)
            del t,s,receipt,result,error

    def metrics(self):
        with self.lock:
            return dict(peak=self.peak,published=self.ok,failed=self.failed,
                        coalesced=self.coalesced,running=int(bool(self.current)),pending=int(bool(self.pending)))

    def close(self):
        with self.lock:
            self.closed=True
            self.lock.notify()
        self.worker.join()
    def __enter__(self):return self
    def __exit__(self,*_):self.close()

@dataclass(frozen=True)
class Checkpoint:
    snapshot:object
    files:dict
    root:dict

class Writer:
    """Advance only after reopening a complete, correctly identified root."""
    def __init__(self,w,engine,folder,*,budget=DEFAULT,namespace='index',fan=10,source=None):
        self.w=w
        self.engine=engine
        self.folder=folder
        self.budget=budget
        self.fan=fan
        self.namespace=namespace
        self.source=source
        self.checkpoint=None

    def restore(self,t,s,*,namespace=None):
        files,_=descriptors(t,s)
        self._adopt(t,s,files,namespace)

    def _adopt(self,t,s,files,namespace=None):
        doc=open_root(self.w,t,s,files,namespace=namespace or self.namespace,budget=self.budget)
        self.checkpoint=Checkpoint(s,files,doc)

    def __call__(self,t,s):
        last=self.checkpoint
        if t.snapshot_by_id(s.snapshot_id)!=s:raise ValueError('unknown snapshot')
        if last:
            if last.root['identity']['uuid']!=str(t.metadata.table_uuid):raise ValueError('wrong table')
            if s.sequence_number<=last.snapshot.sequence_number:raise ValueError('out of order snapshot')
            files,hops=advance(t,last.snapshot,last.files,s)
        else:
            files,_=descriptors(t,s)
            hops=0
        opts=dict(fan=self.fan,budget=self.budget,namespace=self.namespace,source=self.source)
        result=update(self.w,t,s,files,last.root if last else None,self.engine,self.folder,**opts)
        self._adopt(t,s,files)
        return dict(sequence=s.sequence_number,hops=hops,files=len(files),**result)
