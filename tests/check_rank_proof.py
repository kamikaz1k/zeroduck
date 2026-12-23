"""Exhaustive boundary and independent row checks for the conservative proof."""
from collections import Counter
from itertools import product
from random import Random
import sys
sys.path.insert(0,'benchmarks/vm')
import numpy as np
from rank_proof import prove,evaluate
from topk_bounds import Events


def exhaustive():
    n=0
    for raw in product(range(6),repeat=4):
        if tuple(sorted(raw,reverse=True))!=raw:
            continue
        length=sum(v>0 for v in raw)
        for eligible in product((0,1),repeat=4):
            widths=[8 if v else 7 for v in eligible]
            for k in range(1,5):
                end=min(k+1,length)
                decision=prove(raw[:end],widths[:end],k,8,True)
                # Input ordering on equal observed counts is immaterial.
                for increments in product(*(range(v+1) for v in eligible)):
                    true=tuple(a+b for a,b in zip(raw,increments))+(1,1)
                    if decision=='proven':
                        assert raw[:k]==true[:k]
                        assert min(true[:k])>max(true[k:])
                    n+=1
    return n


def check(rows,hashes):
    keys=list(dict.fromkeys(v for v,m,p in rows))
    measures=list(dict.fromkeys(m for v,m,p in rows)) or [None]
    ids=lambda x:np.array(x,dtype=np.int32)
    events=Events(keys,measures,ids([keys.index(v) for v,m,p in rows]),
                  ids([measures.index(m) for v,m,p in rows]),ids([p for v,m,p in rows]),None,
                  [(False,100,60,None),(True,250,70,None)],len(rows)).prepare()
    count=0
    for ordering in ('forward','reverse'):
        source=rows if ordering=='forward' else rows[::-1]
        for limit in (8,32,64):
            occupied=set()
            c=Counter()
            truth=Counter()
            for v,m,plain in source:
                truth[v,m]+=1
                if plain and len(v)>=limit and hashes[v] not in occupied:
                    occupied.add(hashes[v])
                else:
                    c[v,m]+=1
            estimates=evaluate(events,ids([hashes[v] for v in keys]),ordering,limit,(1,3,10,63))
            for item in estimates:
                k=item['k']
                assert item['omitted']==len(occupied)
                visible={v for v,m in c}
                avoided=sum((max(12,len(v))+27)//8*8 for v in keys if v not in visible)
                assert item['skipped_bytes']==avoided
                if item['outcome'] in ('ordinary','proven'):
                    def winners(counter):
                        level=counter.most_common(k)[-1][1] if len(counter)>=k else 1
                        return {key:val for key,val in counter.items() if val>=level}
                    assert winners(c)==winners(truth)
                    assert item['second_pass']==0
                else:
                    assert item['second_pass']==130 and item['saved']<=0
                count+=1
    return count


if __name__=='__main__':
    assert __debug__
    assert prove([10,9],[2,2],1,8,True)=='tie'
    assert prove([6,3],[8,2],1,8,True)=='long'
    assert prove([3],[1],1,8,True)=='proven'
    assert prove([2],[1],2,8,True)=='low'
    assert prove([1],[1],1,8,True)=='low'
    assert prove([],[],64,8,False)=='ordinary'
    assert prove([3]*63+[1],[1]*63+[8],63,8,True)=='proven'
    raw=exhaustive()
    checked=check([],{})
    random=Random(298757)
    names=[bytes([i])*w for i,w in enumerate((1,7,8,16,31,32,33,63,64,65,4096,512))]
    for seed in range(48):
        hashes={v:random.choice([0,4095,4096,4194303,seed]) for v in names}
        if seed%4==0:
            hashes={v:0 for v in names}
        group=names[8:] if seed%3==0 else names
        rows=[(random.choice(group),random.choice([None,-2**63,0,2**63-1]),seed%2 or random.randint(0,1))
              for _ in range(24+seed*4)]
        checked+=check(rows,hashes)
    print(f'Checked {raw:,} rank completions and {checked:,} attempts with different keys, NULLs, ties and collisions')
