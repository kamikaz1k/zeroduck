"""Aggregate repeated changing-request experiments, preserving both query orders."""
from statistics import median, geometric_mean

from session_changes import TRACES, measurements

NAMES = {'v47':'v47 CLI','idle':'Reuse','next':'Reuse + grouping'}


def campaigns():
    studies={'expanded':{},'other':{}}
    for path in sorted(TRACES.glob('*-readers.txt')):
        tag=path.name.removesuffix('-readers.txt')
        if not (TRACES/f'{tag}-evidence.sha256').is_file():
            continue
        panel,*keys=(TRACES/f'{tag}-protocol.txt').read_text().split()
        readers=path.read_text().split()
        if panel not in studies or 'channel-idle' not in readers:
            continue
        assert readers[:2]==['duck','v47'] and len(set(readers))==6
        engines=[s.removeprefix('channel-') for s in readers[2:]]
        checked,rows=measurements(tag,panel,engines)
        assert keys==checked and len(rows)==24
        studies[panel][tag]=rows
    return studies


def measure(rows,keys,reader):
    def call(r,who,k):
        elapsed,stop,*_=r[who,k]
        return elapsed+stop
    def total(r,who):
        return sum(call(r,who,k) for k in keys)
    def sums(who):
        return sum(median(call(r,who,k) for r in rows) for k in keys)/1000
    def sessions(t):
        return [i+j for i,j in zip(t[0::2],t[1::2],strict=True)]
    z,d,c=[list(total(r,e) for r in rows) for e in (reader,'duck','v47')]
    assert len(z)%12==0 and min(z+d+c)>0
    pairs=list(zip(sessions(z),sessions(d),sessions(c),strict=True))
    ratios=[y/x for x,y in zip(z,d,strict=True)]
    g=geometric_mean(median(call(r,'duck',k)/call(r,reader,k) for r in rows) for k in keys)
    times,duck=sums(reader),sums('duck')
    return dict(n=len(z),g=g,s=duck/times,z=times,d=duck,med=median(ratios),
                hits=sum(i>=2 for i in ratios),sessions=median(y/x for x,y,_ in pairs),
                meets=sum(y>=2*x for x,y,_ in pairs),vs=median(a/x for x,_,a in pairs),
                wins=sum(a>x for x,_,a in pairs),
                peak=max(r[reader,k][2] for r in rows for k in keys)/1024)


def summarize(studies,keys,readers):
    assert len(studies)>=2
    def pooled(skip=''):
        return [r for k,rows in studies.items() if k!=skip for r in rows]
    def row(label,e,v):
        vs=f"{v['vs']:.3f}×" if e!='v47' else '—'
        peak=f"{v['peak']:.1f}" if e!='v47' else 'Exited'
        wins=f"{v['wins']}/{v['n']//2}" if e!='v47' else '—'
        print(f"| {label} | {NAMES[e]} | {v['g']:.3f}× | {v['s']:.3f}× | {v['z']:.2f} | "
              f"{v['d']:.2f} | {v['med']:.3f}× | {v['hits']}/{v['n']} | {v['sessions']:.3f}× | "
              f"{v['meets']}/{v['n']//2} | {vs} | {wins} | {peak} |")
    print('| Study | Reader | Geometric | Summed | Reader ms | DuckDB ms | Median pass | Passes at 2× | Session | Sessions at 2× | vs CLI | Wins | Peak MiB |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for label,trial in [('All',pooled()),
                        ('Forward',[r for rows in studies.values() for r in rows[:12]]),
                        ('Reverse',[r for rows in studies.values() for r in rows[12:]]),
                        *((f'[{tag}]({tag}.md)',rows) for tag,rows in studies.items())]:
        for e in readers:
            row(label,e,measure(trial,keys,e))
    print('\n| Readers | Summed without one study | Median pass without one study |')
    print('|---|---:|---:|')
    for e in readers:
        scores=[measure(pooled(tag),keys,e) for tag in studies]
        def span(key):
            vals=[v[key] for v in scores]
            return f'{min(vals):.3f}–{max(vals):.3f}×'
        print(f"| {NAMES[e]} | {span('s')} | {span('med')} |")
    print()


def report(studies):
    print('# Keeping records across changing queries\n')
    print('The CLI runs each query in its own process. Reuse keeps record pages between '
          'queries and excludes them from unrelated child processes. Grouping adds direct '
          'offsets, compact reducer slots and prefetch. Each reader uses the same inputs '
          'as DuckDB in its own study. The CLI is v47 in every study. Other trial readers '
          'vary and may affect guest memory. All studies, including the original high-load '
          'run and its repeat, contribute equally within each comparison.\n')
    print('Every session includes two passes, with launch and stop charged to the reader. '
          'DuckDB stays open across sessions. Median pass pairs individual list totals. '
          'Session pairs two consecutive lists. Wins count sessions faster than the CLI. '
          'Summed uses independent query medians from all included passes. Peak is maximum '
          'resident MiB after a reply. Omitting one study at a time shows sensitivity, '
          'with no omissions from the totals. Two-process steady-state runs are separate.\n')
    for panel,sets in studies.items():
        keys=list(dict.fromkeys(k for e,k in next(iter(sets.values()))[0] if e=='duck'))
        assert len(keys)=={'expanded':18,'other':14}[panel]
        common={t:rows for t,rows in sets.items() if ('next',keys[0]) in rows[0]}
        print(f'## {len(keys)} queries\n')
        print('### Same studies with both session readers\n')
        summarize(common,keys,['v47','idle','next'])
        print('### Every study with reuse alone, including the common studies\n')
        summarize(sets,keys,['v47','idle'])
    print('[Calculations](../../vm/session_pool.py) · [Checks](../../../tests/check_session_pool.py)')


if __name__=='__main__':
    assert __debug__
    report(campaigns())
