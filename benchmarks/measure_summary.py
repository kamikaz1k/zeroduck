"""Report warm medians and medians of paired speedups."""
import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median


def report(paths):
    for path in paths:
        path=Path(path)
        cases=defaultdict(lambda: defaultdict(dict))
        with path.open() as f:
            for row in csv.DictReader(f):
                k,e,r,t=row.values()
                assert int(r) not in cases[k][e]
                cases[k][e][int(r)]=float(t)
        assert cases, path
        compare='baseline' in next(iter(cases.values()))
        if compare:
            print('| Case-workers | Candidate ms | Control ms | DuckDB ms | Control / candidate | DuckDB / candidate |')
            print('|---|---:|---:|---:|---:|---:|')
        else:
            print('| Case-workers | ZeroLang ms | DuckDB ms | DuckDB / ZeroLang |')
            print('|---|---:|---:|---:|')
        for k,runs in cases.items():
            assert set(runs)==({'join','duck','baseline'} if compare else {'join','duck'})
            for results in runs.values():
                assert results.keys()==set(range(8)),(k,results)
                del results[0]
            new,duck=runs['join'],runs['duck']
            def ratio(other):
                return median(other[i]/new[i] for i in new)
            def latency(run):
                return f'{median(run.values()):.2f}'
            if compare:
                old=runs['baseline']
                print(f'| {k} | {latency(new)} | {latency(old)} | {latency(duck)} | {ratio(old):.2f}× | {ratio(duck):.2f}× |')
            else:
                print(f'| {k} | {latency(new)} | {latency(duck)} | {ratio(duck):.2f}× |')
        print()


if __name__=='__main__':
    report(sys.argv[1:])
