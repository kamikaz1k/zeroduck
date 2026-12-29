"""Does reusing a DuckDB plan eliminate the cost of SQL group selectors?

This separate diagnostic uses the first four development cases per family,
never the held-out queries. Reuse is an explanatory control only.
"""
from collections import defaultdict
import csv, gzip, io, json, statistics, subprocess, sys
import numpy as np
from live import ROOT, RESULTS, WORK, write, read
from prepare import TARGET
from inspect_reads import Q, prepare, scan

ARMS=('file','range','file_reuse','range_reuse')
def analyze(layout,raw):
    expected={q:n+','+s for q,n,s in csv.reader((TARGET/'dev.answers').open(),delimiter='\t')}
    coverage=read(WORK/(layout+'-coverage.json'),{})['dev']
    body,*plans=raw.decode().split('\nprofile ')
    rows=csv.DictReader(io.StringIO(body))
    times=defaultdict(list)
    history={};counts={};seats=defaultdict(list);seen=set()
    public=[','.join(rows.fieldnames[:-1])]
    for row in rows:
        q,fam,arm,p,seat=row['id'],row['family'],int(row['arm']),int(row['pass']),int(row['seat'])
        assert (q,arm,p) not in seen and Q[q][0]==fam and row['answer']==expected[q]
        seen.add((q,arm,p))
        assert 0<=arm<=3 and -1<=p<=9 and 0<=seat<=3
        if p==9:continue
        assert int(row['ns'])>0
        public.append(','.join(row[k] for k in rows.fieldnames[:-1]))
        if p<=0:continue
        times[q,arm].append(int(row['ns'])/1e6)
        seats[q,arm].append(seat)
        count=tuple(int(row[k]) for k in ('scans','ranges','chars'))
        assert counts.setdefault((q,arm%2),count)==count
    assert len(seen)==len(Q)*4*11 and len(plans)==len(Q)*4
    assert all(sorted(v)==[0,0,1,1,2,2,3,3] for v in seats.values())
    for line in plans:
        q,arm,record=line.split(' ',2);arm=int(arm)
        assert (q,arm) not in history
        info=json.loads(record)
        scans=list(scan(info))
        query=info['query'];sample=coverage[q]
        phases=[info[k]['total_time']*1000 for k in ('parser','planner','optimizer','physical_planner')]
        groups=sum(v.get('row_groups_scanned',0) for v in scans)
        cpu=sum(v.get('timing',0) for v in scans)
        target=sample['groups'] if arm%2 else sample['files']*(256//int(layout[1:]))
        if Q[q][0] in ('rare','tail','mid','head','top','weighted','union','mixed'):
            assert groups==target,(layout,q,arm,groups,target)
        n,r,length=counts[q,arm%2]
        history[q,arm]=dict(latency_ms=statistics.median(times[q,arm]),
            parse_ms=phases[0],plan_ms=phases[1],bind_ms=info['planner']['binding_time']*1000,
            optimize_ms=phases[2],physical_ms=phases[3],frontend_ms=sum(phases),
            read_bytes=info['io']['total_bytes_read'],cpu_ms=query['cpu_time']*1000,scan_cpu_ms=cpu*1000,
            groups=groups,scans=n,ranges=r,sql_bytes=length)
    out={}
    for family in dict.fromkeys(f for f,k,p in Q.values()):
        ids=[q for q,(f,k,p) in Q.items() if f==family]
        out[family]={'keys':len(ids)}
        for j,name in enumerate(ARMS):
            rec=[history[q,j] for q in ids]
            out[family][name]={key:round(statistics.mean(x[key] for x in rec),6) for key in rec[0]}
        values=np.array([[history[q,j]['latency_ms'] for j in range(4)] for q in ids])
        out[family].update(
            range_penalty_ms=round(float(np.mean(values[:,1]-values[:,0])),6),
            after_reuse_ms=round(float(np.mean(values[:,3]-values[:,2])),6),
            premium_saved_ms=round(float(np.mean(values[:,1]-values[:,0]-values[:,3]+values[:,2])),6))
        if family in ('rare','tail','mid','union','top'):
            print(layout,family,'mean of paired medians',np.mean(values,axis=0).round(2),
                  'planning',*[round(out[family][k]['frontend_ms'],2) for k in ARMS])
    t=RESULTS/'timings'
    t.mkdir(exist_ok=True)
    (t/f'planner-{layout}.csv.gz').write_bytes(gzip.compress(('\n'.join(public)+'\n').encode(),mtime=0))
    write(RESULTS/f'planner-{layout}.json',dict(checked=len(seen),families=out))

if __name__=='__main__':
    for layout in sys.argv[1:]:
        assert layout in ('u32','u1')
        prepare(layout)
        print('profiling',layout,flush=True)
        raw=subprocess.check_output([ROOT/'benchmarks/vm/guests.sh','apple','bash','/scripts/movielens/planner.sh',layout],cwd=ROOT)
        (WORK/(layout+'-planner.txt')).write_bytes(raw)
        analyze(layout,raw)
