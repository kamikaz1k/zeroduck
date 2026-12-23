"""Check both immediate repeats and the engine order against the sealed records."""
from collections import Counter
import csv
from statistics import median
import subprocess
import sys

from adjacent_reads import EXPANDED,TRACES,VM
from hint_effect import sets
from reach_report import collect


def runs(tag):
    reader,n,kind,*keys=(TRACES/f'{tag}-protocol.txt').read_text().split()
    assert kind=='each-query-twice' and keys==list(EXPANDED)
    subprocess.run([sys.executable,VM/'adjacent_reads.py',tag,reader,'--rounds',n,'--audit'],
                   check=True,stdout=subprocess.DEVNULL)
    names={'table':'v47','duck':'DuckDB',reader:'Trial'}
    n=int(n)
    result=[]
    for side,order in [('a',keys),('b',keys[::-1])]:
        with (TRACES/f'{tag}-{side}-stats.csv').open() as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==(n+1)*3*36
        previous=None
        for i in range((n+1)*3):
            r,pos=divmod(i,3)
            block=rows[36*i:36*(i+1)]
            who=names[block[0]['engine']]
            assert all((int(x['round']),int(x['position']),names[x['engine']])==(r,pos,who)
                       for x in block)
            assert [x['case'] for x in block]==[k for k in order for _ in range(2)]
            if r:
                both={}
                for ix,x in enumerate(block):
                    both[x['case'],ix%2]=tuple(int(x[f]) for f in ('us','cpu_us','read_bytes','major'))
                assert len(both)==36 and who!=previous
                result.append((side,r,pos,who,previous,both))
            previous=who
    for side in 'ab':
        for start in range(1,n+1,6):
            calls=[p for p in result if p[0]==side and start<=p[1]<start+6]
            assert len(calls)==18
            assert sorted(Counter(p[3:5] for p in calls).values())==[3]*6
            assert sorted(Counter(p[2:4] for p in calls).values())==[2]*9
    return reader,result


def summary(records,keys):
    assert records and keys
    def halves(measure,divisor):
        return [[sum(p[-1][k,i][measure] for k in keys)/divisor for p in records] for i in (0,1)]
    wall,cpu,io,major=[halves(i,d) for i,d in enumerate([1000,1000,2**20,1])]
    gain=median(a/b for a,b in zip(*wall,strict=True))
    wins=sum(a>b for a,b in zip(*wall,strict=True))
    pair=lambda values:' / '.join(f'{median(v):,.1f}' for v in values)
    return (f'{pair(wall)} | {gain:.3f}× | {wins}/{len(records)} | {pair(cpu)} | '
            f'{pair(io)} | {pair(major)}')


def report(tags):
    assert tags and len(tags)==len(set(tags))
    groups=sets(collect('paths48',True))
    print('# Immediate repeats, engine order and guest reads\n')
    print('The first subtotal includes the first execution of every query in one pass. '
          'The second includes its 18 immediate repeats. Each pair of columns gives '
          'separate medians of those subtotals. Speedup uses the median of first divided '
          'by repeat within each pass. Every trial and control rotated through all three '
          'positions and both possible predecessors equally often. Guest counters include '
          'other work in the guest and cannot distinguish a host cache hit from a disk read. '
          'These diagnostics leave the complete pass scores unchanged.\n')
    for tag in tags:
        reader,observations=runs(tag)
        print(f'## [{reader}]({tag}.md)\n')
        print('The previous engine ran the entire preceding 36-call pass, including '
              'the last warmup before the first timed pass. The prior engine and position '
              'subsets overlap. The operation breakdown uses the '
              '[combined trial’s paths](paths48.md) for both studies.\n')
        print('| Subset | Reader | Wall ms | First / repeat | Repeat faster | CPU ms | Read MiB | Major faults |')
        print('|---|---|---:|---:|---:|---:|---:|---:|')
        for who in ('v47','Trial','DuckDB'):
            rows=[p for p in observations if p[3]==who]
            for label,subset in [('All',rows),
                                 *(('After '+prev,[p for p in rows if p[4]==prev])
                                   for prev in ('v47','Trial','DuckDB') if prev!=who),
                                 *((f'Position {j+1}',[p for p in rows if p[2]==j]) for j in range(3))]:
                print(f'| {label} | {who} | {summary(subset,groups["All"])} |')
        print('\n### By operation and input\n')
        print('| Queries | Reader | Wall ms | First / repeat | Repeat faster | CPU ms | Read MiB | Major faults |')
        print('|---|---|---:|---:|---:|---:|---:|---:|')
        for title,subset in [('Changed',groups['Changed']),('Unchanged',groups['Untouched']),
                             *((name,[k]) for k,name in EXPANDED.items())]:
            for who in ('v47','Trial','DuckDB'):
                rows=[p for p in observations if p[3]==who]
                print(f'| {title} | {who} | {summary(rows,subset)} |')
        print()
    print('[Calculations](../../vm/repeat_effects.py) · [Independent totals](../../../tests/check_adjacent_reads.py)')


if __name__=='__main__':
    report(sys.argv[1:])
