"""Measure the same candidate across independent, balanced complete lists."""
from argparse import ArgumentParser
from statistics import median

from control_distance import score
from matched_effects import verified
from paired_lists import LABELS, ORDERS


def compare(reader, keys, calls):
    ratios=[]
    wall=[]
    samples=[[],[]]
    for p in calls:
        z,d,t=[sum(p[e,k][0] for k in keys) for e in ('table','duck',reader)]
        ratios.append(z/t)
        wall.append((z-t)/1000)
        for batch,name in zip(samples,('table',reader),strict=True):
            batch.append({k:(p[name,k][0],p['duck',k][0]) for k in keys})
    base,other=[score(s,keys) for s in samples]
    assert base['n']==other['n']==len(calls) and base['d']==other['d']
    return base,other,median(ratios),median(wall),sum(v>1 for v in ratios)


def collect(tags):
    runs={}
    all_calls=[]
    batches=[]
    assert len(set(tags))==len(tags)>=2
    for tag in tags:
        candidate,qs,rows=verified(tag)
        if not runs:
            reader=candidate
            keys=qs
        assert keys==qs and reader==candidate and len(rows)%12==0
        n=len(rows)//2
        for side,part in (('a',rows[:n]),('b',rows[n:])):
            runs[tag,side]=part
            all_calls.extend(part)
            for i in range(0,n,6):
                group=part[i:i+6]
                assert len(group)==6 and len(set(ORDERS[side]))==6
                batches.append(group)
    return reader,keys,runs,all_calls,batches


def report(tags):
    reader,keys,runs,all_calls,batches=collect(tags)
    print(f'# {reader} · {len(keys)} queries across {len(tags)} complete comparisons\n')
    print('Each row compares the same two readers and DuckDB 2.0.1 on the same set of '
          'queries. All matched v47 results below are from those comparisons alone. '
          'Each direction contains an equal number of every engine order. The pooled '
          'row gives equal weight to each measured pass. A positive gap means time '
          'still to save, using sums of independent query medians.\n')
    print('| Runs | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut at median |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    def show(label,rows):
        base,trial,*_=compare(reader,keys,rows)
        for name,d in (('v47',base),(reader,trial)):
            print(f"| {label} | {name} | {d['g']:.3f}× | {d['s']:.3f}× | {d['z']:,.2f} | "
                  f"{d['d']:,.2f} | {d['gap']:+.2f} | {d['r']:.3f}× | {d['hit']}/{d['n']} | {d['need']:.1%} |")
    show('Pooled',all_calls)
    for (tag,side),rows in runs.items():
        show(f'[{tag} {side.upper()}]({tag}.md)',rows)
    print('\n## Sensitivity to a six-pass rotation\n')
    print(f'Omit each of the {len(batches)} full six-order rotations once. Below are '
          'the smallest and largest remaining scores. This checks whether a single '
          'rotation determines the conclusion. The range is not a confidence interval. '
          'Every measured pass is retained above.\n')
    print('| Reader | Summed | Median pass |')
    print('|---|---:|---:|')
    samples=[]
    for index in range(len(batches)):
        chosen=[p for j,b in enumerate(batches) if j!=index for p in b]
        samples.append(compare(reader,keys,chosen))
    def span(values):
        return f'{min(values):.3f}–{max(values):.3f}×'
    for i,name in enumerate(('v47',reader)):
        print(f"| {name} | {span([d[i]['s'] for d in samples])} | {span([d[i]['r'] for d in samples])} |")
    print('\n## Paired speedup over v47\n')
    print('Each win counts a faster measured time in the same round. Direction wins '
          'use the median ratio per study and direction. Saved time is a median '
          'of paired differences. Positive residuals in the last column are above half '
          'the DuckDB median. The per-query residuals add to the pooled summed gap '
          'before rounding.\n')
    print('| Query | Directions won | Speedup range | Median | Saved ms | Wins | vs DuckDB | Gap ms |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    def row(label,subset):
        _,trial,ratio,saved,wins=compare(reader,subset,all_calls)
        directions=[compare(reader,subset,part)[2] for part in runs.values()]
        return trial['gap'],(f"| {label} | {sum(r>1 for r in directions)}/{len(directions)} | "
                f"{span(directions)} | {ratio:.3f}× | {saved:+.2f} | {wins}/{len(all_calls)} | "
                f"{trial['r']:.3f}× | {trial['gap']:+.2f} |")
    total,line=row('All queries',keys)
    print(line)
    entries=[row(LABELS[k],[k]) for k in keys]
    assert abs(sum(t[0] for t in entries)-total)<1e-6
    for _,entry in sorted(entries,reverse=True):
        print(entry)
    print('\n[Audit and calculation](../../vm/repeated_lists.py)')


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('tags',nargs='+')
    report(parser.parse_args().tags)
