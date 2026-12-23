"""Time identical v47 images beside direct offsets on the same four-way schedule."""
from math import sqrt
from pathlib import Path
from statistics import median
import sys

from goal_report import EXPANDED
from trial_summary import read


def report(folder,bin_path,stem='noise48'):
    controls=(bin_path/'v47').read_bytes()
    assert (bin_path/'control-copy').read_bytes()==controls
    assert (bin_path/'stream-direct').read_bytes()!=controls
    orders=[read(folder/f'{stem}-{suffix}.csv','v47',bin_path) for suffix in 'ab']
    assert orders[0][1]==orders[1][1][::-1]
    assert orders[0][3]==orders[1][3]
    assert all(o[2]==24 and o[4] for o in orders)
    assert list(orders[0][0])==list(orders[1][0])[::-1]==['control-copy','stream-direct']
    print('## Repeating the same executable under two names\n')
    print('Both copies of v47 are byte-identical. The audit compares the staged files '
          'and the checksums recorded by the two guest runs. Each input has four '
          'complete blocks of twelve rounds. Both controls, DuckDB and direct offsets '
          'occupy every timing position equally often. Each engine follows every '
          'other equally often within a block including the preceding round.\n')
    print('Ratios use medians of matched rounds. A and B reverse the queries and '
          'exchange candidate positions. Above one favors the copy or the experimental '
          'reader. The last two columns count blocks where direct offsets beat both '
          'controls and blocks where it lost to both. There are no dropped calls.\n')
    print('| Query | Copy A | Copy B | Direct vs v47 | Direct vs copy | Direct vs DuckDB | Won both | Lost both |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    details=[]
    for case in orders[0][1]:
        samples=[]
        for data,*_ in orders:
            for (base,d,copy),(same,db,trial) in zip(data['control-copy'][case],
                    data['stream-direct'][case],strict=True):
                assert base==same and d==db
                samples.append((base/copy,base/trial,copy/trial,d/trial,sqrt(base*copy)/trial))
        def mid(j,part=samples):
            return median(v[j] for v in part)
        blocks=[samples[i:i+12] for i in range(0,48,12)]
        won=sum(min(mid(1,g),mid(2,g))>1 for g in blocks)
        lost=sum(max(mid(1,g),mid(2,g))<1 for g in blocks)
        name=EXPANDED.get(case,case)
        print(f'| {name} | {mid(0,samples[:24]):.3f}× | {mid(0,samples[24:]):.3f}× | '
              f'{mid(1):.3f}× | {mid(2):.3f}× | {mid(3):.2f}× | {won}/4 | {lost}/4 |')
        def span(j):
            values=[mid(j,g) for g in blocks]
            return f'{min(values):.3f}–{max(values):.3f}×'
        details.append((name,span(0),span(4),mid(4,samples[:24]),mid(4,samples[24:]),mid(4)))
    print('\n### Variation between blocks\n')
    print('Each reference time is the geometric mean of both v47 calls in that round. '
          'Ranges show the four block medians. A single series of identical runs measures '
          'variability during this experiment only. It cannot set a universal threshold.\n')
    print('| Query | Copy vs v47 | Direct vs reference | A | B | All |')
    print('|---|---:|---:|---:|---:|---:|')
    for name,c,t,a,b,total in details:
        print(f'| {name} | {c} | {t} | {a:.3f}× | {b:.3f}× | {total:.3f}× |')
    print(f'\nSee the [elapsed and CPU results]({stem}-summary.md) and '
          f'[host paging data]({stem}-paging.md).')


if __name__=='__main__':
    report(Path(sys.argv[1]),Path('.build/runtime-bin'),*sys.argv[2:])
