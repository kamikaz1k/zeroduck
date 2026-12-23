"""Check timing units, orientation and medians from the raw measured rows."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,'benchmarks/vm')
from factors import BIN, VM, plans, read, observations, totals, compare


def check(folder,tag):
    plan=plans(VM/'trials48.tsv')[tag]
    names=(plan['baseline'],*plan['candidates'].split())
    assert len(names)==4
    for suffix in 'ab':
        source=folder/f'{tag}-{suffix}.csv'
        order=read(source,names[0],BIN)
        raw=defaultdict(dict)
        with source.open() as f:
            for row in csv.DictReader(f):
                r=int(row['round'])
                if r>0:
                    raw[row['case'],r][row['engine']]=int(row['us'])
        seq=('table',*names[1:],'duck')
        for q in order[1]:
            items=observations(order,names,q)
            rows=[raw[q,r] for r in range(1,len(items)+1)]
            for i,name in enumerate(seq):
                for j,other in enumerate(seq):
                    expected=median(x[name]/x[other] for x in rows)
                    assert abs(compare(items,i,j)-expected)<1e-10
                ms=median(x[name] for x in rows)/1000
                assert abs(totals([items,items])[i]-2*ms)<1e-9
                assert all(v[0][i]==row[name]/1000 for row,v in zip(rows,items,strict=True))
    print(tag,'checked against raw microseconds in both orders')


if __name__=='__main__':
    assert __debug__
    for tag in sys.argv[1:] or ['bank48']:
        check(Path('benchmarks/results/goal'),tag)
