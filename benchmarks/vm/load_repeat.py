"""Keep both repetitions of the identical 18-query resident-reader study."""
from collections import defaultdict
import csv
from statistics import median
import subprocess
import sys
from request_sweep import ENGINES, TRACES, EXPANDED, VM

RUNS=('idleMain48','idleRepeat48')
KEYS=list(EXPANDED)
HEADS=('engine','block','pass','case','seat')
FIELDS=('us','stop_us','cpu_us','kernel_us','read_bytes')


def collect(tag):
    subprocess.run([sys.executable,VM/'request_sweep.py',tag,'expanded','--audit'],
                   stdout=subprocess.DEVNULL,check=True)
    result={}
    loads={}
    for side in 'ab':
        with (TRACES/f'{tag}-{side}-load.csv').open() as f:
            samples=[float(r['load_1m']) for r in csv.DictReader(f)]
            loads[side]=(min(samples),median(samples),max(samples))
        with (TRACES/f'{tag}-{side}.csv').open() as f:
            for r in csv.DictReader(f):
                item=(side,*(r[k] for k in HEADS))
                assert item not in result
                result[item]=[int(r[k]) for k in FIELDS]
    assert len(result)==2592
    return result,loads


def combine(data):
    groups=defaultdict(dict)
    for (s,e,b,p,k,seat),(t,stop,cpu,system,read) in data.items():
        response=groups[s,int(b),int(p)].setdefault(e,{})
        assert k not in response
        response[k]=(t+stop,cpu,system,read)
    assert len(groups)==24 and all(set(g)==set(ENGINES) for g in groups.values())
    return groups


def value(g,e,index=0):
    return sum(g[e][k][index] for k in KEYS)


def metrics(rows,e):
    listed=[value(g,'duck')/value(g,e) for g in rows]
    medians=[median(value(g,e,i) for g in rows) for i in range(4)]
    times=[sum(median(g[engine][k][0] for g in rows) for k in KEYS) for engine in [e,'duck']]
    return *medians,times[1]/times[0],median(listed),sum(t>=2 for t in listed)


def report():
    for suffix in ('-drivers.sha256','-protocol.txt','-readers.txt'):
        assert (TRACES/(RUNS[0]+suffix)).read_bytes()==(TRACES/(RUNS[1]+suffix)).read_bytes()
    inputs=[collect(t) for t in RUNS]
    assert list(inputs[0][0])==list(inputs[1][0])
    first,again=[combine(data) for data,_ in inputs]
    print('# The same six engines before and after a host load spike\n')
    print('Both studies used the same guest, executables, files, 18 queries, process lifetimes '
          'and ordering. Each ran all 2,592 timed calls and checked every answer. '
          'A and B reverse both query and seat order. Each reader runs two lists per block. '
          'Session shutdown is charged to the last query before exit. Each comparison to DuckDB '
          'uses DuckDB from its own run. No calls or blocks were removed.\n')
    print('Load is the Mac’s one-minute load average sampled at five-second intervals, '
          'including the start and end. It measures the whole host. Guest CPU, kernel time '
          'and disk activity include every process in the guest cgroup during a call. '
          'They exclude final shutdown. Other host activity, caching and paging can all change '
          'between runs. These measurements cannot isolate the effect of any one Mac process.\n')
    print('| Run | Order | Minimum | Median | Peak |')
    print('|---|---|---:|---:|---:|')
    for name,tag,(_,loads) in zip(('Original','Repeat'),RUNS,inputs,strict=True):
        for side,(lo,mid,hi) in loads.items():
            print(f'| [{name}]({tag}-{side}-load.csv) | {side.upper()} | {lo:.2f} | {mid:.2f} | {hi:.2f} |')
    print('\n## All passes\n')
    print('Times are median complete passes in milliseconds. Summed uses the sum of '
          'per-query medians. Median pass uses the paired ratio of whole-list totals. '
          'The last column counts actual passes reaching 2×.\n')
    print('| Run | Order | Reader | Wall ms | CPU ms | Kernel ms | Reads MiB | Summed | Median pass | Reached |')
    print('|---|---|---|---:|---:|---:|---:|---:|---:|---:|')
    for side in ('a','b','both'):
        for engine in ENGINES:
            for label,tag,groups in zip(('Original','Repeat'),RUNS,[first,again],strict=True):
                part=[g for (s,_,_),g in groups.items() if side in ('both',s)]
                wall,cpu,system,read,total,ratio,hits=metrics(part,engine)
                assert cpu>=system>=0 and read>=0
                extras='— | — | —' if engine=='duck' else f'{total:.3f}× | {ratio:.3f}× | {hits}/{len(part)}'
                print(f'| [{label}]({tag}.md) | {side.title()} | {engine} | {wall/1000:.2f} | '
                      f'{cpu/1000:.2f} | {system/1000:.2f} | {read/2**20:.1f} | {extras} |')
    print('\n## Matched sessions and memory inheritance\n')
    print('Every entry adds two consecutive passes by one engine in a block. The comparison '
          'matches side, block, seat and reader across runs. Values above one mean the '
          'same reader was faster on the repeat. The rightmost columns compare idle record '
          'exclusion with the same executable flow requesting normal inheritance instead. '
          'This comparison uses each run’s own groups.\n')
    print('| Order | Block | DuckDB | v47 | Idle | Advice / idle original | Advice / idle repeat |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    def block(d,s,b,e):
        return sum(value(d[s,b,p],e) for p in (1,2))
    ratios=[]
    for s in 'ab':
        for b in range(6):
            rel=[block(first,s,b,e)/block(again,s,b,e) for e in ('duck','v47','channel-idle')]
            adj=[block(d,s,b,'channel-advice')/block(d,s,b,'channel-idle') for d in (first,again)]
            ratios.append(rel+adj)
            print(f'| {s.upper()} | {b+1} | '+' | '.join(f'{v:.3f}×' for v in ratios[-1])+' |')
    print('| Median | All | '+' | '.join(f'{median(v):.3f}×' for v in zip(*ratios,strict=True))+' |')
    print('\n## Changes by query\n')
    print('Medians in milliseconds. Percent change is the change in each engine’s own median '
          'from the original to the repeat. A negative value means less time.\n')
    print('| Query | DuckDB first | Repeat | Change | v47 first | Repeat | Change | Idle first | Repeat | Change |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for key in KEYS:
        line=[EXPANDED[key]]
        for engine in ('duck','v47','channel-idle'):
            a,b=[median(g[engine][key][0] for g in groups.values())/1000 for groups in (first,again)]
            line.extend([f'{a:.2f}',f'{b:.2f}',f'{b/a-1:+.1%}'])
        print('| '+' | '.join(line)+' |')
    print('\n[First study](idleMain48.md) · [Repeat](idleRepeat48.md) · [Calculation](../../vm/load_repeat.py)')


if __name__=='__main__':
    assert __debug__
    report()
