"""Direct SQL on the exact same guest files. The external index selects files."""
import random
from statistics import median
from time import perf_counter_ns
from common import manifest,write,WORK,RESULT,record,report,step,now
from guest import server,files_for,bits

ARMS=['D','ZI','DI','Z']
def tasks(layout,cycles):
    rng=random.Random(541727)
    case_order=[c['name'] for c in layout['cases']]
    for cycle in range(cycles):
        order=case_order.copy()
        rng.shuffle(order)
        for name in order:
            offset=(case_order.index(name)+cycle)%4
            for arm in ARMS[offset:]+ARMS[:offset]:
                yield name,cycle,arm

def summarize(layout,test):
    result=[]
    assert test['checks']==7*len(layout['cases']) and test['cycles']%4==0
    for (name,cycle,arm),r in zip(tasks(layout,test['cycles']),test['rows'],strict=True):
        assert (r['name'],r['cycle'],r['arm'])==(name,cycle,arm)
        exact=bits(layout['expected'][name])
        mask=files_for(exact,layout)
        expected=mask.bit_count() if arm.endswith('I') and mask else len(layout['files'])
        assert r['files']==expected and r['total_ns']>=r['sql_ns']+r['probe_ns']>0
        assert (r['probe_ns']>0)==arm.endswith('I')
    for case in layout['cases']:
        group=[r for r in test['rows'] if r['name']==case['name']]
        def timing(k):return round(median(r['total_ns']/1e6 for r in group if r['arm']==k),3)
        result.append(dict(name=case['name'],selected=case['files'] or len(layout['files']),
            **{a:timing(a) for a in ARMS}))
    return dict(cases=result,n=len(test['rows']),repeats=test['cycles'],
                probe_ms=round(median(r['probe_ns']/1e6 for r in test['rows'] if r['probe_ns']),4))

def run(cycles=4):
    layout=manifest()
    test=dict(started=now(),cycles=cycles,rows=[])
    target=RESULT/'native.json'
    partial=WORK/'native.partial.json'
    if target.exists() or partial.exists():raise FileExistsError('inspect the existing trial')
    lookup={c['name']:c for c in layout['cases']}
    schedule=list(tasks(layout,cycles))
    all_files=(1<<len(layout['files']))-1
    with server(layout) as reader:
        test['checks']=reader.checks()
        # Warm code paths on a single selective request. No warm cache
        # assumption for the full 4.78 GB data under the guest memory limit.
        c=lookup['rare']
        picked=files_for(reader.probe(c)[0],layout)
        for e in ('D','Z'):reader.sql(e,c,picked)
        for pos,(name,cycle,arm) in enumerate(schedule,1):
            case=lookup[name]
            step(f'CELLxGENE · local SQL · {pos} of {len(schedule)} · {name} · {arm}')
            t=perf_counter_ns()
            files,probe=all_files,0
            if arm.endswith('I'):
                selected,probe=reader.probe(case)
                files=files_for(selected,layout)
            sql=reader.sql(arm[0],case,files)
            total=perf_counter_ns()-t
            test['rows'].append(dict(name=name,cycle=cycle,arm=arm,sql_ns=sql,
                probe_ns=probe,total_ns=total,files=files.bit_count()))
            write(partial,test)
    test.update(finished=now(),summary=summarize(layout,test))
    record('native',test)
    report('native',test['summary'])
    partial.unlink()
    print(test['summary'],flush=True)
    step('')

if __name__=='__main__':run()
