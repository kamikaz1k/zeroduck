"""Pair guest resource counters with the exact same timed, validated calls."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
from statistics import median
import csv
from goal_report import SUITE, load


def usage(timings):
    stats = timings.with_name(timings.stem+'-stats.csv')
    with timings.open() as f:
        expected = list(csv.DictReader(f))
    with stats.open() as f:
        actual = list(csv.DictReader(f))
    assert len(expected)==len(actual)>0, (timings,stats)
    lines = timings.with_suffix('.log').read_text().splitlines()
    assert stats.read_text().splitlines()==[s[6:] for s in lines if s.startswith('usage,')]
    for t,u in zip(expected,actual):
        assert all(t[k]==u[k] for k in t), (t,u)
        if t['round']!='0':
            yield u


def report(paths,base,cold):
    data = defaultdict(lambda:defaultdict(list))
    reference = None
    for path in paths:
        _,outputs,hashes = load(path,'table')
        assert reference is None or reference==(outputs,hashes)
        reference = outputs,hashes
        for row in usage(path):
            name = {'table':base,'duck':'DuckDB'}.get(row['engine'],row['engine'])
            data[row['case']][name].append(row)
    print('### Guest resource use\n')
    if cold:
        print('Clean pages of the named input files were advised away in the guest before '
              'each invocation. The host may still cache those blocks.\n')
    else:
        print('One warmup per engine and query. Input pages can still be evicted.\n')
    print('Medians across measured rounds. CPU time covers the cgroup, including child '
          'processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. '
          'The last column counts individual runs with a positive read delta. '
          'Counter reads and output comparison are outside the wall timer.\n')
    print('| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |')
    print('|---|---|---:|---:|---:|---:|---:|')
    for key in sorted(data,key=lambda k:list(SUITE).index(k) if k in SUITE else len(SUITE)):
        for engine,rows in data[key].items():
            def med(field):
                return median(int(row[field]) for row in rows)
            print(f'| {SUITE.get(key,key)} | {engine} | {med("us")/1000:.2f} | '
                  f'{med("cpu_us")/1000:.1f} | {med("read_bytes")/1e6:,.2f} | '
                  f'{med("major"):g} | {sum(int(r["read_bytes"])>0 for r in rows)}/{len(rows)} |')
    print('\n'+' · '.join(f'[{p.stem}]({p.stem}-stats.csv)' for p in paths))


if __name__=='__main__':
    parser = ArgumentParser()
    parser.add_argument('files',nargs='+',type=Path)
    parser.add_argument('--base',required=True)
    parser.add_argument('--cold',action='store_true')
    args = parser.parse_args()
    report(args.files,args.base,args.cold)
