"""Reconstruct the per-reader gaps from all 1,792 raw pairs."""
from collections import defaultdict
import csv
from io import StringIO
from contextlib import redirect_stdout
from statistics import median
import sys
sys.path.insert(0,'benchmarks/vm')
from standalone_pressure import ALTERNATE,TRACES,describe


def verify():
    series=('otherSolo48','otherRepeat48')
    paired=defaultdict(lambda:defaultdict(list))
    orders=defaultdict(lambda:defaultdict(list))
    text=StringIO()
    with redirect_stdout(text):
        describe(series)
    doc=(TRACES/'standalone48.md').read_text()
    assert text.getvalue()==doc
    for tag in series:
        for i in range(1,5):
            reader='v47' if i in (1,4) else 'direct-index-next'
            for side in 'ab':
                observed=defaultdict(dict)
                with (TRACES/f'{tag}-{i}-{side}.csv').open() as f:
                    for r in csv.DictReader(f):
                        if int(r['round'])==0:
                            continue
                        key=(int(r['round']),r['case'])
                        assert r['engine'] not in observed[key]
                        observed[key][r['engine']]=int(r['us'])
                assert len(observed)==112
                for k in ALTERNATE:
                    pairs=[(p['table'],p['duck']) for (n,q),p in observed.items() if q==k]
                    assert len(pairs)==8
                    paired[reader][k].extend(pairs)
                    orders[reader][k].append(gap(pairs)>0)
    assert len(paired)==2
    for exe,queries in paired.items():
        assert len(queries)==14
        for k,vals in queries.items():
            assert len(vals)==64 and len(orders[exe][k])==8
            report=f'| {exe} | {ALTERNATE[k]} | {gap(vals[:32]):+.2f} | {gap(vals[32:]):+.2f} | '
            report+=f'{gap(vals):+.2f} | {sum(orders[exe][k])}/8 |'
            assert report in doc,report
    print('Two standalone series, all 28 query gap rows and 1,792 timing pairs verified')


def gap(pairs):
    zero,duck=zip(*pairs)
    return median(zero)/1000-median(duck)/2000


if __name__=='__main__':
    verify()
