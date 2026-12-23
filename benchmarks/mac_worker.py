"""Native macOS test host. Accept only pinned code, inputs and named workloads.
Never import DuckDB or launch threads here. Each timed query runs in a child.
"""
import csv
import ctypes as c
import hashlib
import mmap
import os
from pathlib import Path
import platform
import resource
import signal
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'.build/real'
RESULTS=ROOT/'benchmarks/results'
DIGEST='3b5e88fe86158f960e8adf32f0945c4aa3a7edf41143c3ef4fb6f46d89b85614'
if platform.machine()!='arm64' or platform.system()!='Darwin':
    raise SystemExit('Requires native Apple Silicon')
IMAGES={'v14':('darwin-v14','ded78cc0374295c25d486930b23537ad30789e72c1a5c21711a4044e9cc0358f'),
        'v13':('darwin',DIGEST),
        'inline':('darwin-inline','61f6e41df120117275b4862b8f6a89aef75db3c978eaca834f0a242a140614a3'),
        'lookup':('darwin-lookup','b80441b568c55cfedd559e50181aa1fea0d0e19002980a6d9904913fbe0f6ab0')}
lib=c.CDLL(None,use_errno=True)
ptr=c.c_void_p
lib.mmap.restype=ptr
lib.mmap.argtypes=[ptr,c.c_size_t,c.c_int,c.c_int,c.c_int,c.c_longlong]
lib.mach_error_string.restype=c.c_char_p
rc=lib.thread_policy_set(lib.mach_thread_self(),4,c.byref(c.c_int(1)),1)
print('THREAD_AFFINITY_POLICY',rc,lib.mach_error_string(rc).decode(),file=sys.stderr)
if rc==0:
    if lib.thread_policy_set(lib.mach_thread_self(),4,c.byref(c.c_int(0)),1):
        raise SystemExit('Cannot clear hint')

def base(m):
    return c.addressof(c.c_char.from_buffer(m))
pages=[]
def load(name,digest):
    raw=(ROOT/'.build'/name).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=digest:
        raise SystemExit('Unexpected test image')
    print(name,digest,file=sys.stderr)
    code=mmap.mmap(-1,2*mmap.PAGESIZE,flags=mmap.MAP_PRIVATE|mmap.MAP_ANON)
    code.write(raw[120:])
    addr=ptr(base(code))
    lib.sys_icache_invalidate(addr,c.c_size_t(len(code)))
    if lib.mprotect(addr,c.c_size_t(len(code)),mmap.PROT_READ|mmap.PROT_EXEC):
        raise OSError(c.get_errno(),'mprotect')
    run=c.CFUNCTYPE(None,ptr)(addr.value)
    pages.append(code)
    return run
readers={k:load(*v) for k,v in IMAGES.items()}
stack=mmap.mmap(-1,2**21,flags=mmap.MAP_PRIVATE|mmap.MAP_ANON)
sp=base(stack)+len(stack)-4096
inventory={}
for row in csv.DictReader((RESULTS/'real/files.tsv').open(),delimiter='\t'):
    inventory[row['path']]=row
for row in csv.DictReader((RESULTS/'click100/files.tsv').open(),delimiter='\t'):
    inventory['hits/'+row['file']]=row
mapped={}
def map_input(name):
    if name not in mapped:
        row=inventory[name]
        with (DATA/name).open('rb') as f:
            size=os.fstat(f.fileno()).st_size
            if size!=int(row['bytes']) or hashlib.file_digest(f,'sha256').hexdigest()!=row['sha256']:
                raise ValueError(name)
            start=lib.mmap(None,size,mmap.PROT_READ,mmap.MAP_PRIVATE,f.fileno(),0)
            if start==ptr(-1).value: raise OSError(c.get_errno(),'mmap')
            mapped[name]=(c.c_uint64*2)(start,size)
    return c.addressof(mapped[name])

def invoke(run,args,paths):
    strings=[c.create_string_buffer(v.encode()) for v in ['table',*args]]
    argv=[c.addressof(v) for v in strings]+[map_input(p) for p in paths]
    (c.c_uint64*(len(argv)+2)).from_address(sp)[:]=[len(argv),*argv,0]
    rd,wr=os.pipe()
    start=time.perf_counter_ns()
    pid=os.fork()
    if pid==0:
        os.close(rd)
        os.dup2(wr,1)
        os.close(wr)
        os.close(0)
        os.close(2)
        signal.alarm(15)
        run(sp)
        os._exit(125)
    os.close(wr)
    with os.fdopen(rd,'rb') as f:
        output=f.read(1<<20)
    _,status=os.waitpid(pid,0)
    elapsed=(time.perf_counter_ns()-start)/1e6
    if status: raise RuntimeError((args,paths[0],os.waitstatus_to_exitcode(status)))
    return elapsed,hashlib.sha256(output).hexdigest(),output[:85]

resource.setrlimit(resource.RLIMIT_CORE,(0,0))
resource.setrlimit(resource.RLIMIT_CPU,(60,65))
def main():
    from mac_cases import cases
    print('ready',flush=True)
    for request in sys.stdin:
        version,name,workers=request.split()
        key,op,val,measure,group,paths=cases[name]
        flag=('+' if workers=='8' else '')+('#' if group else '')
        args=[key,op,str(val),measure]+([flag] if flag else [])
        elapsed,digest,example=invoke(readers[version],args,paths)
        print(elapsed,digest,repr(example),flush=True)
if __name__=='__main__': main()
