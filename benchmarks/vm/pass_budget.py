"""Time cuts needed to reach the target on recorded complete passes."""
from pathlib import Path
import csv
from goal_report import SUITE,EXPANDED

FOLDER=Path('benchmarks/results/goal')
PHRASES=['phrases100','top100','report-Q14-100','report-Q15-100']
ADDED=[k for k in EXPANDED if k not in SUITE]


def read(stem):
    passes=[]
    for direction in 'ab':
        with (FOLDER/f'{stem}-{direction}.csv').open() as f:
            rows=list(csv.DictReader(f))
        for batch in range(1,7):
            times=[x for x in rows if int(x['round'])==batch]
            assert len(times)==36
            def measured(e):
                values={x['case']:int(x['us']) for x in times if x['engine']==e}
                assert set(values)==set(EXPANDED) and min(values.values())>0
                return values
            z=measured('table')
            d=measured('duck')
            diff=sum(z.values())-sum(d.values())/2
            passes.append((direction.upper()+str(batch),diff,z))
    return passes


def required(rows,keys,n):
    """Return a fraction of original ZeroLang time on just the selected queries."""
    misses=[(gap,sum(z[k] for k in keys)) for _,gap,z in rows]
    result=sorted(max(0,gap)/available for gap,available in misses)[n-1]
    assert sum(available*result>=gap-1e-5 for gap,available in misses)>=n
    if result>0:
        assert sum(available*(result-1e-7)>=gap for gap,available in misses)<n
    return result


def main():
    a=read('sweep47')
    b=read('press47')
    print('# How far from 2× on complete passes?\n')
    print('The [original 12 passes](sweep47.md) and [12 passes with counters](press47.md) '
          'ran under different conditions. Each row asks what would happen if the selected '
          'ZeroLang queries took a uniform percentage less time. All DuckDB times and other '
          'ZeroLang times stay fixed. These are hypothetical savings on recorded observations. '
          'They are separate from the release measures. Nine passes illustrates 75% coverage.\n')
    print('For one pass, subtract half of DuckDB’s elapsed total from ZeroLang’s total. '
          'Divide any positive shortfall by the ZeroLang time for the selected queries. '
          'The ninth smallest fraction gives the cut needed in nine passes. A dash means '
          'even eliminating the selected time would leave the target out of reach.\n')
    print('| Scope | Standard 9/12 | With counters 9/12 | Standard 12/12 | With counters 12/12 |')
    print('|---|---:|---:|---:|---:|')
    groups=[('All 18',list(EXPANDED)),('Q6, Q13, Q14 and Q15',PHRASES),('Four added reports',ADDED)]
    for label,keys in [*groups,*[(label,[k]) for k,label in EXPANDED.items()]]:
        values=[required(rows,keys,n) for n in (9,12) for rows in (a,b)]
        print('| '+label+' | '+' | '.join(f'{r:.2%}' if r<1 else '—' for r in values)+' |')
    for rows,name in [(a,'Standard'),(b,'With counters')]:
        print(f'\n## {name}\n')
        print('A positive gap in milliseconds is time still to save. Each query’s gap uses '
              'its own DuckDB time. A surplus elsewhere can offset a shortfall.\n')
        print('| Pass | ZeroLang ms | DuckDB ms | Speedup | Gap ms | Cut across all |')
        print('|---|---:|---:|---:|---:|---:|')
        for label,gap,z in rows:
            time=sum(z.values())
            duck=2*(time-gap)
            print(f'| {label} | {time/1000:.2f} | {duck/1000:.2f} | {duck/time:.2f}× | '
                  f'{gap/1000:+.2f} | {max(0,gap)/time:.2%} |')


if __name__=='__main__':
    main()
