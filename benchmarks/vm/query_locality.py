"""Contrast repeated queries with full sweeps, keeping each original result intact."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from statistics import median

from goal_io import usage
from goal_report import load
from matched_effects import verified
from paired_lists import EXPANDED, REFERENCE, TRACES, V47, DUCK, TIMER
from trial_orders import run, plans, VM


def repeated(tag):
    row = plans(VM/'trials48.tsv')[tag]
    assert row['baseline']=='v47' and row['storage']=='local' and row['crossover']=='1'
    assert row['cases'].split()==list(EXPANDED)
    with redirect_stdout(None):
        run(row,TRACES,audit=True)
    output = []
    _, expected, _ = load(REFERENCE,'table',True)
    for side in 'ab':
        path = TRACES/f'{tag}-{side}.csv'
        _, signs, sig = load(path,'control-copy')
        assert sig==(V47,DUCK,V47,TIMER)
        assert signs==expected
        part=[{} for _ in range(int(row['rounds']))]
        for r in usage(path):
            if r['engine'] not in ('table','duck','control-copy'):
                continue
            p = part[int(r['round'])-1]
            k = r['engine'],r['case']
            assert k not in p
            p[k]=[int(r[t]) for t in ('us','cpu_us','read_bytes')]
        assert all(len(p)==3*len(EXPANDED) for p in part)
        output+=part
    return output


def stats(passes, reader, key):
    entries = [p[reader,key] for p in passes]
    wall,cpu,io = zip(*entries, strict=True)
    return dict(ms=median(wall)/1000, cpu=median(cpu)/1000, mb=median(io)/1048576,
                cores=median(c/t for c,t in zip(cpu,wall,strict=True)),
                active=sum(x>0 for x in io), n=len(io))


def combine(batch):
    rows = {}
    for k in EXPANDED:
        z = stats(batch,'table',k)
        d = stats(batch,'duck',k)
        rows[k] = z,d,z['ms']-d['ms']/2
    return rows


def report(tag, studies):
    assert studies and len(set(studies))==len(studies)
    original = repeated(tag)
    series = {tag:original}
    lists = []
    for name in studies:
        reader,keys,records=verified(name)
        assert keys==list(EXPANDED) and name not in series
        assert len(records)%12==0
        lists.extend(records)
        series[name]=records
    a,b=combine(original),combine(lists)
    def difference(k):
        return b[k][2]-a[k][2]
    print('# Repeating a query and running the whole list\n')
    print(f'Compare the installed v47 and DuckDB on the same 18 queries, with the same '
          f'result checks and eight guest CPUs. The first study repeats one case at a time '
          f'for {len(original)} rounds, with five engines in rotation. The others run each '
          f'case once in a complete pass before changing engines. The latter contribute '
          f'{len(lists)} rounds with three engines in rotation. Only one v47 and one DuckDB '
          'observation from each round enter the totals. Warmups are excluded.\n')
    print('The comparisons ran at different times. Engine rotation, intervening data, guest '
          'cache contents and host activity can all change the result. A disk read is a '
          'positive guest read delta during a call. A zero does not establish cache residency '
          'on the host. CPU includes other work in the guest. All calls are retained.\n')
    print('| Study | Rounds | v47 ms | DuckDB ms | Summed | Gap ms | v47 reads | DuckDB reads |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for name,calls in [*series.items(),('All complete lists',lists)]:
        rows=combine(calls)
        z,d=[sum(q[i]['ms'] for q in rows.values()) for i in (0,1)]
        hits=[sum(q[i]['active'] for q in rows.values()) for i in (0,1)]
        total=len(EXPANDED)*len(calls)
        assert abs(z-d/2-sum(q[2] for q in rows.values()))<1e-6
        label=name if name not in series else f'[{name}]({name}{"-summary" if name==tag else ""}.md)'
        print(f'| {label} | {len(calls)} | {z:,.2f} | {d:,.2f} | {d/z:.3f}× | {z-d/2:+,.2f} | '
              f'{hits[0]}/{total} | {hits[1]}/{total} |')
    print('\n## Change in the time needed to reach 2×\n')
    print('Gap is the median v47 time minus half the median DuckDB time. A positive change '
          'means the target is harder in full lists. Changes add up to the difference between '
          'the pooled full-list gap and the repeated query gap, before rounding.\n')
    print('| Query | Repeat v47 | List v47 | Repeat DuckDB | List DuckDB | Repeat gap | List gap | Change ms |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for k in sorted(EXPANDED,key=difference,reverse=True):
        print(f"| {EXPANDED[k]} | {a[k][0]['ms']:,.2f} | {b[k][0]['ms']:,.2f} | "
              f"{a[k][1]['ms']:,.2f} | {b[k][1]['ms']:,.2f} | {a[k][2]:+.2f} | "
              f"{b[k][2]:+.2f} | {difference(k):+.2f} |")
    for i,engine in enumerate(('v47','DuckDB')):
        print(f'\n## {engine} guest activity\n')
        print('Medians of each counter separately. Effective cores divide guest CPU time by '
              'wall time for each call before taking the median.\n')
        print('| Query | Repeat reads | List reads | Repeat MiB | List MiB | Repeat CPU ms | List CPU ms | Repeat cores | List cores |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
        for k in sorted(EXPANDED,key=lambda k:b[k][i]['ms']-a[k][i]['ms'],reverse=True):
            x,y=a[k][i],b[k][i]
            print(f"| {EXPANDED[k]} | {x['active']}/{x['n']} | {y['active']}/{y['n']} | "
                  f"{x['mb']:.2f} | {y['mb']:.2f} | {x['cpu']:.1f} | {y['cpu']:.1f} | "
                  f"{x['cores']:.2f} | {y['cores']:.2f} |")
    print('\n[Analysis](../../vm/query_locality.py) · [Per-query target gaps](distance48.md)')


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('repeat')
    parser.add_argument('lists',nargs='+')
    args=parser.parse_args()
    report(args.repeat,args.lists)
