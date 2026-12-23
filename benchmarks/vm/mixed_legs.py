"""Attribute mixed-list costs using the checked sequence of calls."""
from statistics import median
import subprocess
import sys

from channel_sweep import ENGINES, EXPANDED, REFERENCE, TRACES, VM, check, load


def read(tag):
    subprocess.run([sys.executable,VM/'channel_sweep.py',tag,'--audit'],
                   check=True,stdout=subprocess.DEVNULL)
    keys=list(EXPANDED)
    _,oracle,_=load(REFERENCE,'table',True)
    data={}
    for side,order in [('a',keys),('b',keys[::-1])]:
        batch,_=check(TRACES/f'{tag}-{side}.csv',order,side,oracle)
        data.update(batch)
    assert len(data)==24 and all(len(t)==6*18 for t in data.values())
    return data


def report(tag):
    data=read(tag)
    print('# First request, second pass and workspace costs\n')
    print(f'The [full sequences]({tag}.md) ran twice per process. A starts '
          'with taxi and B with Q15. The first timed request in a new session '
          'includes launching it. The corresponding second request follows 17 '
          'different queries. Median paired differences include differences in '
          'input caching and scheduling. They do not isolate launch time alone. '
          'For comparison, v47 launches on both calls and DuckDB is already open.\n')
    print('| Order | Engine | First request ms | Repeat ms | Paired change ms | Shutdown ms |')
    print('|---|---|---:|---:|---:|---:|')
    for side,k in [('a','taxi'),('b','report-Q15-100')]:
        for exe in ENGINES:
            first,repeat=([data[side,n,p][exe,k]['us']/1e3 for n in range(6)] for p in (1,2))
            stop=[sum(data[side,n,2][exe,j]['stop_us'] for j in EXPANDED)/1e3 for n in range(6)]
            delta=median(a-b for a,b in zip(first,repeat,strict=True))
            print(f'| {side.upper()} | {exe} | {median(first):.2f} | {median(repeat):.2f} | '
                  f'{delta:+.2f} | {median(stop):.2f} |')
    print('\n## Cost of each memory change\n')
    print('The comparison is paired by block and pass. Ratios above 1, positive '
          'savings and fewer faults favor the reader on the right. Memory is the '
          'increase in peak RSS after a reply within that list. The final column '
          'gives just the Q15 change. Every time is in milliseconds. '
          'The two passes in a block share a process.\n')
    print('| Change | Pass | A | B | Combined | Saved ms | Wins | Fewer faults | Extra MiB | Q15 saved ms |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for left,right in [('v47','channel-fresh'),('channel-fresh','channel-keys'),
                       ('channel-keys','channel-small'),('channel-small','channel-all'),
                       ('channel-fresh','channel-all')]:
        for part in (1,2,0):
            samples=[]
            for (side,n,p),rows in data.items():
                if part and p!=part:
                    continue
                def stats(exe):
                    fields=[rows[exe,k] for k in EXPANDED]
                    elapsed=sum(r['us']+r['stop_us'] for r in fields)
                    return (elapsed/1e3,sum(r['faults'] for r in fields),
                            max(r['rss_kib'] for r in fields)/1024,rows[exe,'report-Q15-100']['us']/1e3)
                a,b=stats(left),stats(right)
                samples.append((side,a[0]/b[0],a[0]-b[0],a[1]-b[1],b[2]-a[2],a[3]-b[3]))
            assert len(samples)==(12 if part else 24)
            ratios=[median(row[1] for row in samples if row[0]==s) for s in 'ab']
            ratio,ms,faults,memory,q15=[median(s[i] for s in samples) for i in range(1,6)]
            wins=sum(r[1]>1 for r in samples)
            print(f'| {left} → {right} | {part or "All"} | {ratios[0]:.3f}× | {ratios[1]:.3f}× | '
                  f'{ratio:.3f}× | {ms:+.2f} | {wins}/{len(samples)} | {faults:+,.0f} | '
                  f'{memory:+.1f} | {q15:+.2f} |')


if __name__=='__main__':
    assert __debug__
    report('mixed47')
