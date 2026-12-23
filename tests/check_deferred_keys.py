"""Independently calculate the long-key replay model on mixed, in-memory pages."""
from collections import defaultdict
from random import Random
import sys
sys.path.insert(0, 'benchmarks/vm')
from deferred_keys import THRESHOLDS, measure


def test(parts):
    rows = list(measure(parts))
    assert len(rows) == 2*len(THRESHOLDS)
    positions = defaultdict(set)
    for i, (plain,raw,compressed,n,keys) in enumerate(parts):
        if keys is None:
            assert n == 0
            continue
        for key in keys:
            if key is not None and len(key):
                positions[key].add(i)
    def size(key):
        return max(32, ((len(key)+20+7)//8)*8)
    for row in rows:
        cutoff = row['threshold']
        order = min if row['order'] == 'Forward' else max
        eligible = {k:v for k,v in positions.items() if len(k) >= cutoff and parts[order(v)][0]}
        simple = [k for k,v in eligible.items() if len(v)==1]
        again = {order(v) for v in eligible.values() if len(v)>1}
        expected = dict(order=row['order'], threshold=cutoff, rows=sum(p[3] for p in parts),
                        distinct=len(positions), arena=sum(map(size,positions)), pages=len(parts),
                        raw=sum(p[1] for p in parts), compressed=sum(p[2] for p in parts),
                        eligible=len(eligible), single_page=len(simple), repeats=len(eligible)-len(simple),
                        saved=sum(size(k)-32 for k in simple), replay_pages=len(again),
                        replay_raw=sum(parts[i][1] for i in again),
                        replay_compressed=sum(parts[i][2] for i in again))
        assert row == expected,(row,expected)


if __name__ == '__main__':
    assert __debug__
    rng = Random(48178)
    pool = [None, b'', b'\0', b'z'*12, b'z'*13, b'\x00\xff'*60, b'y'*1048576]
    pool += [b'abcd'*(n//4)+b'q'*(n%4) for x in THRESHOLDS for n in (x-1,x,x+1)]
    test([(True, 9, 9, 3, [None, b'', None])])
    test([(True, 100, 95, 4, [pool[5],pool[5],b'a',pool[4]]),
          (False, 190, 143, 0, None), (False, 8, 7, 1, [pool[4]])])
    for _ in range(250):
        parts = []
        for p in range(rng.randrange(1,15)):
            plain = rng.random() < .75
            if not plain:
                parts.append((False,100,50,0,None))
            sample = rng.choices(pool,k=rng.randrange(1,36))
            raw = sum(4+len(k or b'') for k in sample)
            parts.append((plain, raw, rng.randint(1,raw), len(sample), sample))
        test(parts)
    print('252 layouts passed in both physical orders at seven lengths')
