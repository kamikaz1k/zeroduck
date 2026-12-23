"""Compare pooled v47 estimates with the individual raw timing files."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import geometric_mean, median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/vm'))
from control_distance import controls, score, TRACES


def check(studies):
    observed=[]
    source=[]
    for tag,measurements in studies.items():
        data=defaultdict(dict)
        for side in 'ab':
            with open(TRACES/f'{tag}-{side}.csv') as stream:
                for row in csv.DictReader(stream):
                    if int(row['round']) and row['engine'] in ('table','duck'):
                        key=row['engine'],row['case']
                        current=data[side,row['round']]
                        assert key not in current
                        current[key]=int(row['us'])
        for raw,record in zip(data.values(),measurements,strict=True):
            assert len(raw)==len(record)*2
            for q,(z,d) in record.items():
                assert raw['table',q]==z and raw['duck',q]==d
        observed.extend(measurements)
        source.extend(data.values())
    keys=list(observed[0])
    for subset in [keys,*([q] for q in keys)]:
        test=score(observed,subset)
        reader,db=[[sum(r[e,k] for k in subset) for r in source] for e in ('table','duck')]
        ratios=[d/z for z,d in zip(reader,db,strict=True)]
        z,d=[sum(median(r[e,k] for r in source) for k in subset) for e in ('table','duck')]
        paired=geometric_mean(median(r['duck',k]/r['table',k] for r in source) for k in subset)
        assert test['n']==len(source) and test['hit']==sum(2*a<=b for a,b in zip(reader,db))
        assert test['r']==median(ratios) and test['g']==paired
        assert abs(test['s']-d/z)<1e-10 and abs(test['gap']-(2*z-d)/2000)<1e-9
        assert abs(test['pass_gap']-median(2*a-b for a,b in zip(reader,db))/2000)<1e-9
        assert 0<=test['need']<1
        after=median(d/(z*(1-test['need'])) for z,d in zip(reader,db))
        assert abs(after-max(2,median(ratios)))<1e-10
    print(f'{len(studies)} studies, {len(source)} v47 passes and {len(keys)} queries from raw calls')


if __name__=='__main__':
    assert __debug__
    for campaigns in controls().values():
        check(campaigns)
