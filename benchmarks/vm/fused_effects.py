"""Marginal effects of the scalar layout and initial count in a five-engine trial."""
from contextlib import redirect_stdout
from statistics import median
from pathlib import Path
import sys

from factors import observations, compare, totals, fmt
from goal_report import EXPANDED
from trial_orders import BIN, VM, plans, run
from trial_summary import read

NAMES=('v47','direct-index-next','fused-sign','fused-once')


def report(folder,tag):
    plan=plans(VM/'trials48.tsv')[tag]
    assert (plan['baseline'],*plan['candidates'].split())==NAMES
    with redirect_stdout(sys.stderr):
        run(plan,folder,audit=True)
    orders=[read(folder/f'{tag}-{side}.csv',NAMES[0],BIN) for side in 'ab']
    a,b=orders
    assert a[1]==b[1][::-1] and a[2]==b[2]==20 and a[3]==b[3]
    data={k:[observations(d,NAMES,k) for d in orders] for k in a[1]}
    real=[k for k in data if k.startswith('phrases') or k.startswith('exact-')]
    generated=[k for k in data if k.endswith('-exact')]
    controls=[k for k in data if k not in real+generated]
    assert len(real)==6 and len(generated)==20 and len(controls)==12
    print('# What the two scalar changes add to the combined reader\n')
    print('All four readers and DuckDB ran in the same 40 rounds per query. '
          'Combined uses the direct offset stream, smaller reducer index and next-slot prefetch. '
          'Sign packs the scalar presence bit with the length. Once also counts the '
          'winning PLAIN insertion at publication. Both changes apply only to scalar byte '
          'DISTINCT. The real cases include two search-phrase scales and four other fields. '
          'The generated keys vary width, order, cardinality and encoding. The remaining '
          'queries are controls. A and B reverse both query and candidate order. '
          f'[Reader names and checks]({tag}-summary.md)\n')
    print('The totals sum independent per-query median milliseconds. '
          'Larger ratios favor the reader on the right. These are subsets, separate from '
          'the complete pass and release results.\n')
    print('| Subset | Order | v47 | Combined | Sign | Once | DuckDB | Combined / Sign | Sign / Once | Combined / Once | DuckDB / Once |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for name,keys in [('Real',real),('Generated',generated),('Controls',controls)]:
        for label,indices in [('A',[0]),('B',[1]),('Both',[0,1])]:
            t=totals([[v for i in indices for v in data[k][i]] for k in keys])
            ratios=(t[1]/t[2],t[2]/t[3],t[1]/t[3],t[4]/t[3])
            print('| '+' | '.join([name,label,*(f'{v:.2f}' for v in t),*map(fmt,ratios)])+' |')
    print('\n## Paired changes by query\n')
    print('Each ratio is the median of same-round elapsed-time ratios. The saving, wins '
          'and CPU ratio compare Once with Combined. CPU includes other guest work. '
          'Small changes can also appear on unaffected controls.\n')
    print('| Query | Combined / Sign A | B | Sign / Once A | B | Combined / Once A | B | Saved ms | Wins | CPU | DuckDB / Once |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for key in [*real,*generated,*controls]:
        by_side=data[key]
        merged=by_side[0]+by_side[1]
        ratios=[fmt(compare(s,i,j)) for i,j in [(1,2),(2,3),(1,3)] for s in by_side]
        delta=[v[1]-v[3] for v,c in merged]
        print('| '+' | '.join([EXPANDED.get(key,key),*ratios,f'{median(delta):+.2f}',
                              f'{sum(d>0 for d in delta)}/{len(delta)}',
                              fmt(compare(merged,1,3,1)),fmt(compare(merged,4,3))])+' |')


if __name__=='__main__':
    assert __debug__
    report(Path('benchmarks/results/goal'),sys.argv[1])
