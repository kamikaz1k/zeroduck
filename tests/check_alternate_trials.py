"""Cross-check pooled effects independently of the factor helper."""
from collections import defaultdict
import csv
from statistics import median
import sys

sys.path.insert(0,'benchmarks/vm')
from alternate_trials import ALTERNATE, TRACES, check_script


def audit(tag):
    check_script()
    keys,n,base,readers,cross=(TRACES/(tag+'-protocol.txt')).read_text().rstrip().split('\t')
    assert keys.split()==list(ALTERNATE) and base=='v47' and cross=='1'
    engines=['table',*readers.split(),'duck']
    data=defaultdict(dict)
    for side in 'ab':
        with (TRACES/f'{tag}-{side}-stats.csv').open() as f:
            for row in csv.DictReader(f):
                if row['round']=='0':
                    continue
                item=(side,int(row['round']),row['case'])
                assert row['engine'] not in data[item]
                data[item][row['engine']]=(int(row['us']),int(row['cpu_us']))
    assert len(data)==2*int(n)*len(ALTERNATE)
    assert all(set(entry)==set(engines) for entry in data.values())
    text=(TRACES/(tag+'.md')).read_text().split('## Paired diagnostics')[0]
    def fields(prefix):
        row,=[x for x in text.splitlines() if x.startswith(prefix)]
        return [f.strip() for f in row.split('|')[1:-1]]
    for name,sides in (('Forward','a'),('Reverse','b'),('Both','ab')):
        actual=fields(f'| All (14) | {name} |')
        sums=[sum(median(point[e][0] for (s,_,k),point in data.items() if k==key and s in sides)
                  for key in ALTERNATE)/1000 for e in engines]
        for value,expected in zip(actual[2:7],sums,strict=True):
            assert abs(float(value)-expected)<0.005001
        z,a,b,c,d=sums
        for value,expected in zip(actual[7:],(z/a,z/c,b/c,d/c),strict=True):
            assert abs(float(value[:-1])-expected)<0.000501
    for key,label in ALTERNATE.items():
        row=fields(f'| {label} |')
        def ratio(a,b,order='ab',col=0):
            pairs=[(p[engines[a]][col],p[engines[b]][col]) for (s,_,k),p in data.items()
                   if k==key and s in order]
            assert len(pairs)==len(order)*int(n)
            return None if not all(x*y for x,y in pairs) else median(x/y for x,y in pairs)
        expected=(ratio(0,1),ratio(0,3),ratio(2,3,'a'),ratio(2,3,'b'),ratio(2,3),
                  ratio(2,3,col=1),ratio(4,3))
        for printed,r in zip([*row[1:7],row[-1]],expected,strict=True):
            assert printed==('—' if r is None else f'{r:.3f}×')
        delta=[(p[engines[2]][0]-p[engines[3]][0])/1000 for (_,_,k),p in data.items() if k==key]
        assert abs(float(row[7])-median(delta))<0.005001
        assert row[8]==f'{sum(d>0 for d in delta)}/{len(delta)}'
    print('Verified the alternate query crossover sums, ratios, CPU and wins from raw calls')


if __name__=='__main__':
    audit(sys.argv[1])
