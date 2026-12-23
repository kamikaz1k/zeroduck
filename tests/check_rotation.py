"""Audit supplemental timing schedules and malformed comparison results."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import re

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'benchmarks'))
from vm.goal_report import audit_crossover, load


def reject(f):
    try:
        f()
    except AssertionError:
        return
    raise AssertionError('invalid order was accepted')


def verify(path,n,plan):
    audit_crossover(plan)
    reject(lambda: audit_crossover(plan[:-1]))
    reject(lambda: audit_crossover(plan[1:]+plan[:1]))
    reject(lambda: audit_crossover([plan[0]]*len(plan)))
    names=['table','duck','extra','other','last'][:n]
    lines=['case,round,position,engine,us']
    warm=''.join(str(i) for i in range(n))
    for i,perm in enumerate([warm]+plan*2):
        for j,engine in enumerate(perm):
            lines.append(f'q,{i},{j},{names[int(engine)]},{200+int(engine)}')
    path.write_text('\n'.join(lines)+'\n')
    logs=[f'{"a"*64} bin/{name}' for name in ['table','duckdb',*names[2:]]]
    logs+=['CROSSOVER '+' '.join(plan),'q '+'b'*64+' -']
    path.with_suffix('.log').write_text('\n'.join(logs)+'\n')
    for i in range(2,n):
        data,_,_=load(path,names[i])
        assert data=={'q':[[.2,.201,(200+i)/1000]]*(2*len(plan))}
    for bad in [lines[:-1],lines[:-n],lines[:-n*n],lines[:n+1]+[lines[n+2],lines[n+1]]+lines[n+3:]]:
        path.write_text('\n'.join(bad)+'\n')
        reject(lambda:load(path,'extra'))


script=(root/'benchmarks/vm/scan_trials.sh').read_text()
schedules=re.findall(r'([345])\) plan=\(([0-4\s]+)\)',script)
assert len(schedules)==3
with TemporaryDirectory() as tmp:
    for width,plan in schedules:
        verify(Path(tmp)/'panel.csv',int(width),plan.split())
        print(width, 'engines,',len(plan.split()),'rounds, positions and all transitions verified')
