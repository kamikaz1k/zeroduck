"""Check diagnostics for the private composite counter map and shared writes."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys


LAYOUTS={'meter-base':'v47','meter-wide':'2048 direct','meter-half':'512 × 2','counter-meter':'1024 × 2'}


def load(path,rounds):
    log=path.with_suffix('.err').read_text().splitlines()
    for name in LAYOUTS:
        h=sha256((Path('.build/runtime-bin')/name).read_bytes()).hexdigest()
        assert any(line.startswith(h+'  ') and line.endswith('/'+name) for line in log[:5])
    expected={k:int(n) for k,n,h,_ in (line.split() for line in log[5:])}
    assert expected and len(expected)+5==len(log)
    workers=defaultdict(set)
    sums=defaultdict(Counter)
    with path.open() as f:
        for r in csv.DictReader(f):
            k,name=r['case'],r['reader']
            trial=k,name,int(r['repeat'])
            w=int(r['worker'])
            assert name in LAYOUTS and w not in workers[trial] and 0<=w<8
            assert int(r['expected'])==expected[k]
            workers[trial].add(w)
            seen,flushed,conflicts,spills=[int(r[t]) for t in ('selected','flushed','conflicts','shared')]
            assert 0<=spills<=conflicts<=seen and 0<=flushed<=seen-spills
            assert name not in ('meter-base','meter-wide') or conflicts==spills
            sums[trial].update(dict(n=seen,flush=flushed,conflict=conflicts,direct=spills,
                                    total=flushed+spills,second=conflicts-spills))
    assert set(sums)=={(k,e,r) for k in expected for e in LAYOUTS for r in range(1,rounds+1)}
    values=defaultdict(list)
    for (k,e,r),counts in sums.items():
        assert counts['n']==expected[k]>0 and len(workers[k,e,r])==8
        assert 0<counts['total']<=counts['n']
        values[k,e].append(counts)
    return values,expected


def report(path,rounds):
    values,expected=load(path,rounds)
    print('# Composite frequency updates per query\n')
    print(f'Each case has {rounds} runs of each layout. The guest checks the output '
          'against DuckDB, then counts selected rows independently. The recorder sums '
          'rows from eight workers before taking medians. Direct updates follow a private '
          'conflict. Each occupied private counter also needs one shared add at page end. '
          'Shared writes count completed increments, including flushes. Retries of an '
          'exclusive store are not extra logical increments. The second location can '
          'absorb a conflict by inserting a counter or by incrementing it. The timings '
          'use separate readers without these recording instructions.\n')
    print('| Query | Rows | Shared writes in v47 | 2048 direct | 512 × 2 | 1024 × 2 | Change with 1024 × 2 |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for k,n in expected.items():
        counts=[median(x['total'] for x in values[k,e]) for e in LAYOUTS]
        print('| '+k+f' | {n:,} | '+' | '.join(f'{x:,.1f}' for x in counts)+f' | {counts[-1]/counts[0]-1:+.2%} |')
    print('\n| Query | Map | First conflicts | Served by second | Direct adds | Page flushes | Shared per row |')
    print('|---|---|---:|---:|---:|---:|---:|')
    for k,n in expected.items():
        for name,label in LAYOUTS.items():
            vals=[median(x[field] for x in values[k,name])
                  for field in ('conflict','second','direct','flush','total')]
            print(f'| {k} | {label} | '+' | '.join(f'{x:,.1f}' for x in vals[:-1])+f' | {vals[-1]/n:.2%} |')
    print(f'\n[Counts]({path.name}) · [Reader checksums and query digests]({path.with_suffix(".err").name})')


if __name__=='__main__':
    assert __debug__
    report(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 4)
