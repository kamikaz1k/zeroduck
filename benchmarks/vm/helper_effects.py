"""Paired comparison of one helper, additional helpers and the combined reader."""
from contextlib import redirect_stdout
from pathlib import Path
from statistics import median
import subprocess
import sys

from factors import compare, fmt, observations, totals
from goal_report import EXPANDED
from paired_lists import ALTERNATE, TRACES
from trial_orders import BIN, VM, plans, run
from trial_summary import read

READERS = {
    'blend': ('v47', 'direct-index-next', 'lend-fixed', 'direct-lend'),
    'many': ('v47', 'direct-index-next', 'direct-lend', 'direct-pages')
}


def read_pair(prefix, fields, repeat=False):
    names = READERS[prefix]
    tag = prefix + ('fields48' if fields else 'helper48')
    if fields and repeat:
        tag = prefix + 'Repeat48'
    if fields:
        subprocess.run([sys.executable, VM/'alternate_trials.py', tag, *names[1:], '--audit'],
                       stdout=sys.stderr, check=True)
    else:
        plan = plans(VM/'trials48.tsv')[tag]
        assert (plan['baseline'], *plan['candidates'].split()) == names
        with redirect_stdout(sys.stderr):
            run(plan, TRACES, audit=True)
    first, second = orders = [read(TRACES/f'{tag}-{side}.csv', names[0], BIN) for side in 'ab']
    assert first[1] == second[1][::-1] and first[2] == second[2] == 20 and first[3] == second[3]
    assert list(first[0]) == list(second[0])[::-1] == list(names[1:])
    if fields:
        assert first[1] == list(ALTERNATE)
    return {k: [observations(o, names, k) for o in orders] for k in first[1]}


def groups(data, fields):
    if fields:
        affected = ['check-original', 'check-titles']
        assert set(data) == set(ALTERNATE)
        yield 'Other 14', list(data)
        yield 'Original URLs and titles', affected
        yield 'Other 12', [k for k in data if k not in affected]
    else:
        real = [k for k in data if k.startswith(('phrases', 'exact-'))]
        synthetic = [k for k in data if k.endswith('-exact')]
        assert len(real) == 7 and len(synthetic) in (9, 10)
        yield 'ClickBench string DISTINCT', real
        yield 'Generated DISTINCT', synthetic
        yield 'Remaining controls', [k for k in data if k not in real+synthetic]


def report(prefix,repeat=False):
    trials = [read_pair(prefix, fields, repeat) for fields in (False, True)]
    names = READERS[prefix]
    assert set(trials[0]).isdisjoint(trials[1])
    single = prefix == 'blend'
    print('# ' + ('Combining one helper with the other changes' if single else
                 'What additional helpers contribute') + '\n')
    if repeat:
        print(f'This repeats the [other columns]({prefix}fields48.md) after a load spike. '
              'The first set of diagnostic cases is unchanged and is counted only once '
              'when comparing these studies. Both measurements are retained.\n')
    else:
        path=TRACES/f'{prefix}fields48-b-load.csv'
        import csv
        with path.open() as file:
            peak=max(float(r['load_1m']) for r in csv.DictReader(file))
        if peak>55:
            print(f'The [reverse order]({path.name}) on the other columns reached a '
                  f'one-minute host load of {peak:.2f}. Retain every call and check the repeat.\n')
    field_report = prefix + ('Repeat48' if repeat else 'fields48')
    print('A uses direct row offsets, a smaller reducer index and a prefetch on overflow. ' +
          ('B adds one idle worker on eligible scalar byte DISTINCT pages to v47. '
           'C combines A and B. The comparisons against A and v47 isolate the same '
           'helper change on two backgrounds.' if single else
           'B adds one idle worker on eligible scalar byte DISTINCT pages to A. '
           'C raises that limit to three. Comparing C with B isolates the extra workers.') +
          ' Both directions compare all four readers to DuckDB on the same calls. '
          'Each input had 20 measured rounds per order. See the '
          f'[diagnostics]({prefix}helper48-summary.md) and [other fields]({field_report}.md).\n')
    print('A, B and C are ' + ', '.join(f'`{name}`' for name in names[1:]) + '. '
          'Each total adds one median time in milliseconds per query. Larger speedups '
          'favor the reader in the denominator. These are single-query repetitions. '
          'Complete passes are measured separately.\n')
    print('| Queries | Count | Order | v47 | A | B | C | DuckDB | v47 / B | A / B | A / C | B / C | DuckDB / C |')
    print('|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for fields, data in enumerate(trials):
        for title, keys in groups(data, fields):
            for index, label in enumerate(('Forward', 'Reverse', 'Both')):
                t = totals([sum(data[k], []) if index == 2 else data[k][index] for k in keys])
                ratios = [fmt(t[i]/t[j]) for i,j in ((0,2), (1,2), (1,3), (2,3), (4,3))]
                print('| '+' | '.join([title, str(len(keys)), label, *(f'{x:.2f}' for x in t), *ratios])+' |')
    print('\n## Paired observations\n')
    base = 1 if single else 2
    earlier = 'A' if single else 'B'
    print('Each pair of ratios shows the forward and reverse medians of within-round speedups. '
          f'Saved time, wins and guest CPU compare C with {earlier}. '
          'Positive saved time means C ran faster. Guest CPU can include unrelated work.\n')
    print('| Query | v47 / B | A / B | A / C | B / C | Saved ms | Wins | CPU | DuckDB / C |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for data in trials:
        for key, pair in data.items():
            entries = sum(pair, [])
            ratios = [' · '.join(fmt(compare(rows,i,j)) for rows in pair)
                      for i,j in ((0,2), (1,2), (1,3), (2,3))]
            delta = [wall[base]-wall[3] for wall,cpu in entries]
            print('| '+' | '.join([ALTERNATE.get(key,EXPANDED.get(key,key)), *ratios,
                                  f'{median(delta):+.2f}', f'{sum(x>0 for x in delta)}/{len(delta)}',
                                  fmt(compare(entries,base,3,1)), fmt(compare(entries,4,3))])+' |')


if __name__ == '__main__':
    assert __debug__ and len(sys.argv) in (2,3) and sys.argv[2:] in ([],['--repeat'])
    report(sys.argv[1],len(sys.argv)==3)
