"""Time a full CLI invocation from macOS with both services up and images cached."""
import csv,subprocess,sys,time
from pathlib import Path

root=Path.cwd()
image='rust:1.90-slim-bookworm'
files=[f'/data/URL-SNAPPY-{i}.parquet' for i in range(4)]
q="SET threads=8; SELECT count(*) FROM read_parquet("+str(files)+") WHERE gate=0 AND k<>'';"
queries={'zero':['/binset/table','--and','k','ne',':','gate','eq','0','*','^@',*files],
         'duck':['/binset/duckdb','-batch','-bail','-csv','-noheader','-c',q]}
def run(rt,engine):
    argv=[rt,'run','--rm','--network','none','--platform','linux/arm64','--cap-drop','ALL',
          '--user','65534:65534','--memory','5g','--cpus','8',
          '-v',f'{root}/.build/runtime-bin:/binset:ro','-v',f'{root}/.build/real/decode:/data:ro',
          '-e','HOME=/tmp']
    if rt=='docker':
        argv+=['--security-opt=no-new-privileges','--memory-swap=5g','--cpuset-cpus=0-7',
               '--read-only','--tmpfs','/tmp:rw,size=128m,mode=1777']
    else:
        argv+=['--progress','none']
    argv+=[image,'taskset','-c','0-7',*queries[engine]]
    t=time.monotonic_ns()
    result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90)
    ms=(time.monotonic_ns()-t)/1e6
    if result.returncode or result.stdout.strip()!=b'3605953':
        raise RuntimeError((result.returncode,result.stdout[:200],result.stderr[:500]))
    return ms
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow(['runtime','engine','round','ms'])
order=[('docker','zero'),('container','zero'),('container','duck'),('docker','duck')]
for r in range(5):
    for rt,engine in (order if r%2==0 else order[::-1]):
        writer.writerow([rt,engine,r,round(run(rt,engine),3)])
        sys.stdout.flush()
