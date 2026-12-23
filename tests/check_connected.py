"""Independent check of the two-process protocol, steady scores and startup costs."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path
import sys
from statistics import median, geometric_mean
from tempfile import TemporaryDirectory
sys.path.insert(0,'benchmarks/vm')
import connected as app


def table(line):
    return line.strip('| ').split(' | ')


def check(tag,folder=app.TRACES,*,extra=False):
    kind='sample-open' if extra else 'connected'
    reader,panel,n,*keys=(folder/f'{tag}-{kind}.txt').read_text().split()
    n=int(n)
    counts=dict(adjacent=14,spaced=14) if extra else dict(pilot=5,expanded=18,other=14)
    assert n%4==0 and n>=4 and len(keys)==counts[panel]
    assert len(set(keys))==len(keys)
    report=(folder/f'{tag}.md').read_text().splitlines()
    totals=defaultdict(dict)
    schedules={}
    samples={}
    for side in 'ab':
        path=folder/f'{tag}-{side}.csv'
        rows=list(csv.DictReader(path.open()))
        assert len(rows)==(n+1)*len(keys)*2
        phases=path.with_suffix('.log').read_text().splitlines()
        if extra:
            assert phases.count('SAMPLE')==1
            phases=phases[:phases.index('SAMPLE')]
        times={(phase,name):int(v) for phase,name,v in map(str.split,phases[3:6]+phases[-2:])}
        position=0
        pairs=[]
        for r in range(n+1):
            seats=[]
            for seat in range(2):
                group=rows[position:position+len(keys)]
                position+=len(keys)
                assert [t['case'] for t in group]==(keys if side=='a' else keys[::-1])
                assert all((int(row['round']),int(row['seat']))==(r,seat) for row in group)
                who,={t['engine'] for t in group}
                seats.append(who)
                totals[side,r][who]=sum(int(t['us']) for t in group)
                for t in group:
                    samples[side,r,who,t['case']]=int(t['us'])
            assert sorted(seats)==sorted([reader,'duck'])
            pairs.append(tuple(seats))
        schedules[side]=pairs
        assert set(Counter(pairs[1:]).values())=={n//2}
        counts=Counter((left[1],right[0]) for left,right in zip(pairs,pairs[1:]))
        assert counts==Counter({p:n//4 for p in product((reader,'duck'),repeat=2)})
        for who in (reader,'duck'):
            row,=[table(s) for s in report if s.startswith(f'| {side} | {who} |')]
            assert len(row)==10
            assert row[2:6]==[f'{v/1000:.2f}' for v in (times['open',who],times['threads','8'] if who=='duck' else 0,
                                                        totals[side,0][who],times['close',who])]
            steady=[t for t in rows if int(t['round'])]
            peak=max(int(t['duck_rss_kib' if who=='duck' else 'reader_rss_kib']) for t in steady)
            assert row[6]==f'{peak/1024:.2f}'
            for field,column,scale in (('cpu_us',7,1000),('kernel_us',8,1000),('read_bytes',9,2**20)):
                values=[sum(int(t[field]) for t in steady if t['engine']==who and int(t['round'])==i)
                        for i in range(1,n+1)]
                assert row[column]==f'{median(values)/scale:.2f}'
    assert schedules['a']==[pair[::-1] for pair in schedules['b']]
    combined=[pair for pair in totals if pair[1]]
    for title in ('Both','a','b',reader+' first','duck first'):
        positions=[(side,i) for side,i in combined if
                   title in ('Both',side,schedules[side][i][0]+' first')]
        assert len(positions)==(2*n if title=='Both' else n)
        def durations(who):
            return sum(median(samples[s,r,who,key] for s,r in positions) for key in keys)/1000
        z,d=durations(reader),durations('duck')
        ratios=[totals[p]['duck']/totals[p][reader] for p in positions]
        geo=geometric_mean(median(samples[s,r,'duck',k]/samples[s,r,reader,k] for s,r in positions)
                           for k in keys)
        row,=[table(s) for s in report if s.startswith(f'| {title} | {len(positions)} |')]
        assert row==[title,str(len(positions)),f'{geo:.3f}×',f'{d/z:.3f}×',f'{z:.2f}',f'{d:.2f}',
                     f'{z-d/2:+.2f}',f'{median(ratios):.3f}×',f'{sum(x>=2 for x in ratios)}/{len(positions)}',
                     f'{max(0,1-median(ratios)/2):.1%}']
    labels=app.EXPANDED if panel=='expanded' else app.ALTERNATE
    for key in keys:
        title=labels[key]
        row,=[table(s) for s in report if s.startswith(f'| {title} |')]
        z,d=[median(samples[s,i,e,key] for s,i in combined)/1000 for e in (reader,'duck')]
        paired=[samples[s,i,'duck',key]/samples[s,i,reader,key] for s,i in combined]
        assert row==[title,f'{z:.2f}',f'{d:.2f}',f'{median(paired):.3f}×',f'{z-d/2:+.2f}',
                     f'{sum(x>=2 for x in paired)}/{2*n}']
    print(f'{tag} · {len(keys)*4*(n+1):,} replies including warmup, both seats, resources and timing confirmed')


def selftest():
    tag='local'
    reader='channel-fresh'
    keys=list(app.PILOT)
    oracle={key:sha256(key.encode()).hexdigest() for key in keys}
    labels={key:app.ALTERNATE[key] for key in keys}
    with TemporaryDirectory() as folder:
        root=Path(folder)
        trials={}
        spans={}
        (root/f'{tag}-connected.txt').write_text(f"{reader} pilot 4 "+' '.join(keys)+'\n')
        for side in 'ab':
            order=keys[::1 if side=='a' else -1]
            path=root/f'{tag}-{side}.csv'
            plan=app.rotation(reader,side,4)
            trace=path.with_name(path.stem+'-load.csv')
            trace.write_text('point\nstart\nfinish\n')
            sig=sha256((app.BIN/reader).read_bytes()).hexdigest()
            log=[f'{app.DUCK}  ./duckdb',f'{sig}  /tmp/{reader}',f'CLOCK_MONOTONIC {app.TIMER}',
                 *(f'open {name} 413' for name in plan[0]),'threads 8 735',
                 *(f'{k} {oracle[k]}  -' for k in order),*(f'close {name} 907' for name in plan[0][::-1])]
            path.with_suffix('.log').write_text('\n'.join(log)+'\n')
            with path.open('w') as f:
                writer=csv.writer(f)
                writer.writerow(app.STREAM)
                for i,pair in enumerate(plan):
                    for seat,who in enumerate(pair):
                        for j,k in enumerate(order):
                            us=(214*(1+(who=='duck'))+i*17+seat*7+j*161+(side=='b')*87 if i else 2**25)
                            writer.writerow((i,seat,who,k,us,100,30,j,12000+j,9700+seat))
            good=path.read_text()
            for mutation in (good[:-12],good.replace(',1,duck,',',0,duck,',1),
                             good.replace('33554432','0',1),good.replace('12000','0',1)):
                path.write_text(mutation)
                try:
                    app.read(path,reader,side,4,order,oracle)
                except (AssertionError,ValueError):
                    pass
                else:
                    raise AssertionError('damaged connection timing accepted')
            path.write_text(good)
            result,spans[side],_=app.read(path,reader,side,4,order,oracle)
            trials.update(result)
        s=StringIO()
        with redirect_stdout(s):
            app.report(tag,trials,spans,reader,labels)
        (root/f'{tag}.md').write_text(s.getvalue())
        check(tag,root)


if __name__=='__main__':
    assert __debug__
    if len(sys.argv)>1:
        check(sys.argv[1])
    else:
        selftest()
