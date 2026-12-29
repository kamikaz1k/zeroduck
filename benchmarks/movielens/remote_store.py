"""Read pinned objects, enforce ranges and meter the storage adapter.

The public endpoint belongs to DuckDB. A private endpoint, when used, is
restricted to a local Wrangler process with a genuine remote R2 binding.
There is no filesystem fallback on a live request.
"""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from hashlib import sha256
from http.client import HTTPConnection, HTTPSConnection, IncompleteRead, RemoteDisconnected
from threading import local, Barrier
from time import perf_counter_ns, sleep
from urllib.parse import urlsplit
import os
from remote_data import ORDERS_URL, ORDERS_ETAG, ORDERS_SHA, Part, Groups

class Transport:
    def __init__(self,sources,mode,workers,private=None):
        assert mode in ('local','public','r2') and 1<=workers<=12
        if mode=='public':
            assert len(sources)==1 and sources[0].sha==ORDERS_SHA and workers<=4
        if mode=='r2':assert private
        self.mode,self.private,self.workers=mode,private,workers
        self.sources=sources
        self.conn=local()
        self.connections=[]
        self.pool=ThreadPoolExecutor(max_workers=workers)
        self.meta={}
        self.gets=self.bytes=0
    def open(self):
        if self.mode=='local':return
        c=(HTTPSConnection(urlsplit(ORDERS_URL).hostname,timeout=25) if self.mode=='public'
           else HTTPConnection('127.0.0.1',self.private.port,timeout=60))
        c.connect()
        self.conn.c=c
        self.connections.append(c)
    def __enter__(self):
        barrier=Barrier(self.workers,timeout=40)
        def warm(_):
            barrier.wait()
            self.open()
        try:list(self.pool.map(warm,range(self.workers)))
        except BaseException:
            self.__exit__()
            raise
        return self
    def __exit__(self,*args):
        self.pool.shutdown(wait=True,cancel_futures=True)
        for c in self.connections:c.close()
    def get(self,part):
        o=self.sources[part.object]
        lo,hi=part.lo,part.hi
        assert 0<=lo<hi<=o.size
        if self.mode=='local':
            with o.path.open('rb') as f:
                f.seek(lo);data=f.read(hi-lo)
            return data,'local',0,0
        public=self.mode=='public'
        etag=ORDERS_ETAG if public else self.private.etags[o.key]
        path=urlsplit(ORDERS_URL).path if public else '/'+o.key
        headers={'Range':f'bytes={lo}-{hi-1}','If-Match':etag,'Accept-Encoding':'identity'}
        if not public:headers.update(self.private.headers)
        c=self.conn.c
        partial=0
        attempts=2 if public else 4
        for trial in range(attempts):
            try:
                c.request('GET',path,headers=headers)
                resp=c.getresponse()
                if not public and resp.status in (429,500,502,503,504) and trial+1<attempts:
                    # Include failed responses and backoff in the timed path.
                    # A range or version mismatch must never be retried.
                    partial+=len(resp.read())
                    c.close()
                    sleep(.5*(2**trial))
                    continue
                if resp.status!=206:raise RuntimeError(f'unexpected range response {resp.status}')
                if resp.getheader('Content-Range')!=f'bytes {lo}-{hi-1}/{o.size}' or resp.getheader('ETag')!=etag:
                    raise ValueError('immutable object changed or wrong range')
                assert resp.getheader('Content-Encoding','identity')=='identity'
                assert int(resp.getheader('Content-Length'))==hi-lo
                backend=resp.getheader('CF-Cache-Status','UNKNOWN') if public else resp.getheader('X-Storage')
                if not public:assert backend=='R2'
                data=resp.read()
                assert len(data)==hi-lo
                return data,backend,trial,partial
            except (RemoteDisconnected,ConnectionResetError,BrokenPipeError,TimeoutError,IncompleteRead) as ex:
                if isinstance(ex,IncompleteRead):partial+=len(ex.partial)
                c.close()
                if trial+1==attempts:raise
                sleep(.25*(2**trial))
        raise AssertionError()

    def fetch(self,parts):
        start=perf_counter_ns()
        results=list(self.pool.map(self.get,parts))
        wait=perf_counter_ns()-start
        attempts=len(parts)+sum(r[2] for r in results)
        size=sum(len(r[0])+r[3] for r in results)
        self.gets+=attempts
        self.bytes+=size
        stats=dict(gets=attempts,retry=attempts-len(parts),bytes=size,wait_ns=wait,
                   responses=dict(Counter(r[1] for r in results)))
        return [r[0] for r in results],stats

    def admit(self,indices,layout):
        parts=[]
        for i in indices:
            obj=self.sources[i]
            parts.extend((Part(i,0,4,b''),Part(i,obj.size-len(obj.footer),obj.size,b'')))
        blocks,report=self.fetch(parts)
        for j,i in enumerate(indices):
            h,t=blocks[2*j:2*j+2]
            assert h==b'PAR1' and t==self.sources[i].footer
            self.meta[i]=(h,t)
        self.layout=Groups(self.meta[0][1],layout.counts) if layout else None
        return report

    @contextmanager
    def project(self,folder,attempt,case,bits):
        indices=[idx for j,idx in enumerate(case.active) if bits>>j&1]
        assert indices and len(indices)==bits.bit_count()
        objects=[0] if self.layout else indices
        parts=([self.sources[0].spans[i] for i in indices] if self.layout else
               [part for idx in indices for part in self.sources[idx].spans])
        assert len(set(parts))==len(parts)
        blocks,stats=self.fetch(parts)
        paths={}
        try:
            for j,i in enumerate(objects):
                path=folder/f'q{attempt}-{j}.parquet'
                header,footer=self.meta[i]
                if self.layout:footer=self.layout.choose(indices)
                # Use fresh names, including when a prior trial chose the
                # same columns. No staged bytes survive into another read.
                with path.open('xb') as f:
                    paths[i]=path
                    f.write(header)
                    f.seek(self.sources[i].size-len(self.sources[i].footer))
                    f.write(footer)
            current=None
            try:
                for part,data in zip(parts,blocks,strict=True):
                    if part.object!=current:
                        if current is not None:os.close(fd)
                        current=None
                        fd=os.open(paths[part.object],os.O_WRONLY)
                        current=part.object
                    assert len(data)==part.hi-part.lo
                    assert os.pwrite(fd,data,part.lo)==len(data)
            finally:
                if current is not None:os.close(fd)
            # Verify all received chunks after stopping the query timer.
            # The object version, response shape and size were checked first.
            yield len(objects),stats
            assert all(sha256(data).digest()==p.sha for data,p in zip(blocks,parts,strict=True))
        finally:
            for path in paths.values():path.unlink(missing_ok=True)
