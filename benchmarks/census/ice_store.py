"""Metered private R2 transport for a single snapshot study. No deployed worker."""
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import sha256
from http.client import HTTPException,IncompleteRead
from io import BytesIO,RawIOBase,SEEK_CUR,SEEK_END,SEEK_SET
from time import monotonic_ns as clock,sleep
import json,os,re,threading
from pyiceberg.io import FileIO,InputFile,OutputFile
from common import WORK
from r2_private import bridge,request

BASE=WORK/'iceberg'
MAX_RANGE=16_000_000
def digest(b):return sha256(b).hexdigest()
def dump(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()

class Conflict(Exception):pass


class UncertainCatalogWrite(Exception):
    """The service may have accepted a conditional pointer update."""

@dataclass(frozen=True)
class Object:
    key:str
    size:int
    sha:str
    tag:str

class Wire:
    def __init__(self,client,run,bucket):
        if not re.fullmatch('[0-9a-f]{16}',run):raise ValueError('invalid study identifier')
        self.ep=client
        self.run=run
        self.prefix='iceberg-a1/'+run+'/'
        self.base='s3://'+bucket+'/'
        self.root=self.base+self.prefix[:-1]
        self.data=defaultdict(Counter)
        self.lock=threading.Lock()

    def key(self,path):
        if path.startswith(self.base):path=path[len(self.base):]
        if not (path.startswith(self.prefix) or re.fullmatch(r'census-v1/[a-f0-9]{64}\.parquet',path)):
            raise ValueError('outside this study')
        return path
    def meter(self,kind,**terms):
        with self.lock:self.data[kind].update(terms)
    def stats(self):
        with self.lock:return {k:dict(v) for k,v in self.data.items()}
    def rpc(self,kind,key,verb,body=None,headers=None):
        key=self.key(key)
        ranged=verb=='GET' and headers is not None and 'Range' in headers
        expected={'GET':206 if ranged else 200,'PUT':201,'HEAD':200}[verb]
        # A retry of an accepted catalog PUT would use an obsolete ETag.
        # Its 412 must never be reported as proof the first write lost.
        attempts=1 if verb=='PUT' and key==self.prefix+'current.json' else 5
        for trial in range(attempts):
            start=clock()
            got=0
            code=0
            accepted=False
            try:
                code,h,raw=request(self.ep,verb,key,body,headers)
                got=len(raw)
                if code not in (429,500,502,503,504):
                    if code==404:raise FileNotFoundError(key)
                    if code==412:raise Conflict(key)
                    # Ignoring Range and returning the entire correct object
                    # would still write the wrong bytes at the requested offset.
                    if code!=expected:raise ValueError((verb,code,kind))
                    if h['x-storage']!=self.ep.mode or not re.fullmatch('[a-f0-9]{64}',h['x-source']):
                        raise ValueError('unverified backend')
                    obj=Object(key,int(h['x-size']),h['x-source'],h['etag'])
                    if not obj.tag or obj.size<0:raise ValueError('invalid object metadata')
                    if key.endswith(('.parquet','.idx')) and key.rsplit('/',1)[-1].split('.')[0]!=obj.sha:
                        raise ValueError('wrong object version')
                    if verb=='GET':
                        if code==206:
                            want='bytes '+headers['Range'][6:]+'/'+str(obj.size)
                            lo,hi=map(int,headers['Range'][6:].split('-'))
                            if (h.get('content-range')!=want or obj.tag!=headers.get('If-Match')
                                    or not 0<=lo<=hi<obj.size or len(raw)!=hi-lo+1):
                                raise ValueError('unexpected range or object version')
                        elif len(raw)!=obj.size or digest(raw)!=obj.sha:raise ValueError('bad response body')
                    if verb=='PUT' and (obj.sha!=headers['X-SHA256'] or obj.size!=len(body)):
                        raise ValueError('write acknowledgement differs')
                    accepted=True
                    return obj,raw
            except FileNotFoundError:raise
            except IncompleteRead as exc:got=len(exc.partial)
            except (OSError,HTTPException) as exc:
                if trial+1==attempts:raise RuntimeError(f'{kind} {verb} interrupted') from exc
            finally:
                self.meter(kind,**{verb:1},rx=got,tx=len(body) if body else 0,
                           ns=clock()-start,retries=int(trial>0),miss=int(code==404),
                           failed=int(not accepted and code!=404))
            if trial+1<attempts:sleep(.25*2**trial)
        raise RuntimeError(f'{kind} {verb} failed, status {code}')

    def head(self,path,kind='file_head'):
        return self.rpc(kind,path,'HEAD')[0]
    def read(self,path,kind='metadata'):
        return self.rpc(kind,path,'GET')
    def span(self,obj,start,end,kind):
        if not 0<=start<end<=obj.size or end-start>MAX_RANGE:raise ValueError('range outside object')
        h={'If-Match':obj.tag,'Range':f'bytes={start}-{end-1}'}
        check,raw=self.rpc(kind,obj.key,'GET',headers=h)
        if check!=obj or len(raw)!=end-start:raise ValueError('range differs from pinned object')
        return raw
    def whole(self,obj,kind='rewrite_read'):
        # One outstanding request per slice with bounded memory.
        with ThreadPoolExecutor(max_workers=5) as pool:
            raw=b''.join(pool.map(lambda a:self.span(obj,a,min(a+MAX_RANGE,obj.size),kind),
                                  range(0,obj.size,MAX_RANGE)))
        if digest(raw)!=obj.sha:raise ValueError('digest mismatch')
        return raw
    def put(self,path,body,kind,previous=None,identical=False):
        h={'X-SHA256':digest(body)}
        if previous:h['If-Match']=previous
        try:return self.rpc(kind,path,'PUT',body,h)[0]
        except Conflict:
            if not identical:raise
            obj=self.head(path,kind)
            if obj.sha!=h['X-SHA256'] or obj.size!=len(body):raise
            return obj
        except (OSError,HTTPException,RuntimeError,KeyError,ValueError,TypeError) as exc:
            if self.key(path)==self.prefix+'current.json':
                raise UncertainCatalogWrite('unconfirmed catalog write') from exc
            raise

class RemoteParquet(RawIOBase):
    def __init__(self,wire,obj):
        self.wire=wire
        self.obj=obj
        self.pos=0
    def tell(self):return self.pos
    def seekable(self):return True
    def readable(self):return True
    def seek(self,n,whence=SEEK_SET):
        pos={SEEK_SET:0,SEEK_CUR:self.pos,SEEK_END:self.obj.size}[whence]+n
        if pos<0:raise ValueError('bad seek')
        self.pos=pos
        return self.pos
    def read(self,n=-1):
        end=self.obj.size if n<0 else min(self.obj.size,self.pos+n)
        blocks=[]
        while self.pos<end:
            high=min(end,self.pos+MAX_RANGE)
            blocks.append(self.wire.span(self.obj,self.pos,high,'parquet_io'))
            self.pos=high
        return b''.join(blocks)
    def readinto(self,buf):
        b=self.read(len(buf))
        buf[:len(b)]=b
        return len(b)

class Sink(BytesIO):
    def __init__(self,target):
        super().__init__()
        self.target=target
    def close(self):
        if self.closed:return
        try:self.target.obj=self.target.wire.put(self.target.location,self.getvalue(),'metadata')
        finally:super().close()
    def __exit__(self,kind,exc,tb):
        if exc is None:self.close()
        else:super().close()

class RemoteFile(InputFile,OutputFile):
    def __init__(self,wire,path):
        super().__init__(path)
        self.wire=wire
        self.obj=None
    def __len__(self):
        if not self.obj:self.obj=self.wire.head(self.location)
        return self.obj.size
    def exists(self):
        try:
            len(self)
            return True
        except FileNotFoundError:return False
    def open(self,seekable=True):
        if self.location.endswith('.parquet'):
            len(self)
            return RemoteParquet(self.wire,self.obj)
        self.obj,raw=self.wire.read(self.location)
        return BytesIO(raw)
    def create(self,overwrite=False):
        # Iceberg metadata gets a unique location per transaction.
        if self.location.endswith('.parquet'):raise ValueError('use the checked data writer')
        return Sink(self)
    def to_input_file(self):return self

class LakeIO(FileIO):
    def __init__(self,wire):
        super().__init__()
        self.wire=wire
    def new_input(self,location):return RemoteFile(self.wire,location)
    def new_output(self,location):return RemoteFile(self.wire,location)
    def delete(self,location):raise NotImplementedError('no remote deletion')

@contextmanager
def connect(run,local=False):
    bucket='zeroduck-local-test' if local else os.environ['ZERODUCK_R2_BUCKET']
    with bridge(bucket,local=local,census=True,iceberg=run) as (ep,wr,env,cwd):
        yield Wire(ep,run,bucket),(wr,env,cwd)
