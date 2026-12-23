"""Verify the ablation groups, exact CPU samples and totals from the source logs."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/vm'))
import hint_effect as h


def verify(tag):
    row=h.plans(h.VM/'trials48.tsv')[tag]
    groups=h.sets(h.collect('paths48',True))
    assert set(groups['Hint'])=={'phrases100','top100','report-Q14-100','report-Q15-100'}
    assert set(groups['Changed'])==set(groups['Hint'])|{'report-Q9-100','report-Q11-100'}
    for left,right in [('Changed','Untouched'),('Hint','No hint')]:
        assert sorted(groups[left]+groups[right])==sorted(groups['All'])
    names=('table',*row['candidates'].split(),'duck')
    h.check_readers((row['baseline'],*names[1:-1]))
    if len(sys.argv)==1:
        print('Control binaries and disjoint coverage sets verified')
        return
    obs=h.load_rows(row,h.TRACES)
    raw=defaultdict(dict)
    rounds=int(row['rounds'])
    for i,direction in enumerate('ab'):
        with (h.TRACES/f'{tag}-{direction}-stats.csv').open() as source:
            for x in csv.DictReader(source):
                r=int(x['round'])
                if r:
                    k=x['case']
                    e=names.index(x['engine'])
                    item=int(x['us'])
                    assert obs[k][i][r-1][0][e]==item/1000
                    assert obs[k][i][r-1][1][e]==int(x['cpu_us'])
                    assert r not in raw[k,e,i]
                    raw[k,e,i][r]=item
    assert len(raw)==18*5*2 and all(len(t)==rounds for t in raw.values())
    for cases in groups.values():
        for direction in range(3):
            sides=[direction] if direction<2 else [0,1]
            ms=[sum(median(us for i in sides for us in raw[k,e,i].values()) for k in cases)/1000
                for e in range(5)]
            result=h.summary(obs,cases,direction)
            truth=ms+[ms[e]/ms[j] for e,j in [(0,1),(0,3),(2,3),(4,3)]]
            assert len(truth)==len(result) and all(abs(x-y)<1e-8 for x,y in zip(result,truth))
    print(f'Checked {2*18*5*rounds:,} wall and CPU pairs across 15 aggregates')


if __name__=='__main__':
    assert __debug__
    verify(sys.argv[1] if len(sys.argv)>1 else 'quiet48')
