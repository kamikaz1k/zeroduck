"""Diagnose seat effects on complete passes without adjusting any times."""
from argparse import ArgumentParser
from statistics import median

from hint_effect import sets
from matched_effects import verified
from paired_lists import EXPANDED, ORDERS
from reach_report import collect


def positions(rows):
    n=len(rows)//2
    assert len(rows)==2*n and n>0 and n%6==0
    order=(ORDERS['a']*(n//6)+ORDERS['b']*(n//6))
    parts={'Trial first':[],'v47 first':[]}
    for pos,entry in zip(order,rows,strict=True):
        first=pos.index('2')<pos.index('0')
        parts['Trial first' if first else 'v47 first'].append(entry)
    assert all(len(v)==n for v in parts.values())
    return {**parts,'All':rows}


def stats(reader,keys,rows):
    def values(i):
        return [[sum(r[engine,key][i] for key in keys)
                 for r in rows] for engine in ('table',reader,'duck')]
    a,b,d=values(0)
    x,y,_=values(1)
    u,v,_=values(2)
    def ratio(start,end):
        if min(end)<=0:
            return None
        return median(i/j for i,j in zip(start,end,strict=True))
    assert min(a)>0 and min(b)>0 and min(d)>0
    return (ratio(a,b),ratio(x,y),median(u)/2**20,median(v)/2**20,
            ratio(d,a),ratio(d,b),sum(i>j for i,j in zip(a,b)),
            sum(i<=k/2 for i,k in zip(a,d)),sum(i<=k/2 for i,k in zip(b,d)))


def report(tags):
    groups=sets(collect('paths48',True))
    print('# Which reader ran first?\n')
    print('Each direction contains the same number of every ordering. First here '
          'means the earlier of the two ZeroLang readers. DuckDB can run before, '
          'between or after them. The comparison includes all complete 18-query '
          'passes. It makes no corrections for their order or conditions.\n')
    print('Each time ratio is a median of paired total times for the indicated '
          'queries. CPU and guest reads include other work inside the guest. '
          'Reads are medians in MiB for v47 and the trial. Wins count passes '
          'where the trial was faster than v47. Goal counts show how often each '
          'reader took at most half the DuckDB time.\n')
    print('The six changed queries reached one or more of the three operations '
          'in [separate diagnostics](paths48.md). The other twelve reached none. '
          'Use these same subsets on the identical copies and on the two-change '
          'trial. They describe exposure in the three-change reader only. '
          'Small subsets and order differences are descriptive.\n')
    for tag in tags:
        reader,keys,passes=verified(tag)
        assert keys==list(EXPANDED) and reader in {'control-copy','direct-index','direct-index-next','direct-index-quiet'}
        print(f'## [{reader}]({tag}.md) · {tag}\n')
        print('| Queries | Position | v47 / trial | CPU v47 / trial | Reads | v47 vs DuckDB | Trial vs DuckDB | Wins | Goal v47 → trial |')
        print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
        for label in ('All','Changed','Untouched'):
            for position,rows in positions(passes).items():
                wall,cpu,u,v,a,b,wins,old,new=stats(reader,groups[label],rows)
                r='—' if cpu is None else f'{cpu:.3f}×'
                print(f'| {label} | {position} | {wall:.3f}× | {r} | {u:.1f} / {v:.1f} | '
                      f'{a:.3f}× | {b:.3f}× | {wins}/{len(rows)} | {old} → {new} |')
        print()


if __name__=='__main__':
    assert __debug__
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tags',nargs='+')
    args=parser.parse_args()
    assert len(set(args.tags))==len(args.tags)
    report(args.tags)
