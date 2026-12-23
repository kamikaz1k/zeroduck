"""Classify worker SIGPROF samples using the packed reader's instruction ordinals."""
from collections import Counter
from pathlib import Path
import sys

reader = Path('.build/byte-v16').read_bytes()
profiler = Path('.build/profile-byte').read_bytes()
assert len(reader)==120+4856*4 and len(profiler)==len(reader)+120
entry = 120+4*2513
assert reader[120:entry]==profiler[120:entry] and reader[entry+4:]==profiler[entry+4:len(reader)]
cases={}
for line in Path(sys.argv[1]).read_text().splitlines():
    if line.isalpha() or line=='starts_with':
        c=cases[line]=Counter()
        continue
    pc=int(line)-0x400078
    assert pc%4==0 and 0<=pc<4886*4,pc
    i=pc//4
    if 773<=i<=782 or 1244<=i<=1338 or 1656<=i<=1695 or 4544<=i<=4553:
        c['snappy']+=1
    elif 2816<=i<=2851 or 4780<=i<=4855:
        c['filter']+=1
    else:
        c['other']+=1
assert set(cases)=={'eq','ne','starts_with','contains'}
print('| URL filter | Samples | Snappy loops | Byte comparison | Other |')
print('|---|---:|---:|---:|---:|')
for name,c in cases.items():
    n=sum(c.values())
    print(f'| {name} | {n} | {c["snappy"]/n:.1%} | {c["filter"]/n:.1%} | {c["other"]/n:.1%} |')
