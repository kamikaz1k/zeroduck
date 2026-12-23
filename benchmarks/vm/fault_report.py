"""Compare process-tree faults outside the DuckDB time trials."""
from collections import defaultdict
from pathlib import Path
import csv
import hashlib
from statistics import median
import sys


def report(source):
    images = Path('.build/runtime-bin')
    groups = defaultdict(dict)
    checks = source.with_suffix('.err').read_text()
    checked = set()
    rounds = set()
    with source.open() as f:
        for row in csv.DictReader(f):
            engine = row['engine']
            if engine not in checked:
                assert hashlib.sha256((images/engine).read_bytes()).hexdigest() in checks
                checked.add(engine)
            key = row['case'], engine
            r = int(row['round'])
            assert r not in groups[key]
            groups[key][r] = [int(row[k]) for k in ('child_minor','child_major','child_sys_ticks','hz','cgroup_read_bytes')]
            rounds.add(r)
    assert len(rounds)>=4 and set(range(len(rounds)))==rounds
    assert all(set(vals)==rounds for vals in groups.values())
    assert len(groups)==len(checked)*len({case for case,_ in groups})
    print(f'### [{source.stem}]({source.name}) · [Reader checksums]({source.stem}.err)\n')
    print('| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |')
    print('|---|---|---:|---:|---:|---:|')
    for (key,engine),rows in groups.items():
        values = [v for r,v in rows.items() if r]
        minor,major,kernel,hz,read = zip(*values)
        assert len(set(hz))==1 and min(read)>=0
        print(f'| {key} | {engine} | {median(minor):,.0f} | {median(major):,.0f} | '
              f'{1000*median(kernel)/hz[0]:,.0f} | {median(read)/1e6:,.2f} |')
    print(f'\n{len(rounds)-1} measured runs per cell.\n')


if __name__=='__main__':
    print('## Guest page faults and kernel time\n')
    print('Separate diagnostic runs against DuckDB output, one warmup each. '
          'Medians include all subsequent rounds. Kernel CPU time adds the '
          'process tree across cores and is rounded to guest clock ticks. '
          'Read volume covers the guest cgroup. Minor faults do not count '
          'unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).\n')
    for path in sys.argv[1:]:
        report(Path(path))
