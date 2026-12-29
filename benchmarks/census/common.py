"""Locations and small publication helpers for the optional Census study."""
import os,sys
from pathlib import Path
from fetch import ROOT,WORK
sys.path.insert(0,str(ROOT/'benchmarks/movielens'))
import live
from live import read,write,now

if not __debug__:raise RuntimeError('Run with Python assertions enabled.')
NODE=os.environ.get('ZERODUCK_TEST_NODE','')
if NODE and NODE not in ('reader-a','reader-b','worker-a','worker-b','worker-c','worker-d'):
    raise ValueError('unrecognized test VM')
SHARED=WORK/'nodes'/NODE if NODE else ROOT/'.build/vm-input/census'
RESULT=Path(os.environ.get('CENSUS_RESULTS',ROOT/'benchmarks/results/census'))
STAGE=WORK/'session'
G=1<<19
PER_FILE=32
JOBS=('one','quarter','gigabyte','bulk')
RATES=(100,500,1000,2000)

def progress_message(s):
    """Opt-in status for the parent experiment only. Keep actor logs private."""
    write(live.WORK/'progress.json',{'text':s,'at':now()} if s else {})

def step(s):
    print(s,flush=True)
    if not os.environ.get('CENSUS_SILENT'):
        progress_message(s)

def mark(name,detail):
    if not os.environ.get('CENSUS_SILENT'):live.update(2,name,detail)

def record(name,data):
    path=RESULT/(name+'.json')
    if path.exists():raise FileExistsError(path)
    write(path,data)

def report(label,data):
    if os.environ.get('CENSUS_SILENT'):return
    out=live.RESULTS/'overview.json'
    status=read(out,{})
    status.setdefault('census',{})[label]=data
    write(out,status)

def manifest():
    return read(RESULT/'layout.json',{})

def ranges(layout):
    files=layout['files']
    def start(target):
        total=0
        for i in reversed(range(len(files))):
            total+=files[i]['bytes']
            if total>=target:return i
        raise ValueError('input too small')
    cuts=[len(files)-1,start(250_000_000),start(10**9),len(files)//4]
    assert cuts==sorted(set(cuts),reverse=True) and cuts[-1]>0
    jobs={}
    for name,cut in zip(JOBS,cuts,strict=True):
        end=len(files)
        batch=files[cut:end]
        jobs[name]=dict(first=cut,end=end,first_group=files[cut]['first'],
            groups=sum(f['groups'] for f in batch),files=len(batch),
            bytes=sum(f['bytes'] for f in batch),rows=sum(f['rows'] for f in batch),
            index_bytes=sum(f['index_bytes'] for f in batch))
    assert jobs['bulk']['bytes']>=2*10**9
    return jobs
