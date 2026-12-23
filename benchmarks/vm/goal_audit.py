"""Cross-check release panels and resample whole engine rotations within runs."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import geometric_mean, median
import csv

from goal_report import SUITE, EXPANDED, load
from goal_io import usage

ORIGINAL = ('adcount','adgroups','original37','original38','users100','phrases100','top100','google100')


def read_panel(path, trial, reverse):
    with path.open() as f:
        sequence = list(csv.DictReader(f))
    engines = {r['engine'] for r in sequence}
    assert engines in ({'duck','table'}, {'duck','table',trial}), (path, engines)
    width = len(engines)
    times, outputs, hashes = load(path, trial, width == 2)
    assert hashes[-1], (path,'missing monotonic clock')
    cases = {len(SUITE):tuple(SUITE),len(EXPANDED):tuple(EXPANDED),len(ORIGINAL):ORIGINAL}[len(times)]
    ordered = cases[::-1] if reverse else cases
    assert tuple(times)==ordered, (path,'case order',tuple(times))
    rounds = len(times[cases[0]])
    # Check the recorded order as well as the position and engine constraints
    # already checked by load(). No incomplete cases, stragglers or duplicates.
    assert [(r['case'],int(r['round']),int(r['position'])) for r in sequence] == [
        (case,i,p) for case in ordered for i in range(1+rounds) for p in range(width)], path
    assert len(list(usage(path))) == rounds * len(cases) * width
    return cases, width, rounds, times, outputs, hashes


def score(data):
    ratios = [median(d/t for _,d,t in pairs) for pairs in data.values()]
    sums = [sum(median(row[i] for row in pairs) for pairs in data.values()) for i in range(3)]
    return geometric_mean(ratios), sums[1]/sums[2], sum(r>=2 for r in ratios), sum(r>1 for r in ratios)


def combine(runs, width, rng=None):
    pairs = defaultdict(list)
    for run in runs:
        for case, rows in run.items():
            if rng is None:
                pairs[case].extend(rows)
            else:
                n = len(rows)//width
                for _ in range(n):
                    i = rng.randrange(n)*width
                    pairs[case].extend(rows[i:i+width])
    return pairs


def band(samples):
    values = sorted(samples)
    n = len(values)
    return f'{values[n//40]:.2f}–{values[n-1-n//40]:.2f}×'


def audit(panels, trial, draws, bindir):
    assert __debug__ and draws>=40 and panels
    ref = {}
    used = set()
    print(f'## Reproduction checks for {trial}\n')
    print('Forward and reverse orders are audited separately. Each row uses the same '
          'reader, DuckDB build and monotonic timer. The original 14 queries, eight '
          'cold controls and 18-query expansion each have separate scores. '
          'No timings are pooled across rows.\n')
    print('| Panel | Cases | Paired rounds per case | Faster | At least 2× | Geometric | Forward / reverse | Sum ratio | Forward / reverse |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    uncertainty = []
    links = []
    for label, forward, reverse in panels:
        runs = []
        for rev, name in enumerate((forward, reverse)):
            path = Path(name)
            assert path.resolve() not in used
            used.add(path.resolve())
            cases, width, rounds, times, outputs, hashes = read_panel(path, trial, rev)
            baseline, duck, candidate, timer = hashes
            for key, digest in [('duckdb',duck),(trial,candidate),('monotonic',timer),
                                *([('v32',baseline)] if width==3 else []), *outputs.items()]:
                assert ref.setdefault(key,digest) == digest, (path,key,'identity or output changed')
            if rev:
                assert check==(cases,width,rounds), (label,'unbalanced forward and reverse')
            check = cases,width,rounds
            runs.append(times)
        gm, total, twice, wins = score(combine(runs,width))
        f,r = [score(rows) for rows in runs]
        print(f'| {label} | {len(cases)} | {2*rounds} | {wins} | {twice} | {gm:.2f}× | '
              f'{f[0]:.2f} / {r[0]:.2f} | {total:.2f}× | {f[1]:.2f} / {r[1]:.2f} |')
        rng = Random(621734)
        samples = [score(combine(runs,width,rng))[:2] for _ in range(draws)]
        intervals = [band(values) for values in zip(*samples)]
        uncertainty.append((label,*intervals))
        links.append(' · '.join(f'[{Path(n).stem}]({Path(n).name})' for n in (forward,reverse)))
    if bindir:
        for file in ['duckdb',trial,'monotonic','v32']:
            if file in ref:
                assert sha256((bindir/file).read_bytes()).hexdigest()==ref[file], file
    print('\n### Sensitivity to round selection\n')
    print(f'Central 95% of {draws:,} bootstrap replicates. Each replicate resamples '
          'complete rotations with replacement within each query and order. The paired '
          'engines stay together and query weights stay fixed. This describes variability '
          'inside these runs. It cannot capture variation between machines, sustained '
          'background load or the choice of queries.\n')
    print('| Panel | Geometric | Sum ratio |\n|---|---:|---:|')
    for row in uncertainty:
        print('| '+' | '.join(row)+' |')
    print('\nEach run includes all warmups and complete, ordered engine rotations. '
          'Every recorded result digest matches across all panels that ran that case. '
          'Each timing has a matching raw resource record.\n')
    for label, link in zip(panels,links):
        print(f'* {label[0]} · {link}')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('The audit requires Python assertions')
    parser = ArgumentParser()
    parser.add_argument('trial')
    parser.add_argument('--panel',nargs=3,action='append',required=True,
                        metavar=('LABEL','FORWARD','REVERSE'))
    parser.add_argument('--draws',type=int,default=4000)
    parser.add_argument('--bindir',type=Path)
    args = parser.parse_args()
    audit(args.panel,args.trial,args.draws,args.bindir)
