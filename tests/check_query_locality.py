"""Compare the locality report with raw time and guest counter lines."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,'benchmarks/vm')
from paired_lists import TRACES, EXPANDED


def independent(tags):
    totals = defaultdict(list)
    for tag in tags:
        for side in 'ab':
            stem=TRACES/f'{tag}-{side}'
            with stem.with_suffix('.csv').open() as f:
                records=list(csv.DictReader(f))
            raw=[line[6:] for line in stem.with_suffix('.log').read_text().splitlines()
                 if line.startswith('usage,')]
            for row,usage in zip(records,csv.DictReader(raw),strict=True):
                assert all(usage[k]==v for k,v in row.items())
                if row['round']=='0' or row['engine'] not in ('table','duck'):
                    continue
                t,c,b=(int(usage[k]) for k in ('us','cpu_us','read_bytes'))
                totals[row['case'],row['engine']].append((t/1000,c/1000,b/1048576,c/t))
    assert {k for k,_ in totals}==set(EXPANDED)
    assert len(set(map(len,totals.values())))==1
    return totals


def check(file,repeat,*lists):
    lines=file.read_text().splitlines()
    assert lines[0].startswith('# Repeating a query')
    a,b=independent([repeat]),independent(lists)
    for k,label in EXPANDED.items():
        entries=[[v.strip() for v in r.split('|')[2:-1]] for r in lines if r.startswith('| '+label+' |')]
        gap,*resources=entries
        assert len(resources)==2
        for row,name in zip(resources,('table','duck'),strict=True):
            data=[x[k,name] for x in (a,b)]
            assert row[:2]==[f'{sum(u[2]>0 for u in d)}/{len(d)}' for d in data]
            for i,places in enumerate((2,1,2)):
                for j in range(2):
                    v=median(u[(2,1,3)[i]] for u in data[j])
                    assert abs(float(row[2+i*2+j])-v)<=.500001*10**(-places)
        z0,z1,d0,d1=[median(u[0] for u in x[k,name]) for name in ('table','duck') for x in (a,b)]
        g0,g1=z0-d0/2,z1-d1/2
        for value,printed in zip((z0,z1,d0,d1,g0,g1,g1-g0),gap,strict=True):
            assert abs(value-float(printed.replace(',','')))<.005001
    print('Verified all 18 gap changes and 36 resource comparisons')


if __name__=='__main__':
    check(Path(sys.argv[1]),*sys.argv[2:])
