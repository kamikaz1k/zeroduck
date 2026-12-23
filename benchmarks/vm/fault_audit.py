"""Check fault counters across archived query records without changing any timing data."""
from collections import Counter
import csv
from pathlib import Path
import sys

ROOT=Path('benchmarks/results/goal')


def status(faults,major):
    if major<0 or (faults is not None and faults<0):
        return 'negative'
    if faults is not None and major>faults:
        return 'major exceeds total'
    if max(major,faults or 0)>=10**9:
        return 'billion or more'
    return ''


def inspect(paths):
    files,counts,bad=Counter(),Counter(),[]
    for path in paths:
        with path.open() as data:
            rows=csv.DictReader(data)
            header=rows.fieldnames
            if not header or 'engine' not in header:
                continue
            if 'pgfault' in header:
                kind='Paired snapshots'
            elif 'child_major' in header:
                kind='Child process'
            elif 'major' not in header:
                continue
            elif 'faults' in header:
                kind='Combined log' if 'key' in header else 'Per-call totals'
            else:
                kind='Major only'
            files[kind]+=1
            before=None
            for number,row in enumerate(rows,2):
                assert None not in row and None not in row.values(),(path,number)
                if kind=='Paired snapshots':
                    if row['point']=='before':
                        assert before is None
                        before=row
                        continue
                    assert before and row['point']=='after'
                    assert all(row[k]==before[k] for k in ('case','engine','round','position'))
                    n,m=(int(row[k])-int(before[k]) for k in ('pgfault','pgmajfault'))
                    before=None
                elif kind=='Child process':
                    m=int(row['child_major'])
                    n=m+int(row['child_minor'])
                else:
                    m=float(row['major'])
                    n=float(row['faults']) if 'faults' in row else None
                counts[kind]+=1
                flag=status(n,m)
                if flag:
                    bad.append((path.name,number,row['engine'],row.get('case',row.get('key')),n,m,flag))
            assert before is None
    return files,counts,bad


def report(paths):
    files,counts,bad=inspect(paths)
    print('# Consistency of recorded page fault counts\n')
    print('The archive spans several counter formats, including derived logs and warmup '
          'calls. Records can overlap across files. Counts are checks of telemetry, '
          'not a number of distinct query executions. A negative delta, more major faults '
          'than all faults or a billion faults in a call flags the observation. The '
          'last check catches spikes on the scale of the cumulative guest counter. '
          'Rows with major faults alone cannot check the total. Plausible readings '
          'can still include unrelated cgroup work.\n')
    print('| Format | Files | Records checked |')
    print('|---|---:|---:|')
    for key in sorted(files):
        print(f'| {key} | {files[key]} | {counts[key]:,} |')
    print(f'| All | {sum(files.values())} | {sum(counts.values()):,} |\n')
    print('## Flagged observations\n')
    print('Elapsed-time measurements and result checks remain unchanged. The '
          '[paired memory analysis](reclaim-pressure48.md) excludes affected counts '
          'only from the two fault metrics, with sample sizes for each comparison.\n')
    print('| File | CSV line | Engine | Case | All faults | Major | Reason |')
    print('|---|---:|---|---|---:|---:|---|')
    for file,number,engine,key,n,m,flag in bad:
        total='—' if n is None else f'{n:,.0f}'
        print(f'| [{file}]({file}) | {number} | {engine} | {key} | {total} | {m:,.0f} | {flag} |')


if __name__=='__main__':
    assert __debug__
    assert sys.argv[1:] in ([],['--preview'])
    report(p for p in sorted(ROOT.glob('*.csv'))
           if not (sys.argv[1:] and p.name.startswith('reclaimMain48-')))
