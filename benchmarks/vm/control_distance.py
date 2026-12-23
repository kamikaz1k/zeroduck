"""Pool each v47 control once to track observed distance from twice DuckDB."""
from collections import defaultdict
from statistics import geometric_mean, median

from matched_effects import verified
from paired_lists import ALTERNATE, EXPANDED, LABELS, TRACES


def controls():
    sets=defaultdict(dict)
    for path in sorted(TRACES.glob('*-config.txt')):
        tag=path.name.removesuffix('-config.txt')
        if not (TRACES/f'{tag}-evidence.sha256').exists():
            continue
        drivers=TRACES/f'{tag}-drivers.sha256'
        if not drivers.exists() or 'benchmarks/vm/paired_lists.py' not in drivers.read_text():
            continue
        keys=path.read_text().split()[2:]
        if keys not in (list(EXPANDED),list(ALTERNATE)):
            continue
        _,order,passes=verified(tag)
        assert order==keys
        # Never read the trial column as another observation of the control.
        sets[len(keys)][tag]=[{k:(p['table',k][0],p['duck',k][0]) for k in keys} for p in passes]
    return sets


def score(passes,keys):
    times=[tuple(sum(p[k][i] for k in keys) for i in range(2)) for p in passes]
    ratios=sorted(d/z for z,d in times)
    n=len(ratios)
    assert n%2==0 and all(z>0 and d>0 for z,d in times)
    z,d=[sum(median(p[k][i] for p in passes) for k in keys)/1000 for i in range(2)]
    geo=geometric_mean(median(p[k][1]/p[k][0] for p in passes) for k in keys)
    gap=median((a-b/2)/1000 for a,b in times)
    return dict(n=n,z=z,d=d,g=geo,s=d/z,r=median(ratios),hit=sum(x>=2 for x in ratios),
                gap=z-d/2,pass_gap=gap,need=max(0,1-median(ratios)/2))


def table(campaigns,keys):
    reads=[p for trials in campaigns.values() for p in trials]
    pooled=score(reads,keys)
    print(f'## {len(keys)} queries · {pooled["n"]} complete passes\n')
    print('| Control series | Geometric | Summed | v47 ms | DuckDB ms | Summed gap ms | Median pass | At 2× | Median gap ms | Time cut at median |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    def row(label,t):
        print(f"| {label} | {t['g']:.3f}× | {t['s']:.3f}× | {t['z']:,.2f} | {t['d']:,.2f} | "
              f"{t['gap']:+,.2f} | {t['r']:.3f}× | {t['hit']}/{t['n']} | {t['pass_gap']:+,.2f} | {t['need']:.1%} |")
    row('Pooled',pooled)
    for tag,trials in sorted(campaigns.items()):
        row(f'[{tag}]({tag}.md)',score(trials,keys))
    print('\n| Query | v47 ms | DuckDB ms | Median paired | Gap ms | At 2× | Studies short | Min gap ms | Max gap ms |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    items={k:score(reads,[k]) for k in keys}
    assert abs(sum(t['gap'] for t in items.values())-pooled['gap'])<1e-6
    for k,t in sorted(items.items(),key=lambda pair:-pair[1]['gap']):
        gaps=[score(trials,[k])['gap'] for trials in campaigns.values()]
        print(f"| {LABELS[k]} | {t['z']:,.2f} | {t['d']:,.2f} | {t['r']:.3f}× | "
              f"{t['gap']:+,.2f} | {t['hit']}/{t['n']} | {sum(v>0 for v in gaps)}/{len(gaps)} | "
              f"{min(gaps):+,.2f} | {max(gaps):+,.2f} |")
    print()


def report(sets):
    print('# Distance to the goal across matched v47 controls\n')
    print('Each complete pass contributes one installed reader and one DuckDB result, '
          'even when the third executable is a copy. The two workloads have separate '
          'totals. Only audited three-engine runs appear here. Each measured pass '
          'has equal weight within its workload. No pilot or trial result is pooled.\n')
    print('Geometric weights each query equally using its paired median speedup. '
          'Summed divides independent per-query median totals. A pass compares '
          'actual totals in a round. With DuckDB fixed, reducing every observed '
          'v47 time by the same fraction would reach a median 2× at a cut of '
          'max(0, 1 − median pass speedup / 2). This is a scale estimate.\n')
    print('Positive gaps are milliseconds above half the DuckDB time. The individual '
          'query gaps add up to the summed gap before rounding. The median gap '
          'uses whole passes and can differ. Min and max give the range of '
          'per-study query gaps. Studies short counts those with a positive gap.\n')
    assert set(sets)=={18,14}
    table(sets[18],list(EXPANDED))
    table(sets[14],list(ALTERNATE))


if __name__=='__main__':
    assert __debug__
    report(controls())
