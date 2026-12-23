"""Preserve the incomplete warmup and verify exactly which two labels collided."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0,'benchmarks/vm')
from connected import EXPANDED, TRACES, VM, REFERENCE, load, V47, DUCK, TIMER

archive=TRACES/'connected-initial'
_,oracle,sig=load(REFERENCE,'table',True)
assert sig==(V47,DUCK,V47,TIMER)
tag='open-expanded48'
rows=list(csv.DictReader((TRACES/f'{tag}-a.csv').open()))
assert {t['round'] for t in rows}=={'0'} and not (TRACES/f'{tag}-evidence.sha256').exists()
lines=(TRACES/f'{tag}-a.log').read_text().splitlines()
assert lines[-1]=='Mismatch a 0 duck URL'
clash={'original37':'URL','original38':'Title'}
for k,line,r in zip(EXPANDED,lines[6:-2],rows[:18],strict=True):
    name,h,hyphen=line.split()
    assert name==r['case']==clash.get(k,k) and h==oracle[k] and hyphen=='-'
    if k in clash:
        assert oracle[name]!=h
assert [r['case'] for r in rows[18:]]==list(EXPANDED)[:5] and list(EXPANDED)[5]=='URL'
old=(archive/VM/'connected.sh').read_text()
new=(VM/'connected.sh').read_text()
for shell in (old,new):
    start=shell.index('      start=$stamp')
    assert shell[start:shell.index('      read -r vm reader_rss')]==old[old.index('      start=$stamp'):old.index('      read -r vm reader_rss')]
assert 'connected_setup() {\n  local key\n' in new
assert new.count('      connected_setup "$key"')==1
assert '32 fixed labels' in (TRACES/'connected-names48.log').read_text()
for stem in ('live-fixture48','live-fixture48b'):
    for m in ('adjacent','spaced'):
        for line in (TRACES/f'{stem}-{m}-evidence.sha256').read_text().splitlines():
            h,p=line.split('  ')
            source=archive/p if stem=='live-fixture48' and p=='benchmarks/vm/connected.sh' else Path(p)
            assert sha256(source.read_bytes()).hexdigest()==h,source
print('18 warmup replies match the independent answers in order. Only Q37 and Q38 have the wrong labels.')
print('No measured calls in the aborted run. Clock boundaries unchanged. Both synthetic trials verified.')
for name in sys.argv[1:]:
    for side in 'ab':
        log=(TRACES/f'{name}-{side}.log').read_text().splitlines()
        keys=list(EXPANDED)[::1 if side=='a' else -1]
        assert [r.split() for r in log[6:-2]]==[[k,oracle[k],'-'] for k in keys]
    print(name,'kept every case label and answer in both directions')
