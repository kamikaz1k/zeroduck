"""Validate and summarize raw per-process events and rotating trials."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import median
import sys

root = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'results/rank'
digests = {}

def logs(tag, binaries, cases):
    lines = (root/f'{tag}.log').read_text().splitlines()
    assert len(lines) == len(binaries) + len(cases), tag
    for name, line in zip(binaries, lines):
        digest, path = line.split()
        assert Path(path).name == name and len(digest) == 64
        if name != 'probe':
            assert digests.setdefault(name, digest) == digest
    for case,line in zip(cases,lines[len(binaries):], strict=True):
        name, digest, dash = line.split()
        assert name == case and dash == '-' and digests.setdefault(case,digest) == digest

def metrics(rows, scalar):
    assert len(rows)==(18 if scalar else 20) and len({x['hz'] for x in rows})==1
    parent = {x['pc']:x for x in rows if x['pc'] not in (8794,8798)}
    assert set(parent)==({8786,8802} if scalar else {8786,8802,8806,8810})
    assert len({r['pid'] for r in parent.values()})==1
    start = {x['pid']:x for x in rows if x['pc']==8794}
    end = {x['pid']:x for x in rows if x['pc']==8798}
    assert len(start)==8 and start.keys()==end.keys()
    ticks = {pc:x['ticks'] for pc,x in parent.items()}
    if not scalar:
        assert ticks[8802] <= ticks[8806] <= ticks[8810]
    for pid in start:
        assert ticks[8786] <= start[pid]['ticks'] <= end[pid]['ticks'] <= ticks[8802]
    ms = 1000 / rows[0]['hz']
    def total(k):
        return sum(x[k] for x in end.values())
    def delta(k):
        return total(k)-sum(x[k] for x in start.values())
    keys = total('keys')
    workers = [x['keys'] for x in end.values()]
    wall = [(end[p]['ticks']-start[p]['ticks'])*ms for p in end]
    return [(ticks[8802]-ticks[8786])*ms, 0 if scalar else (ticks[8810]-ticks[8806])*ms, median(wall), max(wall),
            sum(n>0 for n in workers), max(workers)*100/keys, keys, total('reserved'),
            total('conflicts')/keys, total('matched')/keys, delta('minflt'), delta('majflt'),
            delta('us')/1000,delta('sys')/1000]

def events(tag, size, n):
    cases = defaultdict(lambda:defaultdict(list))
    for row in csv.DictReader((root/f'{tag}.csv').open()):
        cases[row.pop('case')][int(row.pop('round'))].append({k:int(v) for k,v in row.items()})
    assert len(cases)==size
    logs(tag, ['probe','table','duckdb'], cases)
    print(f'\n## [{tag}]({tag}.csv)\n')
    print('| Workload | Launch to reap ms | Rank ms | Median worker ms | Longest ms | Workers with keys | Peak share % | Lookups | Reservations | Extra probes/key | Byte checks/key | Minor faults | Major faults | User ms | System ms |')
    print('|---'+'|---:'*14+'|')
    for case, rounds in cases.items():
        assert set(rounds)==set(range(n+1))
        values = [metrics(rounds[i], case.startswith('phrases')) for i in range(n+1)]
        cols = [median(col) for col in zip(*values[1:])]
        print('| '+case+' | '+' | '.join(f'{x:,.0f}' if j in (4,6,7,10,11) else f'{x:.3f}' if j in (8,9) else f'{x:.2f}' for j,x in enumerate(cols))+' |')

def trials(tag, variants, size=12, n=8):
    engines = ['table','duck',*variants]
    cases = defaultdict(lambda:defaultdict(dict))
    for row in csv.DictReader((root/f'{tag}.csv').open()):
        case,r,k,e,us = row.values()
        r,k = int(r),int(k)
        assert 0<=k<len(engines) and engines[(r+k)%len(engines)]==e and int(us)>0
        assert e not in cases[case][r]
        cases[case][r][e] = int(us)/1000
    assert len(cases)==size
    logs(tag, ['table','duckdb',*[v for v in variants if v!='rowgroups']], cases)
    print(f'\n## [{tag}]({tag}.csv)\n')
    print('| Workload | v32 | DuckDB | '+' | '.join(v+' ms · paired speedup · wins' for v in variants)+' |')
    print('|---'+'|---:'*len(engines)+'|')
    for case, rounds in cases.items():
        assert set(rounds)==set(range(n+1)) and all(set(r)==set(engines) for r in rounds.values())
        runs=[rounds[i] for i in range(1,n+1)]
        vals=[f'{median(r[e] for r in runs):.2f}' for e in engines]
        for i,v in enumerate(variants,2):
            ratios=[r['table']/r[v] for r in runs]
            vals[i]+=f' · {median(ratios):.2f}× · {sum(x>1 for x in ratios)}/{n}'
        print('| '+case+' | '+' | '.join(vals)+' |')

print('# Grouping profiles and timings\n')
print('Diagnostic medians exclude warmups. Worker CPU and faults sum per-process deltas. Peak share uses key lookups. '
      'The uninstrumented trials show warm median milliseconds, median paired v32 / trial and trial wins.')
events('events',20,5)
events('tag-events',12,3)
events('bank-events',12,3)
events('mix-events',12,3)
events('local-events',12,3)
events('distinct-v32',2,3)
events('distinct-local',2,3)
trials('schedules',['rowgroups'],4,12)
trials('probe',['group-word','group-wide'])
trials('tag-repeat',['group-tag','group-tag-eq'])
trials('bank',['group-8m','group-16m'])
trials('mix',['mix-8m','mix-16m','mix-32m'],12,10)
trials('local',['group-local','mix-local'],18)
trials('phrases',['mix-local'],4,6)
trials('recheck',['mix-local','mix-16m','mix-32m'],6,10)
