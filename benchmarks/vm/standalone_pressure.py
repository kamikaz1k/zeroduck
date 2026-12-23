"""Recheck two sealed, standalone campaigns. No load-based exclusions."""
from collections import defaultdict
import csv
from statistics import median
from host_memory import parse,files
from other_sweep import collect,KEYS,TRACES,ALTERNATE,READERS
from solo_summary import check_scores,print_result


def system(path):
    with path.open() as f:
        data=list(csv.DictReader(f))
    assert data[0]['point']=='start' and data[-1]['point']=='finish'
    assert all(r['order']==path.stem.removesuffix('-load') for r in data)
    values=[float(r['load_1m']) for r in data]
    (p,a),(q,b)=[parse(file.read_text()) for file in files(path)]
    assert p==q and b['Swapouts']>=a['Swapouts']
    return min(values),max(values),(b['Swapouts']-a['Swapouts'])*p/2**20


def effective(calls,engine):
    def add(r,i):
        return sum(r['parts'][engine][k][i] for k in KEYS)
    cpu=median(add(r,1)/add(r,0) for r in calls)
    reads=median(add(r,2)/2**20 for r in calls)
    return cpu,reads


def describe(tags):
    assert len(tags)==len(set(tags))==2
    groups=defaultdict(list)
    print('# Two standalone series on the other 14 queries\n')
    print('Each reader runs on its own against DuckDB. The first and last '
          'studies in each series use v47. The two middle studies use the '
          'trial with direct offsets, compact reduction and prefetch. '
          'The second series began when the one-minute load had fallen. '
          'Every pass remains in its original series even when load changes. '
          'The host load includes unrelated activity and the VM. No causal '
          'effect can be inferred from these timing differences.\n')
    print('| Series | Study | Reader | Direction | Host load range | Swap out MiB | ZeroLang cores | DuckDB cores | ZeroLang reads MiB | DuckDB reads MiB | Summed | Median pass | At 2× |')
    print('|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for tag in tags:
        studies=collect(tag,audit=True)
        assert len(studies)==4
        for i,(exe,rows) in enumerate(studies,1):
            groups[exe,tag].extend(rows)
            for direction,side in [('Forward','a'),('Reverse','b')]:
                calls=[r for r in rows if r['side']==side]
                assert len(calls)==8
                values=check_scores(calls,KEYS)
                stats=TRACES/f'{tag}-{i}-{side}-load.csv'
                low,high,swap=system(stats)
                z,rz=effective(calls,'table')
                d,rd=effective(calls,'duck')
                print(f"| [{tag}]({tag}.md) | {i} | {exe} | [{direction}]({tag}-{i}-{side}.csv) | "
                      f"[{low:.1f}–{high:.1f}]({stats.name}) | {swap:,.0f} | {z:.2f} | {d:.2f} | "
                      f"{rz:,.1f} | {rd:,.1f} | {values['s']:.3f}× | {values['r']:.3f}× | {values['hit']}/8 |")
    print('\nCores are guest CPU time divided by elapsed time, median over the eight '
          'passes in that direction. Guest reads use the same unit of observation. '
          'The VM cgroup covers all work, including the CLI. Host load is a series '
          'of sampled one-minute averages across ten host CPUs. The swap column '
          'comes from macOS before and after the entire direction.\n')
    print('## Paired observations by reader\n')
    print('| Reader | Series | Geometric | Summed | ZeroLang ms | DuckDB ms | Gap ms | Median pass | At 2× | Median cut |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for exe in READERS:
        pooled=[]
        for tag in tags:
            part=groups[exe,tag]
            assert len(part)==32
            print_result(exe,tag,part,KEYS)
            pooled.extend(part)
        print_result(exe,'Pooled',pooled,KEYS)
    print('\n## Contributions to the summed gap\n')
    print('A positive gap shows how many milliseconds the query exceeds half '
          'its own DuckDB median. The last column counts all eight separate '
          'directions where that gap was positive. A rank based on consistent '
          'misses helps avoid optimizing a single busy interval.\n')
    print('| Reader | Query | First ms | Second ms | Pooled ms | Orders above budget |')
    print('|---|---|---:|---:|---:|---:|')
    for exe in READERS:
        parts=[groups[exe,t] for t in tags]
        orders=[rows[i:i+8] for rows in parts for i in range(0,len(rows),8)]
        pooled=sum(parts,[])
        scores={}
        for k in KEYS:
            def gap(rows):
                return check_scores(rows,[k])['gap']
            scores[k]=[sum(gap(row)>0 for row in orders),gap(pooled),*[gap(row) for row in parts]]
        for i,rows in enumerate([pooled,*parts],1):
            assert abs(sum(t[i] for t in scores.values())-check_scores(rows,KEYS)['gap'])<1e-6
        for k,(hits,p,a,b) in sorted(scores.items(),key=lambda item:item[1][:2],reverse=True):
            print(f'| {exe} | {ALTERNATE[k]} | {a:+.2f} | {b:+.2f} | {p:+.2f} | {hits}/8 |')


if __name__=='__main__':
    describe(('otherSolo48','otherRepeat48'))
