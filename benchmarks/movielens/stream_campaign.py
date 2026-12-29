"""Sequential single-guest workload. Validate a whole run before each dashboard update."""
import argparse, os, re, subprocess, time
from live import ROOT, WORK, RESULTS, read, write, now, update
from stream_check import validate
from cost_analysis import aggregate

GUEST=ROOT/'benchmarks/vm/guests.sh'
# At least one complete set of 544 arrivals per active calibration run.
# Include a higher rate on the supplied-column path to locate headroom.
PLAN=[
  ('steady','live',0,30),
  ('r25','live',25,24),('d25','decoded',25,24),
  ('d100','decoded',100,16),('r100','live',100,16),('c100','cached',100,16),
  ('r250','live',250,12),('d250','decoded',250,12),
  ('d500','decoded',500,12),('r500','live',500,12),('c500','cached',500,12),
  ('d1000','decoded',1000,12),
]
LABELS={'live':'Reopen Parquet','decoded':'At write time','cached':'Summary ready',
        'merge':'Refold','lease':'Pinned versions','combine':'Reuse on merge'}
def progress(text):
    print(now(),text,flush=True)
    write(WORK/'progress.json',dict(text=text,at=now()) if text else {})
def run(script,tag,args,description):
    path=WORK/(tag+'.csv')
    if path.exists():raise RuntimeError('Review existing raw measurement first: '+tag)
    progress(description)
    start=time.monotonic()
    # Context for scheduling noise outside the VM. Record only the host
    # one-minute average, separate from the guest's scheduled arrivals.
    samples=[]
    def sample():
        samples.append([round(time.monotonic()-start,2),round(os.getloadavg()[0],2)])
    sample()
    with path.open('xb') as out, (WORK/(tag+'.err')).open('wb') as err:
        p=subprocess.Popen([GUEST,'apple','bash','/scripts/movielens/'+script+'.sh',*map(str,args)],
                           stdout=out,stderr=err,cwd=ROOT)
        while p.poll() is None:
            try:p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                sample()
                elapsed=int(time.monotonic()-start)
                progress(f'{description} · {elapsed} s elapsed')
        if p.returncode:
            print((WORK/(tag+'.err')).read_text()[-600:])
            raise RuntimeError(tag)
    if tag.startswith('stream-'):
        sample()
        write(WORK/(tag+'.host.json'),dict(cpus=os.cpu_count(),load1=samples))
def publish():
    data=read(RESULTS/'overview.json',{})
    data['updates']=[]
    for p in sorted((RESULTS/'stream').glob('*.json')):
        if p.stem in ('merge','smoke'):continue
        item=read(p,{})
        if 'reads' not in item:continue
        c=item['config'];s=item.get('updates',{})
        reads=item['reads'];group=reads.get('balanced',reads['regular'])
        row=dict(id=p.stem,name=LABELS[c['mode']] if c['rate'] else 'Static',seconds=c['seconds'],
                 rate=c['rate'],checked=item['checked'],events=c['rate']*c['seconds'],
                 peak=item['peak_probe_kib'],p95=[v['ms']['p95'] for v in group.values()],
                 per_engine=group['D']['ms']['n'],balanced='balanced' in reads,
                 canaries=reads['newest']['D']['ms']['n'])
        if p.stem.startswith('repeat-'):row['name']+=' · repeat'
        if 'host' in c:row['host']=c['host']
        if s:
            routes=reads.get('keyed',reads['regular'])
            probs=routes['DI'],routes['ZI']
            row.update(applied=s['during_load_per_s'],ok=s['offered_ok'],pending=s['end_outstanding'],
                       high=s['peak_outstanding'],drain=s['drain_ms'],lag=s['searchable_ms']['p95'],
                       p99=s['searchable_ms']['p99'],chart=s['outstanding'],rows=s['append_rows_per_s'],
                       size=s['input_bytes_per_s'],extra=routes['DI']['extra_files']['mean'],
                       repeated=sum(x['replaced_extra'] for x in probs),waiting=sum(x['waiting_extra'] for x in probs),
                       keyed=sum(x['ms']['n'] for x in probs),pin=item.get('pin_us',{}).get('p95'))
            if 'compaction_reuse' in item:row['reuse']=item['compaction_reuse']
        data['updates'].append(row)
    data['updates'].sort(key=lambda r:(r['rate'],r['seconds']>=120,r['name']))
    if (RESULTS/'summary'/'20-primary.json').is_file():
        data['primary']='20-primary'
    data['spread']={k:v['variation']['slowest_over_fastest']
                    for k,v in read(RESULTS/'audit.json',{}).get('trials',{}).items()
                    if 'variation' in v}
    data['capture']=read(RESULTS/'capture.json',{}).get('totals',{})
    data['wire']=read(RESULTS/'wire.json',{}).get('families',{})
    warmed=read(RESULTS/'wire-metadata.json',{})
    data['metadata']={k:warmed[k] for k in ('fill','families')} if warmed else None
    batches=read(RESULTS/'batch-cost.json',{})
    data['batches']=[]
    for row in data['updates']:
        b=batches.get(row['id']) or batches.get('other_clocks',{}).get(row['id'])
        if b:
            immediate=b['runs']['0']['balanced']
            row['cold']=dict(n=b['queries'],gets=immediate['get']['mean'],
                             size=immediate['bytes']['mean'],tail=immediate['bytes']['p95'])
    for tag in ('long100','long500'):
        if tag not in batches:continue
        b=batches[tag]
        data['batches'].append(dict(rate=b['rate'],seconds=b['seconds'],queries=b['queries'],
          rows=[dict(ms=int(ms),uploads=r['publication']['uploads'],
            saved=r['publication']['saved'],total=r['publication']['total'],
            files=r['balanced']['files']['mean'],gets=r['balanced']['get']['mean'],
            size=r['balanced']['bytes']['mean'],tail=r['balanced']['bytes']['p95'],
            rare=r['bands']['rare']['bytes']['mean']) for ms,r in b['runs'].items()]))
    write(RESULTS/'overview.json',data)

def capture():
    p=WORK/'capture.csv'
    _,items=aggregate(p)
    assert len(items)==6 and all(v['build']['runs']==4 for v in items.values())
    checked=set()
    for line in (WORK/'capture.err').read_text().splitlines():
        ok,layout,rep,digest=line.split()
        assert ok=='verified' and (layout,int(rep)) not in checked
        expected=(ROOT/'.build/vm-input/ml32/audit'/layout/'index.sha256').read_text().split()[0]
        assert digest==expected
        checked.add((layout,int(rep)))
    assert checked=={(l,i) for l in ('u32','u128','g256') for i in range(1,5)}
    for ext in ('csv','err'):
        name='capture.'+ext
        (RESULTS/'timings'/name).write_bytes((WORK/name).read_bytes())
    totals={}
    for key in ('u32','u128','g256'):
        a=items[key+'-parquet']['build']['ms'];b=items[key+'-decoded']['build']['ms']
        totals[key]=dict(reopen=a,decoded=b,ratio=round(a/b,4))
    write(RESULTS/'capture.json',dict(items=items,totals=totals,checked=len(checked)))
    publish();print(totals,flush=True)
def test(tag,mode,rate,seconds):
    assert re.fullmatch('[a-z0-9-]+',tag) and mode in LABELS
    key='stream-'+tag
    record=RESULTS/'stream'/(tag+'.json')
    if record.is_file():
        assert read(record,{})==validate(tag,mode,rate,seconds,False)
    else:
        text=f'{LABELS[mode]} · {rate:,} changes/s for {seconds} s' if mode!='merge' else f'Refolding {rate} snapshots'
        run('stream',key,[mode,rate,seconds],text)
        validate(tag,mode,rate,seconds)
    publish()
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tasks',nargs='+',help='stage, capture, sweep, publish or tag:mode:rate:seconds')
    args=parser.parse_args()
    try:
        for task in args.tasks:
            if task in ('stage','restage'):
                name=task+'-stream'
                if task=='restage':
                    i=0
                    while (WORK/(name+'.csv')).exists():
                        i+=1
                        name=f'restage-stream-{i}'
                run('stream',name,['prepare'],'Checking 572 vectors from Parquet, decoded values and merged summaries')
            elif task=='capture':
                run('capture','capture',[],'Comparing full builds for 32 files, 128 files and 256 groups')
                capture()
            elif task=='sweep':
                update(4,'Replaying arrivals alongside SQL','At each scheduled commit one snapshot becomes visible to both engines. Every query keeps that snapshot even when the index falls behind.')
                for row in PLAN:test(*row)
            elif task=='publish':publish()
            elif task in {v[0] for v in PLAN}:test(*next(v for v in PLAN if v[0]==task))
            else:
                tag,mode,rate,seconds=task.split(':')
                test(tag,mode,int(rate),int(seconds))
        if args.tasks!=['publish']:progress('')
    except Exception:
        progress('Checking a measurement before publication')
        raise
