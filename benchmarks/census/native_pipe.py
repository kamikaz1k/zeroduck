"""The same framing as native_io, retaining one guest transport per session."""
from contextlib import contextmanager
from struct import Struct,unpack
import subprocess
from guest import MACHINE
from common import SHARED
from native_io import Session,Rejected
from native_pack import check

HEADER=Struct('<3I')


class Exchange(Session):
    def __init__(self,pipe,sql):
        self.pipe=pipe
        super().__init__(pipe.proc,sql)
    def receive(self,size):
        self.pipe.send(3,size)
        return self.pipe.receive(size)
    def send(self,raw):
        if self.closed:raise Rejected('closed native plan')
        self.pipe.send(2,len(raw),body=raw)


class Pipe:
    receive=Session.receive
    def __init__(self,proc):
        self.proc=proc
        self.serial=0
        self.bound=None
        self.ok=False
        if self.receive(4)!=b'pipe':raise Rejected('pipe unavailable')
        self.ok=True
    def send(self,op,n=0,attempt=0,body=b''):
        self.proc.stdin.write(HEADER.pack(op,n,attempt)+body)
        self.proc.stdin.flush()
    @contextmanager
    def session(self,sql):
        if not self.ok or not sql or '\0' in sql or len(sql.encode())>8192:raise Rejected('bad pipe')
        self.ok=False
        self.serial+=1
        self.bound=None
        raw=sql.encode()
        self.send(1,len(raw),body=raw)
        z=Exchange(self,sql)
        yield z
        if not z.closed:raise Rejected('incomplete plan')
        self.send(4)
        if self.receive(4)!=b'done':raise Rejected('incomplete bind')
        self.bound=sql
        self.ok=True
    def run(self,sql,files,attempt):
        if not self.ok or self.bound!=sql or not 0<files<=4096:raise Rejected('not bound')
        self.ok=False
        self.send(5,files,attempt)
        timing,size=unpack('<QQ',self.receive(16))
        if not 1<=size<160:raise Rejected('malformed scalar')
        answer=self.receive(size).decode('ascii')
        self.ok=True
        return answer,timing


@contextmanager
def relay():
    check(SHARED/'native')
    cmd=['container','exec','-i',MACHINE,'taskset','-c','0-3','bash','-ec',
         'cd /tmp/ml32 && exec ./native-pipe']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        try:
            pipe=Pipe(proc)
            yield pipe
            if pipe.ok:pipe.send(0)
        finally:
            try:proc.stdin.close()
            except BrokenPipeError:pass
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.terminate()
                proc.wait(timeout=10)
        if proc.returncode:raise Rejected('native relay failure')
