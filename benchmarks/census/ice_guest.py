"""Dynamic file and group counts in the network-isolated Apple Linux guest."""
from contextlib import contextmanager
from threading import Lock
import os,secrets,subprocess,selectors
from common import SHARED
from guest import COMMAND,bits,Reader
from scratch import Scratch
from ice_limits import BATCH,FRAME,CapacityError
from struct import unpack_from,pack

class PageSession:
    """One ZeroLang process owns all live posting pages for this reader."""
    def __init__(self,proc):
        self.proc=proc
    def exchange(self,frame,n):
        self.proc.stdin.write(frame)
        self.proc.stdin.flush()
        with selectors.DefaultSelector() as sel:
            sel.register(self.proc.stdout,selectors.EVENT_READ)
            if not sel.select(60):raise TimeoutError('page response deadline')
        data=self.proc.stdout.read(n)
        if len(data)!=n:raise ValueError('incomplete page response')
        return data
    def load_page(self,slot,raw):
        if not 0<=slot<256 or not 16<=len(raw)<=73744:raise ValueError('invalid load')
        if self.exchange(pack('<III',1,slot,len(raw))+raw,4)!=pack('<I',1):raise ValueError('load failed')
    def drop_page(self,slot):
        if self.exchange(pack('<III',2,slot,0),4)!=pack('<I',2):raise ValueError('release failed')
    def probe_pages(self,slots,key):
        if not 0<len(slots)<=256:raise ValueError('invalid probe length')
        values=self.exchange(pack('<IiI',3,key,len(slots))+bytes(slots),32*len(slots))
        return [int.from_bytes(values[i:i+32],'little') for i in range(0,len(values),32)]

@contextmanager
def page_session():
    with subprocess.Popen(COMMAND+['cache'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        try:yield PageSession(proc)
        finally:
            try:
                proc.stdin.close()
                proc.wait(timeout=20)
            except (subprocess.TimeoutExpired,BrokenPipeError):
                proc.terminate()
                proc.wait(timeout=10)
        if proc.returncode:raise RuntimeError('ZeroLang page process failed')

class Guest:
    exchange=Reader.exchange
    def __init__(self,proc,folder,attempt,scratch):
        self.proc=proc
        self.folder=folder
        self.attempt=attempt
        self.scratch=scratch
        self.serial=0
        self.session=Lock()
        if self.exchange(None)!=['ready']:raise RuntimeError('index guest startup')
    def submit(self,op,groups,body,first=0,epoch=0):
        self.serial+=1
        path=self.folder/f'{self.serial}.bin'
        with self.scratch.lease(0,path) as fd:
            if os.pwrite(fd,body,0)!=len(body):raise OSError('incomplete guest input')
            tail='' if op=='F' else f' {first} {epoch}'
            return self.exchange(f'{op} {self.attempt} {self.serial} {groups}'+tail)
    def build(self,groups,body):
        if not 1<=groups<=BATCH:raise CapacityError('invalid group batch')
        pos=size=0
        for _ in range(groups):
            n,length=unpack_from('<II',body,pos)
            if not 1<=n<=131072 or not 1<=length<=1048576:raise CapacityError('dictionary capacity')
            pos+=8+length
            size+=8+n*4
        if pos!=len(body) or size>=FRAME:raise CapacityError('dictionary batch exceeds output budget')
        tag,size=self.submit('B',groups,body)
        if tag!='built' or not 8<=int(size)<16_000_000:raise ValueError('bad build response')
        raw=self.proc.stdout.read(int(size))
        if len(raw)!=int(size):raise ValueError('truncated ZeroLang response')
        return raw
    def install(self,groups,body,first,epoch):
        if self.submit('I',groups,body,first,epoch)!=['installed']:raise ValueError('installation failed')
    def lookup(self,key):
        tag,mask=self.exchange(f'R {key}')
        if tag!='mask':raise ValueError('lookup failed')
        return bits(mask)
    def fold(self,groups,body):
        tag,n=self.submit('F',groups,body)
        if tag!='folded' or not 16<=int(n)<=16+36*(1<<22):raise ValueError('bad fold response')
        buf=self.proc.stdout.read(int(n))
        if len(buf)!=int(n):raise ValueError('truncated fold')
        return buf
    def load_page(self,slot,raw):
        if not 0<=slot<256 or not 16<=len(raw)<=256*1024:raise ValueError('bad page')
        self.proc.stdin.write(f'P {slot} {len(raw)}\n'.encode('ascii')+raw)
        self.proc.stdin.flush()
        if self.exchange(None)!=['loaded']:raise ValueError('load failed')
    def drop_page(self,slot):
        if self.exchange(f'D {slot}')!=['dropped']:raise ValueError('release failed')
    def probe_pages(self,slots,key):
        if not -(1<<31)<=key<1<<31 or not 0<len(slots)<=256:raise ValueError('invalid page probe')
        tag,*out=self.exchange(f'R {key} {len(slots)} '+' '.join(map(str,slots)))
        if tag!='hits' or len(out)!=len(slots) or any(len(v)!=64 for v in out):
            raise ValueError('invalid page masks')
        return [bits(v) for v in out]

@contextmanager
def guest(role):
    attempt=secrets.randbelow(2**32-1)+1
    folder=SHARED/'project'/f'q{attempt}'
    folder.mkdir(parents=True,exist_ok=False)
    try:
        args=['post'] if role=='post' else ['ice',role]
        with subprocess.Popen(COMMAND+args,stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
            try:
                with Scratch(1) as scratch:yield Guest(proc,folder,attempt,scratch)
            finally:
                if proc.poll() is None:
                    try:
                        proc.stdin.write(b'X\n')
                        proc.stdin.flush()
                        proc.wait(timeout=30)
                    except (subprocess.TimeoutExpired,BrokenPipeError):
                        proc.terminate()
                        proc.wait(timeout=10)
            if proc.returncode:raise RuntimeError('index guest failed')
    finally:folder.rmdir()
