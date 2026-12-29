"""Check DuckDB's actual group work for the same exact memberships."""
import csv, io, json, statistics, subprocess, sys
from collections import defaultdict
from live import ROOT, WORK, RESULTS, write, read
from prepare import TARGET
from inspect_reads import Q, prepare, scan

def run(layout,raw):
    # Includes all four answers in a second run with profiling enabled.
    answers={q:n+','+s for q,n,s in csv.reader((TARGET/'dev.answers').open(),delimiter='\t')}
    coverage=read(WORK/(layout+'-coverage.json'),{})['dev']
    csv_part,*lines=raw.decode().split('\nrange ')
    checked=set()
    for row in csv.DictReader(io.StringIO(csv_part)):
        q=row['id'];entry=q,row['pass'],row['engine']
        assert q in Q and entry not in checked and row['answer']==answers[q],entry
        if row['engine']=='DI':assert int(row['groups'])==coverage[q]['groups']
        checked.add(entry)
    assert len(checked)==12*len(Q)
    assert len(lines)==len(Q)
    profile=defaultdict(list)
    for line in lines:
        q,text=line.split(' ',1)
        family,_,_=Q[q]
        stats=json.loads(text)
        nodes=list(scan(stats))
        groups=sum(n.get('row_groups_scanned',0) for n in nodes)
        target=coverage[q]['groups']
        if family in ('rare','tail','mid','head','top','union','mixed','weighted'):
            assert groups==target,(layout,q,groups,target)
        r=dict(scans=len(nodes),scanned=groups,target=target,
               bytes=stats['io']['total_bytes_read'],cpu_s=stats['query']['cpu_time'],
               binding_s=stats['planner']['binding_time'],parser_s=stats['parser']['total_time'])
        profile[family].append(r)
    out={k:{name:statistics.mean(v[name] for v in rows) for name in rows[0]} for k,rows in profile.items()}
    for family in ['rare','tail','mid','head','top','union','mixed']:
        r=out[family]
        print(layout,family,'scans',r['scans'],'scanned',r['scanned'],'target',r['target'],'binding ms',round(1000*r['binding_s'],3))
    write(RESULTS/f'profile-ranges-{layout}.json',dict(families=out,checked=len(checked)))

if __name__=='__main__':
    for layout in sys.argv[1:]:
        assert layout in ('u1','u32')
        prepare(layout)
        raw=subprocess.check_output([ROOT/'benchmarks/vm/guests.sh','apple','bash','/scripts/movielens/profile-ranges.sh',layout],cwd=ROOT)
        (WORK/(layout+'-ranges.txt')).write_bytes(raw)
        run(layout,raw)
