"""Categorize sampled PC offsets. Each sample is charged to one code range."""
from collections import Counter
from pathlib import Path
import csv
from statistics import median
import sys

out=Path(sys.argv[1])
code=(Path('.build')/'v26').read_bytes()
sample=(Path('.build')/'profile26').read_bytes()
hook=120+2513*4
assert len(code)==120+7630*4 and len(sample)==len(code)+30*4
assert code[120:hook]==sample[120:hook] and code[hook+4:]==sample[hook+4:len(code)]
assert sample[hook:hook+4].hex()=='fd130014' and sample[-36:-32].hex()=='70f3ff17'
categories={
    'Byte hash':[(5392,5404),(5676,5687)],
    'Byte probe and equality':[(5404,5430),(5704,5715),(6156,6180)],
    'Byte allocation, copy and publication':[(5430,5456),(5573,5580),(5644,5673)],
    'Pair hash, probe and equality':[(5888,5909),(5968,5997),(6050,6064),(6117,6124),(6180,6194)],
    'Pair allocation and publication':[(5910,5915),(5997,6021)],
    'Shared distinct increments':[(6124,6132)],
    'Presence and reference writes':[(6080,6116)],
    'Snappy':[(773,783),(1244,1312),(1312,1327),(1656,1696),(4544,4557)],
}
counts=Counter()
for line in (out/'pressure.log').read_text().splitlines():
    n,pc=line.split()
    if not n.isdecimal(): continue
    i,remainder=divmod(int(pc)-0x400078,4)
    assert not remainder and 0<=i<7660
    hits=[k for k,v in categories.items() if any(a<=i<b for a,b in v)]
    assert len(hits)<=1
    counts[hits[0] if hits else 'Other worker instructions']+=int(n)
print('## Worker CPU samples\n')
print('| Area | Samples | Share |\n|---|---:|---:|')
for k,n in counts.most_common():
    print(f'| {k} | {n:,} | {n/sum(counts.values()):.1%} |')
print(f'| Total | {sum(counts.values()):,} | 100% |')
rows=list(csv.DictReader((out/'pressure.csv').open()))
print('\n## Q14 cgroup measurements after warmup\n')
print('| Engine | Median ms | Range ms | Median faults | Median major faults | File refaults | Memory stall µs |\n|---|---:|---:|---:|---:|---:|---:|')
for engine in ('v26','duck'):
    data=[r for r in rows if r['round']!='0' and r['engine']==engine]
    assert len(data)==5
    def values(k):return [int(r[k]) for r in data]
    t=values('elapsed_ms')
    print(f"| {engine} | {median(t)} | {min(t)}–{max(t)} | {median(values('minor_and_major_faults')):,} | {median(values('major_faults'))} | {sum(values('refault_file'))} | {sum(values('memstall_us'))} |")
