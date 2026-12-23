"""Independently sum telemetry per two-pass session and check paired effects."""
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from io import StringIO
from statistics import median
import sys
sys.path.insert(0, 'benchmarks/vm')

from reclaim_pressure import ALTERNATE, EXPANDED, TRACES, report, compare
from fault_audit import status


def verify(tag, labels, text):
    grouped=defaultdict(list)
    total=missing=0
    for side in 'ab':
        with (TRACES/f'{tag}-{side}.csv').open() as f:
            for r in csv.DictReader(f):
                engine=r['engine']
                block=(side, int(r['block']))
                grouped[engine,block].append(r)
                total+=1
                if status(int(r['faults']),int(r['major'])):
                    missing+=1
                    assert f"[{side.upper()} block {r['block']}]({tag}-{side}.csv)" in text
    assert total==len(labels)*6*24
    assert text.count('Missing fault pair for')==missing
    assert len(grouped)==72
    pairs=[('duck','v47'),('v47','channel-fresh'),('channel-fresh','channel-hard'),
           ('channel-hard','channel-keys'),('channel-hard','channel-free'),('channel-keys','channel-free')]
    for ref,exe in pairs:
        all_blocks=[(s,b) for s in 'ab' for b in range(6)]
        def elapsed(name,pos):
            return sum(int(r['us'])+int(r['stop_us']) for r in grouped[name,pos])
        ratios={b:elapsed(ref,b)/elapsed(exe,b) for b in all_blocks}
        leave={b:median(v for k,v in ratios.items() if k!=b) for b in all_blocks}
        last=('b',5)
        checked=(f'| {ref} → {exe} | {median(ratios.values()):.3f}× | '
                 f'{min(leave.values()):.3f}–{max(leave.values()):.3f}× | '
                 f'{leave[last]:.3f}× | {ratios[last]:.3f}× | {elapsed(ref,last)/1000:,.2f} | '
                 f'{elapsed(exe,last)/1000:,.2f} |')
        assert checked in text
        for direction in ('a','b','ab'):
            blocks=[(s,b) for s in direction for b in range(6)]
            prefix=f'| {ref} → {exe} · '+(direction.upper() if len(direction)==1 else 'both')+' |'
            line,=[v for v in text.splitlines() if v.startswith(prefix)]
            row=[i.strip() for i in line.split('|')[2:-1]]
            def values(engine,fields):
                return [sum(int(r[k]) for r in grouped[engine,block] for k in fields) for block in blocks]
            left,right=(values(e,['us','stop_us']) for e in (ref,exe))
            assert row[0]==f'{sum(a>b for a,b in zip(left,right))}/{len(blocks)}'
            assert row[1]==f'{median(a/b for a,b in zip(left,right)):.3f}×'
            valid=[all(not status(int(r['faults']),int(r['major']))
                       for e in (ref,exe) for r in grouped[e,block]) for block in blocks]
            assert row[-1]==f'{sum(valid)}/{len(blocks)}'
            for i,(key,unit,digits) in enumerate([('us',1000,2),('cpu_us',1000,1),('kernel_us',1000,1),
                                                  ('read_bytes',2**20,1),('faults',1,0),('major',1,0)]):
                fields=[key,'stop_us'] if key=='us' else [key]
                a,b=(values(e,fields) for e in (ref,exe))
                delta=[(y-x)/unit for x,y,good in zip(a,b,valid) if good or i<4]
                if delta:
                    assert abs(median(delta)-float(row[i+2].replace(',',''))) <= .50001*10**-digits
                else:
                    assert row[i+2]=='—'
    print(f'{tag}: {total} times retained, {missing} missing fault records, all session medians confirmed')


def synthetic():
    assert status(-1,0) and status(9,10) and status(10**9,1)
    assert not status(0,0) and not status(20,3)
    observations={}
    for i in range(6):
        for name in ('one','two'):
            record=dict(us=1000*(i+1),cpu_us=1000,kernel_us=500,read_bytes=0,faults=100,major=0)
            if name=='two':
                record['us']=2000
                record['faults']=record['major']=None
            observations['a',i,1,'k',name]=record
    result=compare(observations,['k'],'a',[1],['k'],'one','two')
    assert result==('4/6',1.75,-1.5,0,0,0,None,None,'0/6')


if __name__=='__main__':
    assert __debug__
    synthetic()
    campaigns=[('reclaimOther48',ALTERNATE),('reclaimMain48',EXPANDED)]
    if sys.argv[1:]==['--other']:
        campaigns=campaigns[:1]
    out=StringIO()
    with redirect_stdout(out):
        report(campaigns)
    full=out.getvalue()
    if len(campaigns)==2:
        assert full==(TRACES/'reclaim-pressure48.md').read_text()
    for (name,labels),section in zip(campaigns,full.split('\n## [')[1:],strict=True):
        verify(name,labels,section)
