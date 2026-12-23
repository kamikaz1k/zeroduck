"""Compare warm native scans. Only the child runs the Darwin test image."""
import hashlib
import subprocess
import sys
import time
from pathlib import Path
import duckdb
from mac_cases import cases

root=Path(__file__).resolve().parents[1]
db=duckdb.connect(config={'threads':1})
print('DuckDB',duckdb.__version__,file=sys.stderr)
print('case,engine,run,ms')
def trial(name,workers,host):
    key,op,val,m,group,paths=cases[name]
    cols=f'count(*),sum({m}),count({m})'
    suffix=''
    if group:
        cols=f"{key},{cols},min({m}),max({m}),sum({m})::varchar||'/'||count({m})::varchar"
        suffix=' GROUP BY 1 ORDER BY 1 NULLS LAST'
    pred={'lt':f'<{val}','ge':f'>={val}','nu':' IS NULL','eq':f'={val}'}[op]
    sql=f'SELECT {cols} FROM read_parquet(?) WHERE {key}{pred}{suffix}'
    files=[str(root/'.build/real'/p) for p in paths]
    db.execute(f'SET threads={workers}')
    print(name,workers,sql,file=sys.stderr,flush=True)
    reference=None
    for r in range(8):
        order=('v13','v14' if 'v14' in sys.argv else 'inline' if 'inline' in sys.argv else 'lookup','duck')
        for engine in (order if r%2==0 else order[::-1]):
            if engine!='duck':
                host.stdin.write(f'{engine} {name} {workers}\n')
                host.stdin.flush()
                line=host.stdout.readline()
                if not line: raise RuntimeError('test process exited')
                ms,digest,_=line.split(' ',2)
            else:
                start=time.perf_counter_ns()
                rows=db.execute(sql,[files]).fetchall()
                ms=(time.perf_counter_ns()-start)/1e6
                out=''.join(','.join('NULL' if x is None else str(x) for x in row)+'\n' for row in rows)
                digest=hashlib.sha256(out.encode()).hexdigest()
            if reference is None:
                reference=digest
                print('digest',digest,file=sys.stderr)
            if digest!=reference: raise ValueError((name,engine,r,digest,reference))
            print(f'{name},{engine}{workers},{r},{float(ms):.3f}',flush=True)
with subprocess.Popen([sys.executable,str(root/'benchmarks/mac_worker.py')],
        env={'PATH':'/usr/bin:/bin','PYTHONDONTWRITEBYTECODE':'1'},
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as host:
    if host.stdout.readline().strip()!='ready': raise RuntimeError('startup failed')
    for name in cases:
        if name.startswith('click') and 'full' not in sys.argv: continue
        for workers in (1,8): trial(name,workers,host)
    host.stdin.close()
    if host.wait(): raise RuntimeError('host failed')
