"""Validate complete matched trial sets and summarize only measured rounds."""
import csv,sys
from pathlib import Path
from statistics import median, geometric_mean as geo

root=Path(sys.argv[1])
def rows(p):
    with p.open() as f: return list(csv.DictReader(f))
names={'raw':'URL plain count','url':'URL Snappy count','title':'Title Snappy count',
       'taxi':'Taxi filtered aggregate','url-group':'URL Snappy top 1','title-group':'Title Snappy top 1',
       'Q37':'Q37 projected','Q38':'Q38 projected'}
shared=list(names)
names.update(original37='Q37 original',original38='Q38 original')
parallel=[(k,8) for k in shared]
serial=[(k,1) for k in ('raw','url','taxi')]
engines=['zero','duck']
configs=['docker-host','apple-host','docker-local','apple-local']
labels=['Docker host','Apple host','Docker local','Apple local']
expected={}
for f in ['docker','apple']:
    log=(root/f'{f}-stage.log').read_text()
    assert 'All 124 staged files verified' in log and 'affinity list: 0-7' in log
    assert 'v2.0.1' in log
    if f=='docker': first=log.splitlines()
    else: assert first[:3]==log.splitlines()[:3] and first[-3]==log.splitlines()[-3]
times={}
memory={}
for config in configs:
    cases=parallel+serial
    if config.endswith('host'): cases+=[('original37',8),('original38',8)]
    for block in (1,2,3):
        path=root/f'{config}-{block}'
        logs=list(csv.reader(path.with_suffix('.log').read_text().splitlines()))
        assert len(logs)==len(cases) and {(k,int(t)) for k,t,_ in logs}==set(cases),path
        for k,t,d in logs:
            key={'original37':'Q37','original38':'Q38','raw':'url'}.get(k,k)
            assert len(d)==64 and expected.setdefault(key,d)==d,(path,k,t,d)
        data=rows(path.with_suffix('.csv'))
        if block==3:
            assert len(data)==2*sum(t==8 for k,t in cases)
            for r in data:
                k,e=r['case'],r['engine']
                assert r['threads']=='8' and int(r['peak_pss_kib'])>0
                assert int(r['peak_pss_kib']) >= int(r['peak_anon_pss_kib'])
                assert e!='zero' or int(r['processes'])>1,(config,k,r)
                assert (config,k,e) not in memory
                memory[config,k,e]=r
            continue
        assert len(data)==len(cases)*2*5,path
        for row in data:
            key=(config,row['case'],int(row['threads']),row['engine'],block,int(row['round']))
            assert key not in times and int(row['us'])>0
            times[key]=int(row['us'])/1000
def samples(c,k,t,e,blocks=(1,2)):
    return [times[c,k,t,e,b,r] for b in blocks for r in range(1,5)]
def med(c,k,t,e):return median(samples(c,k,t,e))
def spread(v):
    m=median(v)
    return 100*median(abs(x-m) for x in v)/m
def table(cols):
    print('| '+' | '.join(cols)+' |')
    print('|---|'+'---:|'*(len(cols)-1))
def row(*cells): print('| '+' | '.join(map(str,cells))+' |')
print('# Four-way runtime measurements\n')
print(f'Validated {len(times)} timed results including {len(times)//5} warmups, plus {len(memory)} memory checks. Times in milliseconds.\n')
print('## Warm medians\n')
print('Each cell shows ZeroLang / DuckDB. All cases use eight workers unless marked serial.\n')
table(['Query']+labels)
for k,t in parallel+serial+[('original37',8),('original38',8)]:
    row(names[k]+(' serial' if t==1 else ''), *[' / '.join(f'{med(c,k,t,e):.2f}' for e in engines) if (c,k,t,'zero',1,1) in times else '—' for c in configs])
print('\n## Relative performance and timing spread\n')
print('Geometric means weight the eight shared parallel cases equally. Ratios above one favor the second option. The last two columns give the median relative median absolute deviation across those cases.\n')
table(['Configuration','DuckDB / ZeroLang','ZeroLang MAD','DuckDB MAD'])
for c,label in zip(configs,labels):
    row(label,f"{geo(med(c,k,t,'duck')/med(c,k,t,'zero') for k,t in parallel):.3f}×",*[f'{median(spread(samples(c,k,t,e)) for k,t in parallel):.1f}%' for e in engines])
print()
table(['Comparison','Engine','First block','Second block','Pooled medians','Cases faster for second'])
for a,b in [(0,1),(2,3),(0,2),(1,3)]:
    for e in engines:
        def ratios(blocks):
            return [median(samples(configs[a],k,t,e,blocks))/median(samples(configs[b],k,t,e,blocks)) for k,t in parallel]
        row(labels[a]+' / '+labels[b],e,*[f'{geo(ratios(bs)):.3f}×' for bs in [(1,),(2,),(1,2)]],sum(x>1 for x in ratios((1,2))))
print('\n## Scaling from one to eight workers\n')
table(['Query','Engine']+labels)
for k,_ in serial:
    for e in engines:
        row(names[k],e,*[f'{med(c,k,1,e)/med(c,k,8,e):.2f}×' for c in configs])
print('\n## Parallel throughput in million input rows per second\n')
print('Values use total logical rows before filtering and pruning. Each cell shows ZeroLang / DuckDB.\n')
table(['Query']+labels)
for k,t in parallel:
    n=41169720 if k=='taxi' else 99997497 if k.startswith('Q') else 4000000
    row(names[k],*[' / '.join(f'{n/1000/med(c,k,t,e):.1f}' for e in engines) for c in configs])
print('\n## Sampled peak process-tree PSS in MiB\n')
print('Each cell shows ZeroLang / DuckDB in a separate untimed run. Excludes the VM and unowned page cache.\n')
table(['Query']+labels)
for k,t in parallel:
    row(names[k],*[' / '.join(f"{int(memory[c,k,e]['peak_pss_kib'])/1024:.1f}" for e in engines) for c in configs])
print('\n## Relative median absolute deviation by query\n')
table(['Query','Engine']+labels)
for k,t in parallel:
    for e in engines:
        row(names[k],e,*[f'{spread(samples(c,k,t,e)):.1f}%' for c in configs])

if (root/'startup.csv').exists():
    startup=rows(root/'startup.csv')
    assert len(startup)==20
    print('\n## Fresh container for one host-mounted URL count\n')
    table(['CLI','ZeroLang ms','DuckDB ms'])
    for rt in ('docker','container'):
        values=[]
        for e in engines:
            selected={int(r['round']):float(r['ms']) for r in startup if r['runtime']==rt and r['engine']==e}
            assert set(selected)==set(range(5))
            values.append(f'{median(selected[r] for r in range(1,5)):.1f}')
        row(rt,*values)
