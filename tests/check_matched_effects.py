"""Rebuild pass and operation comparisons from raw witness and usage logs."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,'benchmarks/vm')
from matched_effects import group, measure, verified
from reach_report import CHECKS, KEYS, TRACES, collect, expected, inspect


def small():
    def route(*counts):
        return group(dict(zip(CHECKS[1:],counts,strict=True)))
    assert route(0,0,0,0)=='None observed'
    assert route(0,0,2,0)=='Queue guard only'
    assert route(2,2,2,2)=='Offsets + Index + Prefetch'
    assert route(2,0,2,0)=='Offsets'
    assert route(0,2,0,0)=='Index'
    assert route(2,2,2,1)=='Route varied'
    # The first order favors v47, the other favors the trial. A tie
    # counts toward the 2x goal but doesn't count as a win over v47.
    rounds=[]
    for a,b,d in [(10,10,20),(10,20,20),(20,10,20),(30,10,40)]:
        rounds.append({('table','q'):(a*1000,1,0), ('trial','q'):(b*1000,1,1),
                       ('duck','q'):(d*1000,0,99)})
    row=measure('trial',['q'],rounds)
    assert abs(row.pop('old')-5/3)<1e-12
    assert row==dict(a=.75,b=2.5,delta=5,cpu=1,new=2,
                     relative=1.5,hits=3,previous=2,wins=2,gap=0,
                     reads=[0,4,4],time=10,count=4)
    rounds[0]['trial','q']=(10000,0,1)
    assert measure('trial',['q'],rounds)['cpu'] is None


def check_paths(tag):
    routes=collect(tag,True)
    gold=expected()
    seen={k:{name:0 for name in CHECKS[1:]} for k in KEYS}
    for side in 'ab':
        path=TRACES/f'{tag}-{side}.csv'
        with path.open() as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==len(KEYS)*5
        for r in rows:
            name,k,n,code=r['reader'],r['case'],int(r['hits']),int(r['status'])
            assert r['answer']==gold[k]
            if code==2:
                assert n>0 and name!='idle'
                seen[k][name]+=1
            else:
                assert code==n==0
        # A result on a path marked as aborted, a changed digest, a
        # dropped witness or an extra row must never be accepted.
        with TemporaryDirectory() as directory:
            tmp=Path(directory)/'witness.csv'
            tmp.with_suffix('.err').write_bytes(path.with_suffix('.err').read_bytes())
            lines=path.read_text().splitlines()
            order=KEYS if side=='a' else KEYS[::-1]
            tmp.write_bytes(path.read_bytes())
            inspect(tmp,order,gold)
            for bad in [lines[:-1],lines+[lines[-1]],
                        [lines[0],lines[1].replace(',idle,0,0',',idle,1,0'),*lines[2:]],
                        [lines[0],lines[1].replace(gold[order[0]],'bad'),*lines[2:]]]:
                tmp.write_text('\n'.join(bad)+'\n')
                try:
                    inspect(tmp,order,gold)
                except (ValueError, AssertionError):
                    continue
                raise AssertionError('Accepted a modified operation record')
    assert seen==routes
    print(tag,len(routes),'operation records match both raw runs')
    return routes


def check_tag(tag,routes):
    reader,keys,passes=verified(tag)
    names=['table',reader,'duck']
    sets=defaultdict(list)
    for k in keys:
        sets[group(routes[k]) if routes else 'all'].append(k)
    raw=defaultdict(dict)
    for side in 'ab':
        with (TRACES/f'{tag}-{side}-stats.csv').open() as f:
            for row in csv.DictReader(f):
                n=int(row['round'])
                if n>0:
                    pair=row['engine'],row['case']
                    assert pair not in raw[side,n]
                    raw[side,n][pair]=row
    assert len(raw)==len(passes)>0
    for subset in [keys,*sets.values(),*[[k] for k in keys]]:
        wall,cpu,reads=[],[],[0,0,0]
        for index in sorted(raw):
            rows=raw[index]
            def sums(field):
                return [sum(int(rows[e,k][field]) for k in subset) for e in names]
            wall.append(sums('us'))
            cpu.append(sums('cpu_us'))
            for j,e in enumerate(names):
                reads[j]+=sum(int(rows[e,k]['read_bytes'])!=0 for k in subset)
        t=[entry[1] for entry in wall]
        n=len(wall)//2
        ratios=[old/new for old,new,_ in wall]
        expected=dict(a=median(ratios[:n]),b=median(ratios[n:]),relative=median(ratios),
                      time=median(t)/1000,count=2*n,reads=reads,
                      delta=median(old-new for old,new,_ in wall)/1000,
                      gap=median(2*new-duck for _,new,duck in wall)/2000,
                      wins=sum(old>new for old,new,_ in wall),
                      hits=sum(duck/new>=2 for _,new,duck in wall),
                      previous=sum(duck/old>=2 for old,_,duck in wall),
                      old=median(duck/old for old,_,duck in wall),
                      new=median(duck/new for _,new,duck in wall),
                      cpu=median(x/y for x,y,_ in cpu) if all(x*y for x,y,_ in cpu) else None)
        r=measure(reader,subset,passes)
        assert set(expected)==set(r)
        for k,value in expected.items():
            assert value==r[k] or abs(value-r[k])<1e-10,(tag,subset,k,value,r[k])
    print(tag,len(passes),'passes,',len(keys),'queries and',len(sets),'sets checked')


if __name__=='__main__':
    assert __debug__
    small()
    if len(sys.argv)>1:
        routes=None if sys.argv[1]=='-' else check_paths(sys.argv[1])
        for tag in sys.argv[2:]:
            check_tag(tag,routes)
    print('Operation coverage and within-pass calculation checks passed')
