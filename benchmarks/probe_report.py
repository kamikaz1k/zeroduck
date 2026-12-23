"""Compare isolated build latency and separate worker-only SIGPROF histograms."""
from collections import Counter,defaultdict
from pathlib import Path
from statistics import median
import csv,sys
root=Path(sys.argv[1])
build=defaultdict(dict)
with (root/'build.csv').open() as f:
    for kind,n,engine,r,us in csv.reader(f):
        a=build[kind,n,engine]
        assert int(r) not in a and int(us)>0
        a[int(r)]=int(us)/1000
assert len(build)==12 and all(set(a)==set(range(13)) for a in build.values())
print('| Build | Keys | Previous ms | New ms | Paired speedup |')
print('|---|---:|---:|---:|---:|')
for kind in ('scalar','grouped'):
    for n in ('256','32768','131072'):
        a,b=([build[kind,n,engine][i] for i in range(1,13)] for engine in ('reduced','join'))
        print(f'| {kind} | {n} | {median(a):.2f} | {median(b):.2f} | {median(x/y for x,y in zip(a,b)):.2f}× |')
def histogram(name):
    result={}
    for line in (root/(name+'.pc')).read_text().splitlines():
        if line[0].isalpha():
            assert line not in result
            c=result[line]=Counter()
        else:
            offset=int(line)-0x400078
            assert 0<=offset<4910*4 and offset%4==0
            c[offset//4]+=1
    assert len(result)==6 and all(result.values())
    return result
a,b=map(histogram,['before','after'])
print('\n| Worker workload | Samples before / after | First write | Measure loop | Prefault region after |')
print('|---|---:|---:|---:|---:|')
for case in a:
    def pair(lo,hi):
        return ' / '.join(str(sum(h[case][i] for i in range(lo,hi+1))) for h in (a,b))
    print(f'| {case} | {pair(0,4909)} | {pair(4821,4821)} | {pair(2061,2091)} | {sum(b[case][i] for i in range(1318,1324))} |')
