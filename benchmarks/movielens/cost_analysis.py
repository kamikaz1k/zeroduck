"""Verify the publication and construction measurements, including overhead."""
import csv, re, statistics
from collections import defaultdict
from live import RESULTS, WORK, read, write

def aggregate(path):
    rows=defaultdict(list)
    for r in csv.DictReader(path.open()):
        mode,repetition,phase=r['name'].rsplit('-',2)
        target=rows[mode,phase]
        assert int(repetition)==len(target)+1
        target.append(dict(ms=int(r['wall_ns'])/1e6,cpu_ms=(int(r['user_us'])+int(r['system_us']))/1000,
                           peak_kib=int(r['peak_kib'])))
    assert len({len(v) for v in rows.values()})==1
    totals={}
    for (mode,phase),measurements in rows.items():
        if mode not in totals:totals[mode]={}
        totals[mode][phase]={k:round(statistics.median(v[k] for v in measurements),4) for k in measurements[0]}
        totals[mode][phase]['runs']=len(measurements)
    return rows,totals

def report():
    full=read(RESULTS/'layouts.json',{})['u32']['bytes']
    raw,builds=aggregate(WORK/'construction.csv')
    assert len(raw)==30
    for line in (WORK/'construction.err').read_text().splitlines():
        f=line.split()
        if len(f)==3 and f[1] in ('binary','text','one'):
            builds['-'.join(f[:2])]['partial_bytes']=int(f[2])
    assert all('partial_bytes' in d for d in builds.values())
    details,refresh=aggregate(WORK/'maintenance.csv')
    data=(WORK/'maintenance.err').read_text()
    answers=read(WORK/'replay-answers.json',{})
    checked=set()
    events={'freshInitial':'initial','pending':'append','freshAppend':'append','compacting':'compact',
            'freshCompact':'compact','removing':'drop','freshDrop':'drop','delayed':'drop',
            'freshBatch':'drop','repeated':'reorder'}
    for line in data.splitlines():
        if not line.startswith('answer '):continue
        _,kind,case,snap,q,row=line.split()
        item=kind,case,q
        assert item not in checked and events[case]==snap and answers[snap][q]==row,item
        checked.add(item)
    assert checked=={(kind,event,q) for event,snap in events.items() for q in answers[snap] for kind in refresh}
    expected=[(32,32),(31,31),(1,32),(1,31),(0,30),(1,30)]
    n=refresh['binary']['admit']['runs']
    assert [(int(a),int(b)) for a,b in re.findall(r'published [0-9a-f]{64} new=(\d+) files=(\d+)',data)]==expected*(n*4)
    sizes={}
    for line in data.splitlines():
        if not line.startswith('storage '):continue
        key,*values=line.split()[1:]
        mode,rep,phase=key.split('-')
        fields=['index','metadata','cache','other_generations','manifest']
        size=dict(zip(fields,map(int,values),strict=True))
        size['active']=size['index']+size['metadata']+size['manifest']
        size['with_cache']=size['active']+size['cache']
        assert sizes.setdefault(mode,{}).setdefault(phase,size)==size
    assert set(refresh)=={'text','binary','groups','pages'} and len(details)==32
    for mode,timings in refresh.items():
        assert all(f'verified {mode}-{i}\n' in data for i in range(1,n+1))
        scale=sizes[mode]['full']
        assert len(sizes[mode])==6
        events=[sum(details[mode,k][i]['ms'] for k in ('append','compact','drop')) for i in range(n)]
        timings['events_ms']=round(statistics.median(events),4)
        timings['relative_to_batch']=round(statistics.median(events[i]/details[mode,'batch'][i]['ms'] for i in range(n)),5)
        timings['active_pct']=round(100*scale['active']/full,5)
        timings['cache_included_pct']=round(100*scale['with_cache']/full,5)
        print(mode,'build',timings['full']['ms'],'events',timings['events_ms'],'batch',timings['batch']['ms'],
              'active %',timings['active_pct'],'with partials %',timings['cache_included_pct'])
    for filename in ('construction.csv','maintenance.csv','construction.err'):
        (RESULTS/'timings'/filename).write_bytes((WORK/filename).read_bytes())
    (RESULTS/'timings'/'maintenance.err').write_text(''.join(
        line+'\n' for line in data.splitlines() if not line.startswith('answer ')))
    write(RESULTS/'costs.json',dict(builds=builds,refresh=refresh,bytes=sizes,checked=len(checked),
                                   one_writer='one_writer 1' in data))
if __name__=='__main__':report()
