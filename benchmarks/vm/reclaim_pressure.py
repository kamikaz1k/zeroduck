"""Compare guest paging between matched changing-query sessions, including shutdown."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys

from reclaim import ALTERNATE, ENGINES, EXPANDED, TRACES, rotation

FIELDS=('us','cpu_us','kernel_us','read_bytes','faults','major')
SCALES=(1000,1000,1000,2**20,1,1)


def load_pairs(tag, labels):
    all_paths=set()
    for signature in ('-evidence.sha256','-drivers.sha256'):
        for line in (TRACES/(tag+signature)).read_text().splitlines():
            digest,p=line.split()
            path=Path(p)
            assert sha256(path.read_bytes()).hexdigest()==digest,path
            all_paths.add(path)
    result={}
    for side in 'ab':
        path=TRACES/f'{tag}-{side}.csv'
        assert path in all_paths and path.with_suffix('.log') in all_paths
        keys=list(labels)[::1 if side=='a' else -1]
        expected=((i,j,engine,lap,key) for i,seq in enumerate(rotation(side))
                  for j,engine in enumerate(seq) for lap in (1,2) for key in keys)
        with path.open() as source:
            for row,position in zip(csv.DictReader(source),expected,strict=True):
                b,j,engine,lap,key=position
                assert (int(row['block']),int(row['seat']),row['engine'],int(row['pass']),row['case'])==position
                assert int(row['stop_us'])>=0 and int(row['us'])>0
                values={k:int(row[k]) for k in FIELDS}
                values['us']+=int(row['stop_us'])
                assert min(values[f] for f in FIELDS[:4])>=0
                if not 0<=values['major']<=values['faults']<10**9:
                    # All the other fields, including the latency, still count.
                    values['faults']=values['major']=None
                assert (side,b,lap,key,engine) not in result
                result[side,b,lap,key,engine]=values
    assert len(result)==2*6*2*len(labels)*6
    return result


def compare(rows,labels,side,lap,keys,ref,exe):
    selected=[(s,b) for s in side for b in range(6)]
    assert set(keys)<=set(labels)
    pairs=[]
    for s,b in selected:
        def values(who):
            raw=[rows[s,b,p,k,who] for p in lap for k in keys]
            return [sum(r[f] for r in raw)/scale if all(r[f] is not None for r in raw) else None
                    for f,scale in zip(FIELDS,SCALES,strict=True)]
        pairs.append((values(ref),values(exe)))
    wins=sum(a[0]>b[0] for a,b in pairs)
    def difference(j):
        numbers=[b[j]-a[j] for a,b in pairs if a[j] is not None and b[j] is not None]
        return median(numbers) if numbers else None
    valid=sum(a[4] is not None and b[4] is not None for a,b in pairs)
    return (f'{wins}/{len(pairs)}',median(a[0]/b[0] for a,b in pairs),
            *(difference(j) for j in range(len(FIELDS))), f'{valid}/{len(pairs)}')


def row(title,stats):
    wins,ratio,elapsed,cpu,kernel,io,faults,major,valid=stats
    fmt=lambda x: '—' if x is None else f'{x:+,.0f}'
    print(f'| {title} | {wins} | {ratio:.3f}× | {elapsed:+,.2f} | {cpu:+,.1f} | {kernel:+,.1f} | '
          f'{io:+,.1f} | {fmt(faults)} | {fmt(major)} | {valid} |')


def table(title,parts,rows,labels):
    print('### '+title+'\n')
    print('| Comparison | Wins | Speedup | Elapsed ms | CPU ms | Kernel ms | Read MiB | Faults | Major | Valid fault pairs |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for desc,ref,exe,side,lap,keys in parts:
        row(desc,compare(rows,labels,side,lap,keys,ref,exe))
    print()


def sensitivity(tag,rows,labels):
    """Every raw timing stays in the headline, with a separate block influence check."""
    print('### Influence of individual blocks\n')
    print('Each block contains two lists per reader. The central speedup uses '
          'all 12 block ratios. The range shows how much the median moves when leaving '
          'out each block in turn, always removing every engine in that block. '
          'B5 is the final reverse block, shown separately for both workloads. '
          'The host readings are whole-direction samples. They cannot attribute '
          'a delay to a specific process.\n')
    for side in 'ab':
        path=TRACES/f'{tag}-{side}-load.csv'
        with path.open() as f:
            loads=[float(r['load_1m']) for r in csv.DictReader(f)]
        print(f'* [{side.upper()} host load]({path.name}) ranged from {min(loads):.1f} to '
              f'{max(loads):.1f} and ended at {loads[-1]:.1f}.')
    print('\n| Comparison | All | Leave one out | Without B5 | B5 alone | B5 reference ms | B5 second ms |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for ref,exe in [('duck','v47'),('v47','channel-fresh'),('channel-fresh','channel-hard'),
                    ('channel-hard','channel-keys'),('channel-hard','channel-free'),
                    ('channel-keys','channel-free')]:
        def total(s,b,e):
            return sum(rows[s,b,p,k,e]['us'] for p in (1,2) for k in labels)
        pairs=[(total(s,b,ref),total(s,b,exe)) for s in 'ab' for b in range(6)]
        ratios=[a/b for a,b in pairs]
        others=[median(ratios[:i]+ratios[i+1:]) for i in range(len(ratios))]
        a,b=pairs[-1]
        print(f'| {ref} → {exe} | {median(ratios):.3f}× | {min(others):.3f}–{max(others):.3f}× | '
              f'{others[-1]:.3f}× | {ratios[-1]:.3f}× | {a/1000:,.2f} | {b/1000:,.2f} |')
    print()


def report(campaigns):
    print('# What changes when the reader keeps memory between queries?\n')
    print('Each comparison pairs two complete lists from the same block. Each reader '
          'has its own session. Times include shutdown after the second list. The '
          'reference appears first. A speedup above 1 means the second reader finished '
          'sooner. Resource differences are second minus first, so negative values '
          'mean less work. Each column uses the median of paired values. Guest cgroup '
          'counters cover every query call and exclude the final shutdown. These '
          'observations can include other guest activity and cannot alone establish '
          'that extra reads were caused by holding memory.\n')
    print('All replies and elapsed times count. Use the fault results here in place of '
          'the unfiltered fault columns in the original reports. A negative delta, '
          'more major faults than total faults or at least a billion faults in one call '
          'invalidates both fault counters for that call. Only those two columns '
          'require complete pairs of counter samples. No counter is replaced with zero.\n')
    for tag,labels in campaigns:
        rows=load_pairs(tag,labels)
        print(f'## [{len(labels)} queries]({tag}.md)\n')
        print('Each direction has six independently started sessions per reader. '
              'The query order and seat pattern both reverse in B.\n')
        for (s,b,p,k,engine),obs in rows.items():
            if obs['faults'] is None:
                print(f'* Missing fault pair for `{engine}`, [{s.upper()} block {b}]({tag}-{s}.csv), '
                      f'pass {p}, {labels[k]}. The time of {obs["us"]/1000:.3f} ms counts.\n')
        parts=[]
        for ref,exe in [('duck','v47'),('v47','channel-fresh'),('channel-fresh','channel-hard'),
                        ('channel-hard','channel-keys'),('channel-hard','channel-free'),
                        ('channel-keys','channel-free')]:
            for s in ('a','b','ab'):
                label=f'{ref} → {exe} · '+(s.upper() if len(s)==1 else 'both')
                parts.append((label,ref,exe,s,(1,2),labels))
        table('Whole sessions',parts,rows,labels)
        sensitivity(tag,rows,labels)
        print('### Guest read volume over two lists\n')
        print('| Reader | Sessions | Median MiB | Range MiB | Median major faults | Valid sessions | Calls with reads | Calls with major faults |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|')
        for e in ENGINES:
            calls=[v for (*_,engine),v in rows.items() if engine==e]
            sums=defaultdict(lambda:[0,0])
            missing=set()
            for (s,b,p,k,engine),v in rows.items():
                if engine==e:
                    sums[s,b][0]+=v['read_bytes']/2**20
                    if v['major'] is None:
                        missing.add((s,b))
                    else:
                        sums[s,b][1]+=v['major']
            assert len(sums)==12 and len(calls)==24*len(labels)
            io=[t[0] for t in sums.values()]
            major=[t[1] for k,t in sums.items() if k not in missing]
            valid=[v['major'] for v in calls if v['major'] is not None]
            fault_text=f'{median(major):,.0f}' if major else '—'
            print(f'| {e} | {len(io)} | {median(io):,.2f} | {min(io):,.1f}–{max(io):,.1f} | '
                  f'{fault_text} | {len(major)}/{len(io)} | {sum(v["read_bytes"]>0 for v in calls)}/{len(calls)} | '
                  f'{sum(x>0 for x in valid)}/{len(valid)} |')
        print()
        for mode in ('channel-keys','channel-free'):
            table(f'Second list only · channel-hard → {mode}',
                  [(label,'channel-hard',mode,'ab',(2,),[key]) for key,label in labels.items()],
                  rows,labels)


if __name__=='__main__':
    assert __debug__
    report([('reclaimOther48',ALTERNATE),('reclaimMain48',EXPANDED)])
