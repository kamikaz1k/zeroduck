"""Framing for the experimental SQL guest. Never parse SQL in the relay."""
from contextlib import contextmanager
from itertools import islice
from struct import Struct,pack,unpack
from uuid import UUID
import os,selectors,subprocess

from common import SHARED
from guest import MACHINE
from ice_limits import CapacityError,DEFAULT
from native_pack import check

PLAN='/inputs/census/native/planner'
WITNESS='/inputs/census/native/schema.parquet'
LIMIT=16384
HEAD=Struct('<II')
BOUND=Struct('<ii')
SLOT=Struct('<QII')
GROUP=Struct('<5Q')
RANGE=Struct('<3Q')


def identity(doc):
    return UUID(doc['uuid']).bytes+pack('<QQ',int(doc['snapshot']),doc['sequence'])+bytes.fromhex(doc['manifest'])


class Rejected(ValueError):
    """Unsupported query, invalid snapshot or resource limit. Never zero hits."""


class Session:
    def __init__(self,proc,sql):
        self.proc=proc
        self.sql=sql
        self.closed=False
        self.key,self.projection=unpack('<iI',self.receive(8))
        if self.projection not in (1,2,3):raise Rejected('bad projection')
    def receive(self,size):
        result=bytearray()
        with selectors.DefaultSelector() as selector:
            selector.register(self.proc.stdout,selectors.EVENT_READ)
            while len(result)<size:
                if not selector.select(60):raise TimeoutError('native protocol deadline')
                buf=os.read(self.proc.stdout.fileno(),size-len(result))
                if not buf:raise Rejected('incomplete or rejected native plan')
                result.extend(buf)
        return result
    def send(self,raw):
        if self.closed:raise RuntimeError('planner already finished')
        try:
            self.proc.stdin.write(raw)
            self.proc.stdin.flush()
        except BrokenPipeError as exc:raise Rejected('planner closed the request') from exc
    def pin(self,target,ancestor,root,groups,*,budget=DEFAULT,flags=0):
        raw=b''.join(identity(d) for d in (target,ancestor,root))
        if len(raw)!=192:raise Rejected('bad snapshot descriptor')
        self.send(raw+pack('<4Q',root['field']|flags<<32,groups,budget.data,budget.reads))
        lag,=unpack('<Q',self.receive(8))
        if lag>1:raise Rejected('bad coverage state')
        return bool(lag)
    def select(self,op,records):
        """Pass every candidate to the guest. Payloads are opaque to the relay."""
        layout=BOUND if op==2 else SLOT
        rows=iter(records)
        while True:
            items=list(islice(rows,LIMIT))
            if not items:return
            raw=b''.join(layout.pack(*fields) for fields,payload in items)
            self.send(HEAD.pack(op,len(items))+raw)
            for keep,(_,payload) in zip(self.receive(len(items)),items,strict=True):
                if keep>1:raise Rejected('invalid selection')
                if keep:yield payload
    def policy(self,uncovered,rate,wait,remaining):
        self.send(HEAD.pack(5,1)+pack('<QIII12x',uncovered,rate,wait,remaining))
        ms,=unpack('<Q',self.receive(8))
        if ms:
            if ms!=wait or ms>=remaining:raise Rejected('bad wait budget')
            self.closed=True
        return ms
    def plan(self,files,budget=DEFAULT):
        """Frame boundaries fall between files. Never deliver a partial plan."""
        rows=[]
        spans=[]
        def flush():
            if not rows:return
            self.send(HEAD.pack(6,len(rows))+b''.join(rows))
            n,=unpack('<Q',self.receive(8))
            if not 1<=n<=len(rows):raise Rejected('bad range count')
            spans.extend(RANGE.iter_unpack(self.receive(n*RANGE.size)))
            rows.clear()
        for groups in files:
            if not 1<=len(groups)<=LIMIT:raise CapacityError('oversize file frame')
            if len(rows)+len(groups)>LIMIT:flush()
            rows.extend(GROUP.pack(*g) for g in groups)
        flush()
        self.send(HEAD.pack(7,0))
        size,left=unpack('<QQ',self.receive(16))
        self.empty=None if spans else self.receive((0,2,5,7)[self.projection]).decode('ascii').strip()
        self.closed=True
        if size!=sum(b-a for _,a,b in spans) or left+len(spans)!=budget.reads:
            raise Rejected('invalid transfer accounting')
        return spans,size


@contextmanager
def session(sql):
    check(SHARED/'native')
    if not isinstance(sql,str) or '\0' in sql or len(sql.encode())>8192:raise Rejected('invalid SQL frame')
    cmd=['container','exec','-i',MACHINE,'taskset','-c','0-3',PLAN,'--sql',sql,'','',WITNESS]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        try:
            s=Session(proc,sql)
            yield s
            if not s.closed:raise Rejected('missing final response')
        finally:
            try:proc.stdin.close()
            except BrokenPipeError:pass
            try:proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proc.terminate()
                proc.wait(timeout=10)
        if proc.returncode or proc.stdout.read(1):raise Rejected('unexpected native exit')
