"""Direct comparison of two candidate CLI executables and DuckDB on whole passes."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import csv
from pathlib import Path
import re
import subprocess
import sys

from control_distance import score
from goal_io import usage
from goal_report import audit_crossover, load
from matched_effects import measure
from paired_lists import ALTERNATE, EXPANDED, LABELS, ORDERS, alternate_oracle
from workload_sweep import BIN, DRIVERS, DUCK, REFERENCE, TIMER, TRACES, V47, VM, files, hashes, summary

ORIGINAL = TRACES / 'alternate47.log'
PANELS = {'expanded': list(EXPANDED), 'other': list(ALTERNATE)}
SOURCES = [*DRIVERS, REFERENCE, REFERENCE.with_suffix('.log'), ORIGINAL,
           *(VM / f for f in ('paired_lists.py', 'paired_lists.sh', 'channel_client.sh',
              'alternate_cases.sh', 'compare_lists.sh', 'compare_lists.py',
              'matched_effects.py', 'control_distance.py'))]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_protocol():
    shell = (VM/'compare_lists.sh').read_text()
    old = (VM/'paired_lists.sh').read_text()
    original = shell.replace(
        'reader=$1 rounds=$2 side=$3 reference=$4\nshift 4\n'
        '[[ $reference =~ ^[a-zA-Z0-9-]+$ && $reference != "$reader" && $reference != channel-* && $reader != channel-* ]]',
        'reader=$1 rounds=$2 side=$3\nshift 3').replace('cp "/binset/$reference"', 'cp /binset/v47')
    assert old == original and old != shell
    assert shell.count('cp "/binset/$reference" "$tmp/table"') == 1
    assert shell.count('reference=$4') == 1
    assert (digest(BIN/'duckdb'), digest(BIN/'monotonic')) == (DUCK, TIMER)


def answers():
    _, known, signed = load(REFERENCE, 'table', True)
    assert signed == (V47, DUCK, V47, TIMER) and set(known) == set(EXPANDED)
    return {**known, **alternate_oracle(ORIGINAL)}


def collect(artifact, left, right, rounds, order, keys):
    trace = artifact.with_name(artifact.stem+'-load.csv')
    cmd = [sys.executable, VM/'host_memory.py', trace, artifact.stem, VM/'guests.sh',
           'apple', 'bash', '/scripts/vm/compare_lists.sh', right, str(rounds), order, left, *keys]
    log = artifact.with_suffix('.log')
    with artifact.open('x') as out, log.open('x') as err:
        proc = subprocess.run(cmd, stdout=out, stderr=err)
    if proc.returncode:
        print(log.read_text()[-440:], file=sys.stderr)
        proc.check_returncode()
    with artifact.with_name(artifact.stem+'-stats.csv').open('x') as stats:
        for line in log.read_text().splitlines(keepends=True):
            if line.startswith('usage,'):
                stats.write(line[6:])


def verify(artifact, left, right, rounds, order, keys, oracle):
    data, results, sig = load(artifact, right)
    assert sig == (digest(BIN/left), DUCK, digest(BIN/right), TIMER)
    assert list(data) == keys and all(len(v) == rounds for v in data.values())
    assert results == {k: oracle[k] for k in keys}
    schedule = ORDERS[order]
    audit_crossover(schedule)
    trace = artifact.with_name(artifact.stem+'-load.csv')
    with trace.open() as f:
        marks = list(csv.DictReader(f))
    assert marks[0]['point'] == 'start' and marks[-1]['point'] == 'finish'
    rows = iter(usage(artifact))
    names = ('table', 'duck', right)
    # Check the full sequence in addition to the per-case crossover in load().
    rotations = ['012'] + schedule*(rounds//6)
    with artifact.open() as f:
        expected = ((r, pos, names[int(ix)], k) for r, seq in enumerate(rotations)
                    for pos, ix in enumerate(seq) for k in keys)
        for row, want in zip(csv.DictReader(f), expected, strict=True):
            assert (int(row['round']), int(row['position']), row['engine'], row['case']) == want
    passes = []
    for r, seq in enumerate(rotations[1:], 1):
        p = {}
        for pos, ix in enumerate(seq):
            label = names[int(ix)]
            for k in keys:
                row = next(rows)
                assert (int(row['round']), int(row['position']), row['case'], row['engine']) == (r, pos, k, label)
                t, cpu, reads = (int(row[q]) for q in ('us','cpu_us','read_bytes'))
                assert t > 0 and min(cpu, reads) >= 0 and data[k][r-1][int(ix)] == t/1000
                assert (label, k) not in p
                p[label, k] = (t, cpu, reads)
        passes.append(p)
    assert next(rows, None) is None
    return passes, trace


def render(tag, left, right, panels, logs, rounds):
    print(f'# Two CLI candidates on the same complete passes\n')
    print(f'Compare `{left}` (A, labeled table in each CSV) with `{right}` (B) '
          'and DuckDB 2.0.1. Each reader starts a new process per query. The DuckDB '
          'process stays open for a direction. Warmup precedes measurement. The '
          'shell timing and result checks are identical to those of the v47 studies. '
          f'All {rounds} passes per direction are included here. These calls never '
          'enter the v47 control pool.\n')
    print('Geometric gives equal weight to within-query paired median speedups. '
          'Summed divides independent per-query median totals. The gap is the '
          'summed reader time minus half the summed DuckDB time in milliseconds. '
          'Median pass compares paired totals for the whole list.\n')
    print('In the comparison tables, values over one favor B. Forward and '
          'reverse are medians of paired ratios by order. Saved time is the '
          'median difference in ms, CPU uses guest-wide CPU time, and reads '
          'counts calls with positive guest reads for A, B and DuckDB. All rows '
          'are included even when the difference in code does not affect a query.\n')
    for panel, passes in panels.items():
        keys = PANELS[panel]
        print(f'## {len(keys)} queries · [Forward]({tag}-{panel}-a.csv) · [Reverse]({tag}-{panel}-b.csv)\n')
        print('| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× |')
        print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
        for label, selected in [('Forward',passes[:rounds]),('Reverse',passes[rounds:]),('Both',passes)]:
            for name, e in [('A','table'),('B',right)]:
                v = score([{k: (p[e,k][0], p['duck',k][0]) for k in keys} for p in selected], keys)
                print(f"| {label} | {name} | {v['g']:.3f}× | {v['s']:.3f}× | {v['z']:.2f} | "
                      f"{v['d']:.2f} | {v['gap']:+.2f} | {v['r']:.3f}× | {v['hit']}/{v['n']} |")
        print('\n| Query | Forward | Reverse | A / B | B wins | Saved ms | CPU | DuckDB / A | DuckDB / B | Reads |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---|')
        group = [('All',keys)]
        if (left, right) == ('direct-index-next','direct-lend'):
            active = [k for k in keys if k in ('check-original','check-titles','phrases100')]
            group.extend([('Help observed',active),('Remaining',[k for k in keys if k not in active])])
        for label, selected in [*group, *((LABELS[k],[k]) for k in keys)]:
            v = measure(right, selected, passes)
            cpu = f"{v['cpu']:.3f}×" if v['cpu'] is not None else '—'
            reads = ' / '.join(map(str,v['reads']))
            print(f"| {label} | {v['a']:.3f}× | {v['b']:.3f}× | {v['relative']:.3f}× | {v['wins']}/{v['count']} | "
                  f"{v['delta']:+.2f} | {cpu} | {v['old']:.3f}× | {v['new']:.3f}× | {reads} |")
        if len(group) > 1:
            print('\nHelp observed includes just the queries with at least one acquired '
                  'page in the earlier [independent worker measurements](lend48-work.md). '
                  'Actual involvement can vary between calls.')
        print()
        summary(logs[panel])
    print(f'\n[Driver](../../vm/compare_lists.py) · [Signatures]({tag}-comparison.sha256)\n')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('left')
    parser.add_argument('right')
    parser.add_argument('--rounds', type=int, default=12)
    parser.add_argument('--audit', action='store_true')
    args = parser.parse_args()
    assert __debug__ and args.rounds > 0 and args.rounds % 6 == 0
    assert all(re.fullmatch('[a-zA-Z0-9-]+',t) for t in (args.tag,args.left,args.right))
    assert args.left != args.right and not any(v.startswith('channel-') or v in (
        'duck','table','duckdb','monotonic','v47') for v in (args.left,args.right))
    check_protocol()
    oracle = answers()
    def record(name, body):
        path = TRACES/(args.tag+name)
        if args.audit:
            assert path.read_text() == body
        else:
            with path.open('x') as f:
                f.write(body)
        return path
    sources = [*SOURCES, *(BIN/r for r in (args.left,args.right,'monotonic','duckdb'))]
    signed = hashes(sources)
    evidence = [record('-comparison.txt', f'{args.left} {args.right} {args.rounds}\n'+signed)]
    panels, logs = {}, {}
    for panel, keys in PANELS.items():
        panels[panel], logs[panel] = [], []
        for direction in 'ab':
            path = TRACES/f'{args.tag}-{panel}-{direction}.csv'
            if not args.audit:
                collect(path, args.left, args.right, args.rounds, direction,
                        keys if direction == 'a' else keys[::-1])
            assert hashes(sources) == signed
            calls, trace = verify(path,args.left,args.right,args.rounds,direction,
                                  keys if direction == 'a' else keys[::-1],oracle)
            panels[panel].extend(calls)
            logs[panel].append(trace)
            evidence.extend([path,path.with_suffix('.log'),path.with_name(path.stem+'-stats.csv'),trace,*files(trace)])
            print('Verified',path.stem,flush=True)
    out = StringIO()
    with redirect_stdout(out):
        render(args.tag,args.left,args.right,panels,logs,args.rounds)
    evidence.append(record('.md',out.getvalue()))
    record('-comparison.sha256',hashes(evidence))


if __name__ == '__main__':
    main()
