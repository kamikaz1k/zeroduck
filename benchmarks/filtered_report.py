"""Summarize worker PC samples, keeping setup, parent and wall time separate."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import sys
from capstone import Cs,CS_ARCH_ARM64

scan=sys.argv[2:]==['scan']
decode=scan or sys.argv[2:]==['decode']
after=decode or sys.argv[2:]==['after']
size=8677 if decode else 8465 if after else 8415
base=Path('.build','v31' if decode else 'v30' if after else 'v29').read_bytes()
sample=Path('.build','profile31' if decode else 'profile30' if after else 'profile29').read_bytes()
hook=120+2513*4
assert len(base)==120+size*4 and len(sample)==len(base)+120
assert base[120:hook]==sample[120:hook] and base[hook+4:]==sample[hook+4:len(base)]
cpu=Cs(CS_ARCH_ARM64,0)
cpu.detail=True
for i,j in [(2513,size),(size+11,73),(size+21,4435)]:
    ins=next(cpu.disasm(sample[120+4*i:124+4*i],4*i))
    assert ins.operands[-1].imm==j*4
ranges={
    'Shared updates':[(8316,8320)]+([(5750,5754)] if after else []),
    'Private counts':[(8415,8445),(5748,5750),(5754,5757)] if after else [],
    'Lookup and equality':[(5404,5432),(5704,5715),(6156,6174)],
    'Reserve and copy':[(5432,5448),(5573,5580),(5644,5673),(5692,5704)]+([(8445,8455)] if after else []),
    'Publish':[(5448,5453)],
    'Hash':[(5392,5404),(5676,5687)],
    'Snappy':[(773,783),(1244,1327),(1656,1696),(4544,4557)],
}
if scan:
    ranges['Predicate and mask']=[(1909,1939),(1980,1987),(4988,5004),(8022,8047),
                                  (8227,8257),(8275,8297),(8307,8312),(8334,8409)]
    ranges['PLAIN string spans']=[(2817,2845)]
samples=defaultdict(Counter)
with Path(sys.argv[1]).open() as f:
    for row in csv.DictReader(f):
        i,rem=divmod(int(row['pc'])-0x400078,4)
        assert not rem and 0<=i<size+30
        categories=[k for k,v in ranges.items() if any(a<=i<b for a,b in v)]
        assert len(categories)<=1
        samples[row['case']][categories[0] if categories else 'Other']+=int(row['samples'])
assert len(samples)==(37 if scan else 32 if decode else 10)
print('| Case | Samples | '+' | '.join(ranges)+' | Other |')
print('|---|---:|'+'---:|'*(len(ranges)+1))
for case,counts in samples.items():
    n=sum(counts.values())
    print(f'| {case} | {n:,} | '+' | '.join(f'{counts[k]/n:.1%}' for k in [*ranges,'Other'])+' |')
