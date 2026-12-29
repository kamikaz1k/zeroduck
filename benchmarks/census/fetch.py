"""Fetch only the pinned public CELLxGENE Census H5AD object. Resume a prefix."""
from concurrent.futures import ThreadPoolExecutor
from collections import deque
from hashlib import sha256
from pathlib import Path
import shutil,subprocess,time

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'.build/census'
SOURCE=WORK/'motor.h5ad'
RELEASE='2025-11-08'
DATASET='35081d47-99bf-4507-9541-735428df9a9f'
URL='https://cellxgene-census-public-us-west-2.s3.us-west-2.amazonaws.com/cell-census/'+RELEASE+'/h5ads/'+DATASET+'.h5ad'
ETAG='"9efcb4b0387ac98e8c9ead074fd08186-127"'
SIZE=8492425359
CHUNK=16<<20
DIGEST='f8e65371a56b513f955ac7630c49b18d252d9aae410bfa5e2d299fea1152fc3a'

def digest(path):
    with path.open('rb') as f:
        h=sha256()
        for b in iter(lambda:f.read(4<<20),b''):h.update(b)
        return h.hexdigest()

def part(lo):
    hi=min(SIZE,lo+CHUNK)
    for i in range(5):
        r=subprocess.run(['curl','-fsS','--max-time','160','--connect-timeout','20',
            '-r',f'{lo}-{hi-1}','-H','If-Match: '+ETAG,'-w','%{http_code}',URL],stdout=subprocess.PIPE)
        if r.returncode==0 and r.stdout[-3:]==b'206' and len(r.stdout)==hi-lo+3:
            return r.stdout[:-3]
        time.sleep(i+1)
    raise IOError(f'could not fetch range starting at {lo}')

def fetch():
    WORK.mkdir(parents=True,exist_ok=True)
    pos=SOURCE.stat().st_size if SOURCE.exists() else 0
    if pos>SIZE or shutil.disk_usage(WORK).free<SIZE-pos+16*10**9:
        raise RuntimeError('unexpected size or insufficient space')
    queue=deque()
    start=time.monotonic()
    todo=iter(range(pos,SIZE,CHUNK))
    with ThreadPoolExecutor(max_workers=6) as pool,SOURCE.open('ab',buffering=0) as out:
        def schedule():
            lo=next(todo,None)
            if lo is not None:queue.append((lo,pool.submit(part,lo)))
        for _ in range(9):schedule()
        while queue:
            lo,f=queue.popleft()
            data=f.result()
            assert lo==out.tell()
            if out.write(data)!=len(data):raise IOError('short file write')
            schedule()
            print(f'{out.tell()/SIZE:.1%} {(out.tell()-pos)/1e6/(time.monotonic()-start):.2f} MB/s',flush=True)
    assert SOURCE.stat().st_size==SIZE
    h=digest(SOURCE)
    if DIGEST and h!=DIGEST:raise ValueError('source digest mismatch')
    print('sha256',h,flush=True)

if __name__=='__main__':fetch()
