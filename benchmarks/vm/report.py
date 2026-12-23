"""Validate the recorded experiment matrix and print a Markdown report."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median
import sys

base = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'results/vm'
rts = ('control','apple')
def rows(name):
    with (base/f'{name}.csv').open() as f:
        return list(csv.DictReader(f))
def med(records, field, scale=1):
    return median(float(r[field])/scale for r in records)
def header(title, columns):
    print(f'\n## {title}\n')
    print('| '+' | '.join(columns)+' |')
    print('|---|'+'---:|'*(len(columns)-1))
def line(name, *values):
    print('| '+name+' | '+' | '.join(f'{v:.2f}' if isinstance(v,float) else str(v) for v in values)+' |')
samples=defaultdict(list)
total=0
warm=0
for rt in rts:
    # variant, blocks, cases, measured rounds, engines
    trials=[('default',2,8,5,2),('mounted',2,2,5,2),('codecs',1,5,5,1),
            ('ram',1,5,5,1),('thunderxt88',1,5,4,1),('thunderx2t99',1,5,4,1),
            ('pinned',1,8,3,1)]
    trials.append(('original',2,2,7,2) if rt=='apple' else ('small',2,8,5,1))
    for variant,blocks,cases,rounds,engines in trials:
        for block in range(1,blocks+1):
            tag=f'{rt}-{variant}' + ('' if variant=='pinned' else f'-{block}')
            records=rows(tag)
            seen=defaultdict(list)
            for r in records:
                assert (r['rt'],r['variant'])==(rt,variant) and int(r['us'])>0
                if variant!='pinned': assert int(r['block'])==block
                key=(variant,r['case'],r['threads'],rt,r['engine'])
                seen[key+(r['block'],)].append(int(r['round']))
                total+=1
                if int(r['round']): samples[key].append(r)
                else: warm+=1
            assert len(seen)==cases*engines,tag
            assert all(sorted(v)==list(range(rounds+1)) for v in seen.values()),tag

print('# Persistent VM measurements\n')
print(f'{total-warm} measured query results and {warm} warmups passed output comparisons. '
      'All tables use medians after dropping round zero of each block. Times are in milliseconds unless labeled otherwise. '
      'A dash indicates an unmeasured combination. Control files are Docker.')
header('Query wall time', ['Treatment / case','Threads','Docker ZeroLang','Docker DuckDB','Apple ZeroLang','Apple DuckDB'])
for variant in ('original','mounted','default','ram','codecs','small','pinned','thunderxt88','thunderx2t99'):
    for name,t in sorted({(k[1],k[2]) for k in samples if k[0]==variant}):
        groups=[samples.get((variant,name,t,rt,e)) for rt in rts for e in ('zero','duck')]
        line(f'{variant} / {name}',t,*(med(g,'us',1000) if g else '–' for g in groups))

header('DuckDB counters on guest-local files', ['Guest / query','Threads','User ms','Kernel ms','Minor faults','Major faults','Storage bytes','Read chars','Quota throttle µs'])
for (v,name,t,rt,e),g in sorted(samples.items()):
    if e=='duck' and v in ('default','original'):
        line(f'{rt} / {name}',t,med(g,'user_s',.001),med(g,'sys_s',.001),
             *(f"{med(g,c):,.0f}" for c in ('minor','major','read_bytes','read_chars','throttled_us')))

def measured(tag):
    return [r for r in rows(tag) if int(r['round'])]
assert (base/'control-replay.log').read_bytes()==(base/'apple-replay.log').read_bytes()
assert Counter((base/'apple-replay.log').read_text().splitlines()[4:])==Counter((base/'pages.sha256').read_text().splitlines()*4)
header('Standalone Snappy replay', ['Shape','Pages','Docker stock','Docker split','Apple stock','Apple split','Gap closed'])
for shape in ('URL','Title','many','spread'):
    times=[]
    for rt in rts:
        for build in ('stock','split'):
            g=[r for r in measured(rt+'-replay') if r['shape']==shape and r['build']==build]
            assert len(g)==8
            times.append(med(g,'ns',1e6))
    d,s,a,b=times
    line(shape,g[0]['pages'],*times,f'{100*(1-(s-b)/(d-a)):.1f}%' if d>a else '–')
print('\nGap closed measures the reduction of the Docker minus Apple time difference within this replay only.')
header('Pinned ARM64 load loops', ['Instruction','Docker','Apple','Docker / Apple'])
for load in ('q','pairQ','x','pairX','w','d'):
    times=[]
    for rt in rts:
        g=[r for r in measured(rt+'-cores') if r['load']==load]
        assert Counter(r['cpu'] for r in g)==Counter({str(i):3 for i in range(8)})
        times.append(med(g,'ns',1e6))
    line(load,*times,times[0]/times[1])
header('System controls', ['Test / workers','Unit','Docker','Apple'])
for suffix in ('cpu','memory','local','host'):
    data=[measured(rt+'-'+suffix) for rt in rts]
    for name,n in sorted({(r['case'],int(r['workers'])) for r in data[0]}):
        unit='ns/load' if name.startswith('dependent') else 'GB/s' if name=='copy' else 'ms'
        vals=[]
        for records in data:
            g=[r for r in records if r['case']==name and int(r['workers'])==n]
            if suffix in ('local','host'): assert all(r['extra']=='2031301' for r in g)
            t=med(g,'ns')
            qty=int(g[0]['units'])
            vals.append(t/qty if unit=='ns/load' else qty/t if unit=='GB/s' else t/1e6)
        line(f'{suffix} / {name} / {n}',unit,*vals)
header('Copy rates by libc setting', ['Setting','Working set KiB','Docker GB/s','Apple GB/s'])
for setting in ('','_thunderxt88','_thunderx2t99'):
    for size in (16384,134217728):
        vals=[]
        for rt in rts:
            g=[r for r in measured(rt+setting+'-stream') if r['test']=='memcpy' and int(r['size'])==size]
            vals.append(int(g[0]['bytes'])/med(g,'ns'))
        line(setting[1:] or 'default',size//1024,*vals)
