"""Independently check the raw pass totals, scale, crossover and summary gaps."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import math
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0,'benchmarks/vm')
from paired_lists import (ALTERNATE, EXPANDED, PILOT, ORDERS, TRACES, aggregate,
                          alternate_oracle, audit_crossover, report, verify)
from workload_sweep import REFERENCE, load


def small():
    for plan in ORDERS.values():
        audit_crossover(plan)
    # Fast short request, unchanged long request. The release score and the
    # wall-time answer should legitimately be very different here.
    example={'times':{'a':[1,4,1], 'b':[100,100,100]}}
    g,z,d,s,gap,typ,hits,actual=aggregate([example],['a','b'],2)
    assert (g,z,d,s,gap,typ,hits,actual)==(2,101,104,104/101,49,104/101,0,49)
    rows=[{'times':{'a':[1,4,1], 'b':[10,20,10]}},
          {'times':{'a':[2,4,2], 'b':[10,20,10]}},
          {'times':{'a':[4,4,4], 'b':[10,20,10]}}]
    g,z,d,s,gap,typ,hits,actual=aggregate(rows,['a','b'],0)
    assert (g,z,d,s,gap,typ,hits,actual)==(2,12,24,2,0,2,2,0)
    assert len(ALTERNATE)==14 and not set(ALTERNATE).intersection(EXPANDED)
    assert all(k in EXPANDED for k in PILOT)


def checked(tag):
    reader,rounds,*keys=(TRACES/f'{tag}-config.txt').read_text().split()
    rounds=int(rounds)
    assert keys in (list(ALTERNATE),list(PILOT),list(EXPANDED))
    if keys==list(ALTERNATE):
        oracle=alternate_oracle(TRACES/'alternate47.log')
    else:
        _,oracle,_=load(REFERENCE,'table',True)
    passes=[]
    for side,ordered in (('a',keys),('b',keys[::-1])):
        path=TRACES/f'{tag}-{side}.csv'
        batch,_=verify(path,ordered,reader,side,rounds,oracle)
        passes.extend(batch)
        engines=['table','duck',reader]
        raw={}
        with path.open() as stream:
            for row in csv.DictReader(stream):
                n=int(row['round'])
                if n:
                    raw[n,row['case'],row['engine']]=int(row['us'])
        assert len(raw)==rounds*len(keys)*3
        base,duck,trial=[[sum(raw[n,k,e] for k in keys) for n in range(1,rounds+1)] for e in engines]
        for j,expected in [(0,base),(2,trial)]:
            ratios=[d/t for d,t in zip(duck,expected,strict=True)]
            diff=[(t-d/2)/1000 for d,t in zip(duck,expected,strict=True)]
            gm=math.prod(median(raw[n,k,'duck']/raw[n,k,engines[j]] for n in range(1,rounds+1))
                         for k in keys)**(1/len(keys))
            z,d=(sum(median(raw[n,k,e] for n in range(1,rounds+1)) for k in keys)/1000
                 for e in (engines[j],'duck'))
            independent=[gm,z,d,d/z,z-d/2,median(ratios),sum(x>=2 for x in ratios),median(diff)]
            for a,b in zip(aggregate(batch,keys,j),independent,strict=True):
                assert abs(a-b)<1e-8, (tag,side,a,b)
    content=StringIO()
    with redirect_stdout(content):
        report(tag,reader,passes,keys)
    assert (TRACES/f'{tag}.md').read_text().startswith(content.getvalue())
    print(tag,len(passes),'passes verified from raw microseconds')


if __name__=='__main__':
    assert __debug__
    small()
    for item in sys.argv[1:]:
        checked(item)
    print('Geometric, summed, time gaps and pass counts verified')
