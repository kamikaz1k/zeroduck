"""Map v14 sampled instruction addresses to the existing string and Snappy loops."""
from collections import Counter
from pathlib import Path
import sys
cases={}
for line in Path(sys.argv[1]).read_text().splitlines():
    if line[0].isalpha():
        c=cases[line]=Counter()
    else:
        pc=int(line)-0x400078
        assert 0<=pc<4780*4 and pc%4==0
        c[pc//4]+=1
assert len(cases)==6
print('| Filter | Samples | Snappy tag and copy loops | String classifier |')
print('|---|---:|---:|---:|')
for name,c in cases.items():
    n=sum(c.values())
    tag=sum(v for i,v in c.items() if 1253<=i<=1311 or 1664<=i<1696 or 4544<=i<=4553)
    string=sum(c[i] for i in range(2816,2852))
    print(f'| {name} | {n} | {tag} ({tag/n:.1%}) | {string} ({string/n:.1%}) |')
