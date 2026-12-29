"""Sequential Apple guest runs. Publish only after checking every result."""
import argparse, csv, hashlib, re, subprocess, time
from pathlib import Path
from live import WORK,RESULTS,ROOT,write,read,now
from analyze import analyze,requests,L
GUEST=ROOT/'benchmarks/vm/guests.sh'
def trial(tag,layout,split,cpus,passes,cap,mode,projection,seed,variant="external"):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+',tag):raise ValueError('invalid run tag')
    if int(passes)<1 or int(cap)<0:raise ValueError('invalid run length')
    path=WORK/(tag+'.csv')
    info=RESULTS/'summary'/(tag+'.json')
    if info.is_file():
        if not path.is_file():raise ValueError('Use a new tag or set ML_RESULTS for a fresh reproduction')
        assert read(info,{})['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
        print("Already verified",tag,flush=True)
        return
    if path.exists(): raise ValueError(f"{tag} already started. Check logs first.")
    config=list(map(str,[layout,split,cpus,passes,cap,mode,projection,seed,variant]))
    (WORK/(tag+'.cfg')).write_text(' '.join(config)+'\n')
    total=len(requests(split,int(cap)))*4*(int(passes)+2)
    print(now(),tag,' '.join(config),flush=True)
    cmd=[str(GUEST),'apple','bash','/scripts/movielens/run.sh',*config]
    started=time.monotonic()
    with path.open('xb') as out, (WORK/(tag+'.err')).open('wb') as err:
        p=subprocess.Popen(cmd,cwd=ROOT,stdout=out,stderr=err)
        while p.poll() is None:
            n=max(0,path.read_bytes().count(b'\n')-1)
            label=f"{tag} · {L[layout]} · {cpus} CPU · {n:,}/{total:,} executions"
            write(WORK/'progress.json',dict(text=label,at=now()))
            try:p.wait(timeout=5)
            except subprocess.TimeoutExpired:pass
        if p.returncode:
            print((WORK/(tag+'.err')).read_text()[-1000:],flush=True)
            raise RuntimeError(tag)
    analyze(tag)
    print(now(),"elapsed",round(time.monotonic()-started,2),flush=True)
    write(WORK/'progress.json',{})
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--suite',choices=['dev','hold','all'])
    ap.add_argument('trials',nargs='*',help='run tag or colon-delimited trial specification')
    args=ap.parse_args()
    with Path(__file__).with_name('runs.tsv').open() as stream:
        plans={row[0]:row for row in csv.reader(stream,delimiter='\t') if row and not row[0].startswith('#')}
    if not (bool(args.suite)^bool(args.trials)):ap.error('specify either a suite or one or more trials')
    targets=[row for row in plans.values() if args.suite in ('all',row[2])] if args.suite else [
        plans[q] if q in plans else q.split(':') for q in args.trials]
    if any(len(x) not in (9,10) for x in targets):ap.error('unknown trial')
    try:
        for fields in targets:trial(*fields)
    except Exception as e:
        write(WORK/'progress.json',dict(text="Measurements paused for validation",at=now()))
        raise
