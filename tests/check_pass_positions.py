"""Independently split the passes by observed engine position in the raw data."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/vm'))
from pass_positions import positions, stats, verified
from paired_lists import TRACES


def check(tag):
    reader,keys,passes=verified(tag)
    table=defaultdict(dict)
    for side in 'ab':
        with (TRACES/(tag+'-'+side+'-stats.csv')).open() as f:
            for row in csv.DictReader(f):
                n=int(row['round'])
                if n:
                    table[side,n][row['engine'],row['case']]=row
    assert len(table)==len(passes)
    touched=['phrases100','top100','report-Q9-100','report-Q11-100','report-Q14-100','report-Q15-100']
    selected=positions(passes)
    for label,rows in selected.items():
        items=[]
        for i,entry in enumerate(table.values()):
            before=int(entry[reader,keys[0]]['position'])<int(entry['table',keys[0]]['position'])
            if label=='All' or before==(label=='Trial first'):
                assert passes[i] is rows[len(items)]
                items.append(entry)
        assert len(items)==len(rows)
        for subset in (keys,touched,[k for k in keys if k not in touched]):
            values=[]
            for entry in items:
                def sums(field):
                    return [sum(int(entry[engine,k][field]) for k in subset)
                            for engine in ('table',reader,'duck')]
                a,b,d=sums('us')
                x,y,_=sums('cpu_us')
                u,v,_=sums('read_bytes')
                values.append([a/b,x/y,u/1048576,v/1048576,d/a,d/b,b<a,2*a<=d,2*b<=d])
            expected=tuple((median if i<6 else sum)(col) for i,col in enumerate(zip(*values,strict=True)))
            assert stats(reader,subset,rows)==expected
    print(f'{tag} verified {len(table)} passes and nine sets of position statistics')


if __name__=='__main__':
    assert __debug__ and len(sys.argv)>1
    for arg in sys.argv[1:]:
        check(arg)
