"""Audit rotating trials. Each reported ratio is paired by run, case and round."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from pathlib import Path
from statistics import geometric_mean, median

SUITE = {
    'taxi':'NYC taxi', 'regions':'Hits regions', 'lineitem':'SF10 lineitem',
    'adcount':'Q2 count', 'adgroups':'Q8 grouped count', 'URL':'URL nonempty',
    'Title':'Title nonempty', 'MobilePhoneModel':'Model nonempty',
    'original37':'Q37 URL ranking', 'original38':'Q38 Title ranking',
    'users100':'Q5 distinct users', 'phrases100':'Q6 distinct phrases',
    'top100':'Q13 phrase ranking', 'google100':'Q21 URL contains',
}

# A separate panel to expose expensive query shapes outside the original
# selection. Each new query uses the original 100 shards exactly once.
EXPANDED = {**SUITE,
    'report-Q9-100':'Q9 distinct users by region',
    'report-Q11-100':'Q11 distinct users by model',
    'report-Q14-100':'Q14 distinct users by phrase',
    'report-Q15-100':'Q15 engine and phrase ranking',
}


def audit_crossover(order):
    """Check position and preceding-engine balance, including round boundaries."""
    width = len(order[0])
    ids = ''.join(str(i) for i in range(width))
    assert 3 <= width <= 5
    assert len(set(order)) == len(order) == width*(width-1)
    for i in range(0, len(order), width):
        square = order[i:i+width]
        for line in [*square, *zip(*square)]:
            assert sorted(line) == list(ids), (line, order)
    # First timed call follows the last warmup. The same transition must
    # occur when the sequence repeats for additional measured rounds.
    stream = ids[-1]+''.join(order)
    assert stream[-1] == ids[-1]
    assert Counter(zip(stream, stream[1:])) == {
        (a,b): width for a in ids for b in ids if a!=b}


def load(path, trial, direct=False):
    samples = defaultdict(lambda: defaultdict(dict))
    with path.open() as f:
        for rec in csv.DictReader(f):
            k = rec['case']
            rows = samples[k][int(rec['round'])]
            name = rec['engine']
            pos, us = int(rec['position']), int(rec['us'])
            assert name not in rows and us>0, (path,k,rec)
            rows[name] = pos, us
    assert samples
    # Verify result checksums are present for every case. The guest compares
    # the exact output after each timing, before the CSV row is emitted.
    logs = [line.split() for line in path.with_suffix('.log').read_text().splitlines()]
    plans = [r[1:] for r in logs if r[:1]==['CROSSOVER']]
    assert len(plans)<=1
    if plans:
        audit_crossover(plans[0])
    outputs = {r[0]: r[1] for r in logs if len(r)==3 and r[-1]=='-' and len(r[1])==64}
    assert outputs.keys()==samples.keys(), path
    bins = {Path(r[1]).name:r[0] for r in logs if len(r)==2 and len(r[0])==64}
    schedules = [r[1] for r in logs if len(r)==2 and r[0]=='rowgroups']
    if schedules:
        assert len(schedules)==1 and schedules[0] in bins
        bins['rowgroups'] = bins[schedules[0]]
    if direct:
        trial = 'table'
    assert all(key in bins for key in ('table','duckdb',trial)), (path,bins)
    data = {}
    for key, rounds in samples.items():
        order = list(rounds[0])
        assert [r for r in order[:2]]==['table','duck'] and trial in order
        if direct:
            assert len(order)==2, (path,order)
        assert set(rounds)==set(range(len(rounds))) and len(rounds)>1
        assert (len(rounds)-1)%len(order)==0, (path,key,'incomplete rotation')
        if plans:
            assert len(order)==len(plans[0][0]) and (len(rounds)-1)%len(plans[0])==0
            assert list(rounds)==list(range(len(rounds)))
        data[key]=[]
        for r, times in sorted(rounds.items()):
            assert set(order)==times.keys()
            if plans:
                indices = plans[0][(r-1)%len(plans[0])] if r else range(len(order))
                assert list(times)==[order[int(q)] for q in indices],(path,key,r)
                assert [v[0] for v in times.values()]==list(range(len(order)))
            else:
                assert all(times[name][0]==(p-r)%len(order) for p,name in enumerate(order))
            if r:
                data[key].append([times[which][1]/1000 for which in ('table','duck',trial)])
    timers = [row[1] for row in logs if len(row)==2 and row[0]=='CLOCK_MONOTONIC']
    assert len(timers)<=1 and all(len(t)==64 for t in timers)
    return data, outputs, (bins['table'],bins['duckdb'],bins[trial],timers[0] if timers else None)


def report(paths, trial, base, controls=False, direct=False, cold=False, monotonic=False, expanded=False):
    merged = defaultdict(list)
    signatures = None
    for path in paths:
        data, outputs, hashes = load(path,trial,direct)
        if monotonic:
            assert hashes[-1],(path,'missing monotonic timer signature')
        assert signatures is None or signatures==(outputs,hashes), (path,'inputs to comparison changed')
        signatures = outputs, hashes
        for k, times in data.items():
            merged[k].extend(times)
    suite = EXPANDED if expanded else SUITE
    if not controls:
        assert merged.keys()==suite.keys(), merged.keys()
    names = list(merged) if controls else list(suite)
    control = '' if direct else f'{base} and '
    label = 'Cold guest files' if cold else 'After warmup'
    print(f'### {trial} versus {control}DuckDB\n')
    if expanded:
        assert not controls and not cold
        print('Separate 18-query panel including four additional full reports. '
              'Each report checks descending counts and the full set of ten rows. '
              'Only the order among tied counts can vary.\n')
    print(f'{label}, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.\n')
    if hashes[-1]:
        print('Both engines use the same monotonic clock. Timing includes the clock request overhead.\n')
    else:
        print('Historical guest wall-clock measurements. Use monotonic reruns for release decisions.\n')
    rotations = [any(line.startswith('CROSSOVER ') for line in p.with_suffix('.log').read_text().splitlines())
                 for p in paths]
    assert len(set(rotations))==1
    if rotations[0]:
        print('Each engine occupied each position equally often. Every distinct ordered '
              'pair of engines occurred equally often across consecutive calls, '
              'including at round boundaries.\n')
    if direct:
        print(f'| Case | DuckDB | {trial} | vs DuckDB | Wins vs DuckDB |')
        print('|---|---:|---:|---:|---:|')
    else:
        print(f'| Case | {base} | DuckDB | Candidate | vs {base} | vs DuckDB | Wins vs {base} | Wins vs DuckDB |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|')
    ratios, before, changes = [], [], []
    totals = [0.0]*3
    for name in names:
        t = merged[name]
        b, d, c = [median(col) for col in zip(*t)]
        for j,time in enumerate((b,d,c)):
            totals[j] += time
        before.append(median(y/x for x,y,z in t))
        ratios.append(median(y/z for x,y,z in t))
        changes.append(median(x/z for x,y,z in t))
        if direct:
            print(f'| {suite.get(name,name)} | {d:.2f} | {c:.2f} | {ratios[-1]:.2f}× | '
                  f'{sum(y>z for x,y,z in t)}/{len(t)} |')
            continue
        print(f'| {suite.get(name,name)} | {b:.2f} | {d:.2f} | {c:.2f} | '
              f'{changes[-1]:.2f}× | {ratios[-1]:.2f}× | '
              f'{sum(x>z for x,y,z in t)}/{len(t)} | {sum(y>z for x,y,z in t)}/{len(t)} |')
    if not controls:
        prev = '' if direct else f' ({geometric_mean(before):.2f}× for {base})'
        print(f'\nThe geometric mean against DuckDB was **{geometric_mean(ratios):.2f}×**{prev}. '
              f'The candidate won {sum(s>1 for s in ratios)} '
              f'of {len(names)} paired medians and reached 2× on {sum(s>=2 for s in ratios)}. '
              f'The ratio of summed per-query medians was {totals[1]/totals[2]:.2f}× '
              f'({totals[1]:,.1f} ms for DuckDB and {totals[2]:,.1f} ms for the candidate).')
    print('\n'+' · '.join(f'[{p.stem}]({p.name})' for p in paths)+'\n')


if __name__=='__main__':
    p = ArgumentParser()
    p.add_argument('trial')
    p.add_argument('files',nargs='+',type=Path)
    p.add_argument('--base',default='v32')
    p.add_argument('--controls',action='store_true')
    p.add_argument('--direct',action='store_true',help='Only the candidate (table) and DuckDB')
    p.add_argument('--expanded',action='store_true',help='Require the separate 18-query panel')
    p.add_argument('--cold',action='store_true',help='Label runs made with DROP_INPUTS=1')
    p.add_argument('--monotonic',action='store_true',help='Require the monotonic timer in every log')
    args = p.parse_args()
    report(args.files,args.trial,args.base,args.controls,args.direct,args.cold,args.monotonic,args.expanded)
