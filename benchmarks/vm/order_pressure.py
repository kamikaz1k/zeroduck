"""Describe all matched orders of the unchanged CLI and DuckDB, with host context."""
import csv
from statistics import median

from control_distance import ALTERNATE, EXPANDED, TRACES, controls
from goal_io import usage
from host_memory import files, parse

FIELDS = ('load', 'swap')
NAMES = ('table', 'duck')


def context(tag, side, passes):
    prefix = f'{tag}-{side}'
    path = TRACES/f'{prefix}-load.csv'
    with path.open() as f:
        trace = list(csv.DictReader(f))
    assert trace[0]['point'] == 'start' and trace[-1]['point'] == 'finish'
    assert int(trace[0]['cpus']) > 0
    assert all(r['order'] == prefix and r['cpus'] == trace[0]['cpus'] for r in trace)
    seconds = float(trace[-1]['elapsed_s'])
    assert seconds > 0
    (size, before), (other, after) = [parse(p.read_text()) for p in files(path)]
    assert size == other and after['Swapouts'] >= before['Swapouts']
    swap = (after['Swapouts'] - before['Swapouts']) * size / 2**20
    load = [float(r['load_1m']) for r in trace]
    events = [{} for _ in passes]
    for row in usage(TRACES/f'{prefix}.csv'):
        if row['engine'] in NAMES:
            idx = int(row['round'])-1
            key = row['case'], NAMES.index(row['engine'])
            assert 0 <= idx < len(events) and key not in events[idx]
            assert int(row['us']) == passes[idx][key[0]][key[1]]
            events[idx][key] = int(row['read_bytes'])
    times = []
    for p, obs in zip(passes, events, strict=True):
        assert len(obs) == len(p)*2
        z,d = [sum(pair[i] for pair in p.values()) for i in (0,1)]
        reads = [sum(obs[k,i] for k in p) / 2**20 for i in (0,1)]
        times.append((z / 1000, d / 1000, *reads, d/z, int(d >= 2*z)))
    return dict(tag=tag, side=side, times=times, load=median(load), peak=max(load),
                swap=swap/seconds, total=swap, seconds=seconds)


def split(items, field):
    halves = [[], []]
    for side in 'ab':
        rows = sorted((x for x in items if x['side']==side), key=lambda x:(x[field],x['tag']))
        cut = len(rows)//2
        assert cut > 0
        halves[0].extend(rows[:cut])
        halves[1].extend(rows[cut:])
    assert len({(r['tag'],r['side']) for g in halves for r in g}) == len(items)
    return halves


def stats(items):
    # One value per order. The shorter six-pass control is retained.
    medians = [[median(v) for v in zip(*r['times'],strict=True)] for r in items]
    z,d,rz,rd,speed,_ = [median(v) for v in zip(*medians,strict=True)]
    count = sum(len(r['times']) for r in items)
    hits = sum(p[-1] for r in items for p in r['times'])
    return z,d,rz,rd,speed,hits,count


def show(rows, label):
    z,d,rz,rd,speed,hits,count = stats(rows)
    load,peak,swap,total = [median(r[k] for r in rows) for k in ('load','peak','swap','total')]
    print(f'| {label} | {len(rows)} | {load:.2f} | {peak:.2f} | {swap:.2f} | {total:,.0f} | '
          f'{z:,.1f} | {d:,.1f} | {rz:,.1f} | {rd:,.1f} | {speed:.3f}× | {hits}/{count} |')


def render(sets):
    print('# Mac load and paging during matched v47 controls\n')
    print('Every completed comparison of v47, a second reader and DuckDB contributes '
          'two orders. The observations below use v47 and DuckDB only. Every answer, '
          'digest and timing order is checked before aggregation. The other reader '
          'varies, and can affect subsequent measurements.\n')
    print('Within each direction, rank orders by the median of their one-minute '
          'load readings and split at the midpoint. Repeat '
          'independently with swap-out MiB per second. The upper half gets the extra '
          'order when the count is odd. Break ties by study name. Both halves count '
          'in the [complete scores](distance48.md).\n')
    print('Each row reports the median across orders of their per-order medians, '
          'including the median paired speedup per order. Only the last column '
          'counts individual passes. Peak and swapped MiB show the median over orders '
          'of the highest sampled load and total page volume, respectively. Host '
          'counters include all applications, guest startup, warmup and measurement. '
          'Guest reads are cgroup block reads during timed calls. The engines can '
          'themselves affect these quantities. A difference cannot establish causation.\n')
    for panel in (EXPANDED, ALTERNATE):
        rows = []
        for tag, passes in sorted(sets[len(panel)].items()):
            n = len(passes)//2
            assert n % 6 == 0 and len(passes) == 2*n
            for side, portion in zip('ab', (passes[:n], passes[n:]), strict=True):
                rows.append(context(tag,side,portion))
        print(f'## {len(panel)} queries\n')
        print('| Orders | Count | Load | Peak | MiB/s out | Swapped MiB | v47 ms | DuckDB ms | v47 read MiB | DuckDB read MiB | Paired | At 2× |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
        show(rows,'All')
        for field in FIELDS:
            low, high = split(rows, field)
            show(low, f'Lower {field}')
            show(high, f'Higher {field}')
        for r in rows:
            prefix = f"{r['tag']}-{r['side']}"
            show([r],f'[{prefix}]({prefix}-load.csv)')
        print()
    print('[Analysis](../../vm/order_pressure.py) · [Checks](../../../tests/check_order_pressure.py)')


if __name__ == '__main__':
    assert __debug__
    render(controls())
