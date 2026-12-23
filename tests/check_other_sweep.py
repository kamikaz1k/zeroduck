"""Recompute independent two-engine sweep scores directly from integer timings."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import geometric_mean, median
import sys

from_root=Path('benchmarks/results/goal')


def check(tag):
    assert __debug__
    n,*args=(from_root/f'{tag}-protocol.txt').read_text().split()
    assert n=='8' and args[:4]==['v47','direct-index-next','direct-index-next','v47']
    keys=args[4:]
    assert len(set(keys))==len(keys)==14
    report=(from_root/f'{tag}.md').read_text().splitlines()
    groups=defaultdict(list)
    for index,reader in enumerate(args[:4],1):
        for direction,ordering in [('a','Forward'),('b','Reverse')]:
            expected=keys if direction=='a' else keys[::-1]
            with (from_root/f'{tag}-{index}-{direction}.csv').open() as f:
                rows=list(csv.DictReader(f))
            assert len(rows)==9*2*14
            for i in range(9):
                measured={}
                for seat in (0,1):
                    block=rows[28*i+14*seat:28*i+14*(seat+1)]
                    name=block[0]['engine']
                    assert [r['case'] for r in block]==expected
                    assert name==['table','duck'][(seat+i)%2]
                    assert all(int(r['round'])==i and r['engine']==name and int(r['position'])==seat for r in block)
                    measured[name]={r['case']:int(r['us']) for r in block}
                if i:
                    for label in (f'Study {index}',ordering,'Both'):
                        groups[reader,label].append(measured)
    assert len(groups)==10
    for (reader,label),passes in groups.items():
        assert len(passes)==(32 if label=='Both' else 16)
        pairs=[[sum(r[e].values()) for e in ('table','duck')] for r in passes]
        speed=median(d/z for z,d in pairs)
        wins=sum(d>=2*z for z,d in pairs)
        geo=geometric_mean(median(r['duck'][k]/r['table'][k] for r in passes) for k in keys)
        z,d=[sum(median(r[e][k] for r in passes) for k in keys)/1000 for e in ('table','duck')]
        cells=[reader,label,f'{geo:.3f}×',f'{d/z:.3f}×',f'{z:,.1f}',f'{d:,.1f}',
               f'{z-d/2:+.1f}',f'{speed:.3f}×',f'{wins}/{len(passes)}',f'{max(0,1-speed/2):.1%}']
        assert report.count('| '+' | '.join(cells)+' |')==1,cells
    print('64 passes, 896 pairs, four studies and ten standalone score rows checked')


if __name__=='__main__':
    check(sys.argv[1])
