"""Reconstruct timing and memory figures from the two raw logs."""
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
import csv
from statistics import median, geometric_mean
import sys

from_root=Path('benchmarks/results/goal')


def check(tag):
    assert __debug__
    lines=(from_root/(tag+'.md')).read_text().splitlines()
    workload,*keys=(from_root/(tag+'-protocol.txt')).read_text().split()
    assert len(keys)==len(set(keys))==dict(other=14,pilot=5,expanded=18)[workload]
    readers_file=from_root/(tag+'-readers.txt')
    engines=(readers_file.read_text().split() if readers_file.exists() else
             'duck v47 channel-fresh channel-keys channel-free channel-hard'.split())
    assert len(set(engines))==len(engines)==6 and engines[:2]==['duck','v47']
    all_rows=defaultdict(dict)
    for direction in ('a','b'):
        data=from_root/(tag+'-'+direction+'.csv')
        with data.open() as file:
            order=defaultdict(list)
            for row in csv.DictReader(file):
                block,position,p=map(int,(row['block'],row['seat'],row['pass']))
                who=row['engine']
                assert 0<=block<6 and p in (1,2)
                item=direction,block,p,who
                case=row['case']
                assert case not in all_rows[item]
                assert int(row['us'])>0 and int(row['stop_us'])>=0
                assert (int(row['stop_us'])>0)==(p==2 and who.startswith('channel-') and
                                                   case==keys[-1 if direction=='a' else 0])
                if not all_rows[item] and p==1:
                    assert len(order[block])==position
                    order[block].append(who)
                assert order[block][position]==who
                all_rows[item][case]=row
        assert all(sorted(r)==sorted(engines) for r in [*order.values(),*zip(*order.values())])
        assert Counter((a,b) for row in order.values() for a,b in zip(row,row[1:]))==Counter(permutations(engines,2))
    assert len(all_rows)==6*6*2*2
    totals={}
    def us(row):
        return int(row['us'])+int(row['stop_us'])
    for i,records in all_rows.items():
        assert list(records)==(keys if i[0]=='a' else keys[::-1])
        totals[i]=sum(map(us,records.values()))
    for label in ('A','B','Both'):
        rounds=sorted({i[:3] for i in totals if label=='Both' or label.lower()==i[0]})
        def sample(e,k):
            return [us(all_rows[*i,e][k]) for i in rounds]
        def total(e):
            return sum(median(sample(e,k)) for k in keys)/1000
        for engine in engines[1:]:
            duck=total('duck')
            zero=total(engine)
            geo=geometric_mean(median(a/b for a,b in zip(sample('duck',k),sample(engine,k))) for k in keys)
            passes=[totals[*i,'duck']/totals[*i,engine] for i in rounds]
            session=[(sum(totals[d,b,p,engines[2]] for p in (1,2)),
                      sum(totals[d,b,p,engine] for p in (1,2))) for d,b,p in rounds if p==1]
            nums=[label,engine,f'{geo:.3f}×',f'{duck/zero:.3f}×',f'{zero:.2f}',f'{duck:.2f}',
                  f'{zero-duck/2:+.2f}',f'{median(passes):.3f}×',f'{sum(r>=2 for r in passes)}/{len(passes)}',
                  f'{median(a/b for a,b in session):.3f}×',f'{median(a-b for a,b in session)/1000:+.2f}',
                  f'{sum(a>b for a,b in session)}/{len(session)}']
            match=next(line for line in lines if line.startswith(f'| {label} | {engine} |'))
            cells=match.strip('| ').split(' | ')
            assert cells==nums,(cells,nums)
    for engine in engines:
        for repeat in (1,2):
            prefix=f'| {engine} | {repeat} |'
            data=[d for i,d in all_rows.items() if i[2:]==(repeat,engine)]
            assert len(data)==12
            def middle(col):
                return median(sum(int(r[col]) for r in trial.values()) for trial in data)
            rss=median(max(int(r['rss_kib']) for r in trial.values()) for trial in data)/1024
            target=next(l for l in lines if l.startswith(prefix)).strip('| ').split(' | ')
            pass_ids=[i for i in totals if i[2:]==(repeat,engine)]
            assert target[2:4]==[f'{median(totals[i] for i in pass_ids)/1000:.2f}',
                                 f'{median(totals[*i[:3],"duck"]/totals[i] for i in pass_ids):.3f}×']
            assert target[4:]==[f'{middle("cpu_us")/1000:.1f}',f'{middle("kernel_us")/1000:.1f}',
                                 f'{middle("read_bytes")/2**20:.1f}',f'{middle("faults"):,.0f}',
                                 '—' if engine=='v47' else f'{rss:.1f}',
                                 f'{middle("stop_us")/1000:.2f}' if middle('stop_us') else '—']
    if readers_file.exists():
        last=engines[-1]
        for reference in engines[2:-1]:
            for direction in ('A','B','BOTH'):
                blocks=[(d,b) for d in ('ab' if direction=='BOTH' else direction.lower()) for b in range(6)]
                def sum_pair(d,b,e,col=None):
                    return sum((int(r[col]) if col else us(r)) for p in (1,2)
                               for r in all_rows[d,b,p,e].values())
                a=[sum_pair(d,b,reference) for d,b in blocks]
                b=[sum_pair(d,b,last) for d,b in blocks]
                stats=[x/y for x,y in zip(a,b,strict=True)]
                rem=[median(x for j,x in enumerate(stats) if i!=j) for i in range(len(stats))]
                def delta(field):
                    return median(sum_pair(d,b,last,field)-sum_pair(d,b,reference,field) for d,b in blocks)
                expected=[reference,direction,f'{median(stats):.3f}×',f'{min(rem):.3f}–{max(rem):.3f}×',
                          f'{sum(t>1 for t in stats)}/{len(stats)}',
                          f'{median(x-y for x,y in zip(a,b))/1000:+.2f}',
                          f'{delta("child_minor"):+,.0f}',f'{delta("child_major"):+,.0f}',
                          f'{delta("read_bytes")/2**20:+,.1f}']
                label='| '+reference+' | '+direction+' |'
                actual,=[v.strip('| ').split(' | ') for v in lines if v.startswith(label)]
                assert actual==expected,(actual,expected)
    print(f'{len(keys)*144} replies, 144 full passes, 72 two-pass totals and resource columns verified')


if __name__=='__main__':
    check(sys.argv[1])
