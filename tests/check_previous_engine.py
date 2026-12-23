"""Reconstruct each order directly from cgroup records, including the warmup boundary."""
from collections import defaultdict
import csv
from itertools import groupby
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/vm'))
from paired_lists import TRACES
from previous_engine import batches,group_stats


def check(tag):
    raw=defaultdict(list)
    trial,seen=batches(tag)
    names={'table':'v47',trial:'Trial','duck':'DuckDB'}
    for side in 'ab':
        with (TRACES/f'{tag}-{side}-stats.csv').open() as stream:
            groups=[(engine,list(rows)) for engine,rows in groupby(csv.DictReader(stream),
                                                                 key=lambda r:r['engine'])]
        assert len(groups)>3 and all(len(rows)==18 for engine,rows in groups)
        previous=groups[2][0]
        for engine,rows in groups[3:]:
            assert previous!=engine and all(r['round']!='0' for r in rows)
            raw[names[engine],names[previous]].append([
                sum(int(r[field]) for r in rows)/unit
                for field,unit in [('us',1000),('cpu_us',1000),('read_bytes',2**20)]])
            previous=engine
    assert raw.keys()==seen.keys() and len(raw)==6
    for transition,runs in raw.items():
        assert len(runs)==len(seen[transition])
        expected=[median(v) for v in zip(*runs,strict=True)]
        actual=group_stats(seen[transition],list(seen[transition][0]))
        assert all(abs(a-b)<1e-8 for a,b in zip(actual,expected,strict=True))
    print(tag,sum(map(len,raw.values())),'transitions verified')


if __name__=='__main__':
    assert __debug__
    for tag in ('controllists47','directlists48','prefetchlists48','prefetchagain48'):
        check(tag)
