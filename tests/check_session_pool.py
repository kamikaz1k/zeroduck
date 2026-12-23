"""Recompute complete-session medians and all pass counts from raw microseconds."""
import csv
import sys
from pathlib import Path
from collections import defaultdict
from statistics import median, geometric_mean

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/vm'))
from session_pool import NAMES, TRACES, measure


def synthetic():
    rows=[]
    for i in range(12):
        row={('duck','x'):(1200,0,0,0,0,0),('v47','x'):(850,0,0,0,0,0),
             ('idle','x'):(500,200 if i%2 else 0,i*1024,0,0,0)}
        rows.append(row)
    r=measure(rows,['x'],'idle')
    assert r['hits']==6 and r['meets']==6 and r['wins']==6
    assert r['med']==median([1200/500,1200/700]) and r['sessions']==2
    assert r['z']==.6 and r['d']==1.2 and r['s']==2 and r['peak']==11


def check(path):
    text=path.read_text()
    used=set()
    for n in (18,14):
        prefix=text.split(f'## {n} queries\n')[1].split('\n## ')[0]
        for idx,chunk in enumerate(prefix.split('\n### ')[1:]):
            published=[[v.strip() for v in s.split('|')[1:-1]] for s in chunk.splitlines() if s.startswith('| ')]
            names=['v47','idle','next'] if idx==0 else ['v47','idle']
            tags=[row[0].split(']')[0][1:] for row in published if row[0].startswith('[') and row[1]=='v47 CLI']
            assert len(tags)==len(set(tags))>=2
            raw=defaultdict(dict)
            peak=defaultdict(int)
            for tag in tags:
                panel,*keys=(TRACES/f'{tag}-protocol.txt').read_text().split()
                assert len(keys)==n
                for side in 'ab':
                    with (TRACES/f'{tag}-{side}.csv').open() as f:
                        for t in csv.DictReader(f):
                            pos=(tag,side,int(t['block']),int(t['pass']))
                            r=t['engine'].removeprefix('channel-')
                            k=t['case']
                            assert (r,k) not in raw[pos]
                            raw[pos][r,k]=int(t['us'])+int(t['stop_us'])
                            peak[pos,r]=max(peak[pos,r],int(t['rss_kib']))
                    used.add((tag,side))
            assert len(raw)==24*len(tags) and all(len(v)==n*6 for v in raw.values())
            for label,side in [('All','ab'),('Forward','a'),('Reverse','b')]:
                pos=[p for p in raw if p[1] in side]
                def sums(e):
                    return sum(median(raw[p][e,k] for p in pos) for k in keys)/1000
                def elapsed(e,p):
                    return sum(raw[p][e,k] for k in keys)
                def double(e):
                    return [elapsed(e,p)+elapsed(e,(*p[:3],2)) for p in pos if p[3]==1]
                d=sums('duck')
                for name in names:
                    z=sums(name)
                    v=next(row for row in published if row[:2]==[label,NAMES[name]])
                    g=geometric_mean(median(raw[p]['duck',k]/raw[p][name,k] for p in pos) for k in keys)
                    single=[elapsed('duck',p)/elapsed(name,p) for p in pos]
                    def ratio(e):
                        return [a/b for a,b in zip(double(e),double(name),strict=True)]
                    two,vs=ratio('duck'),ratio('v47')
                    def count(x):
                        return f'{sum(t>=2 for t in x)}/{len(x)}'
                    assert v[2:10]==[f'{g:.3f}×',f'{d/z:.3f}×',f'{z:.2f}',f'{d:.2f}',f'{median(single):.3f}×',
                                     count(single),f'{median(two):.3f}×',count(two)],v
                    if name!='v47':
                        assert v[10:]==[f'{median(vs):.3f}×',f'{sum(t>1 for t in vs)}/{len(vs)}',
                                       f'{max(peak[p,name] for p in pos)/1024:.1f}']
    print(f'Checked both workloads over {len(used)} orders and {len(used)*12} distinct pass positions')


if __name__=='__main__':
    synthetic()
    if len(sys.argv)>1:
        check(Path(sys.argv[1]))
    print('Verified per-query stop costs, two-pass ties and RSS')
