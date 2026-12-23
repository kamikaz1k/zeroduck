"""Check the overlap definitions by intersecting actual byte intervals."""
from pathlib import Path
import csv
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks/vm'))
from snappy_neighbors import FIELDS, overlap, record

assert __debug__
for m in range(1,65):
    prior=set(range(-m,0))
    for n in range(1,65):
        for d in {n, n+1, m+n-1, m+n, m+63, m+64, 129, 65535}:
            narrow=bool(prior.intersection(range(-d,-d+n)))
            wide=bool(prior.intersection(range(-d,-d+64)))
            assert (narrow,wide)==overlap(m,n,d)
counts=record([(0,16,0),(2,16,32),(2,8,32),(1,4,4),(2,64,3),(2,64,64),
               (2,64,64),(3,16,65536),(0,61,0),(0,1,0),(2,1,1)])
assert counts['adjacent']==5 and counts['paired_short']==4 and counts['either_long']==1
assert counts['paired_copy2']==counts['same_copy2']==2
assert counts['dependency']==3 and counts['excess']==2
assert counts['eligible']==8 and counts['commands']==11
if len(sys.argv)>1:
    with open(sys.argv[1]) as f:
        rows=list(csv.DictReader(f))
    assert [(r['shard'],r['field']) for r in rows]==[(s,k) for s in ('0','99') for k in FIELDS]
    for r in rows:
        assert 0<int(r['adjacent'])<int(r['eligible'])<=int(r['commands'])
        assert 0<int(r['output'])<=int(r['bytes'])
        assert 0<int(r['pages']) and len(bytes.fromhex(r['page_hash']))==32
    assert len({r['page_hash'] for r in rows})==len(rows)
print('Verified logical and speculative ranges, consecutive command pairs and page resets')
