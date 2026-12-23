"""Independent recomputation over timed orders and rejection controls."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
import csv
from pathlib import Path
from statistics import median,geometric_mean
import sys
from tempfile import TemporaryDirectory
sys.path.insert(0,'benchmarks/vm')
import crew_sweep as crew


def assert_order():
    for n in (6,12):
        sides=[]
        for side in 'ab':
            perms=crew.seats(side,n)[1:]
            assert len(perms)==n
            sides.append([e for row in perms for e in row])
            for slot in range(6):
                assert Counter(r[slot] for r in perms)==Counter({e:n//6 for e in crew.ENGINES})
            actual=Counter((r[i-1],r[i]) for r in perms for i in range(1,6))
            assert actual==Counter({(a,b):n//6 for a in crew.ENGINES for b in crew.ENGINES if a!=b})
        assert sides[0]==sides[1][::-1]


def rejected(fn):
    try:
        fn()
    except AssertionError:
        return
    raise AssertionError('bad data passed the audit')


def check(tag,pilot):
    panels={'Pilot':crew.PILOT} if pilot else crew.PANELS
    rounds=6 if pilot else 12
    keys=sum(panels.values(),[])
    audit=crew.campaign(tag,pilot,True)
    expected=crew.load(crew.REFERENCE,'table',True)[1]
    expected.update(crew.alternate_oracle(crew.TRACES/'alternate47.log'))
    raw=defaultdict(dict)
    sequence=[]
    for side in 'ab':
        path=crew.TRACES/f'{tag}-{side}.csv'
        with path.open() as f:
            rows=list(csv.DictReader(f))
        seq=[]
        for row in rows:
            q=row['case']
            rep=int(row['round'])
            if not rep:
                continue
            engine=row['engine']
            key=(side,rep,q)
            assert engine not in raw[key]
            raw[key][engine]=int(row['us'])
            seq.append((q,engine))
        sequence.append(seq)
    assert sequence[0]==sequence[1][::-1]
    assert len(raw)==2*rounds*len(keys)
    for row in raw.values():
        assert set(row)==set(crew.ENGINES)
    doc=(crew.TRACES/f'{tag}.md').read_text()
    for name,group in panels.items():
        part=doc.split(f'### {name}\n')[1].split('\n### ')[0].splitlines()
        def times(q,e):
            return [v[e] for k,v in raw.items() if k[2]==q]
        def total(e):
            return sum(median(times(q,e)) for q in group)
        for width,z in zip((4,6,8),crew.READERS):
            d=f'duck{width}'
            line=next(s for s in part if s.startswith(f'| {width} | '))
            values=[s.strip() for s in line.split('|')[2:-1]]
            geo=geometric_mean(median(a/b for a,b in zip(times(q,d),times(q,z),strict=True)) for q in group)
            speeds=[geo,total(d)/total(z),total('duck8')/total(z),total('direct-index-next')/total(z)]
            assert values[:6]==[f'{total(e)/1000:,.2f}' for e in [z,d]]+[f'{s:.3f}×' for s in speeds]
        for q in group:
            for e in crew.ENGINES:
                assert [row[e][0] for row in audit[q]]==times(q,e)
    with TemporaryDirectory() as tmp:
        origin=crew.TRACES/f'{tag}-a.csv'
        copy=Path(tmp)/'trial.csv'
        raw_text=origin.read_text()
        log=origin.with_suffix('.log').read_text()
        monitor=origin.with_name(origin.stem+'-load.csv').read_text()
        def validate(text=raw_text,actual=log):
            copy.write_text(text)
            copy.with_suffix('.log').write_text(actual)
            copy.with_name('trial-load.csv').write_text(monitor.replace(origin.stem,'trial'))
            return crew.read(copy,'a',rounds,keys,expected)
        validate()
        rejected(lambda:validate(raw_text.replace(',crew-four,',',crew-six,',1)))
        rejected(lambda:validate(raw_text.rsplit('\n',2)[0]+'\n'))
        rejected(lambda:validate(actual=log.replace('threads ','not-threads ',1)))
        rejected(lambda:validate(actual=log.replace('oracle ','not-oracle ',1)))
    print(f'{tag} · {len(raw)*6} timings and both orders checked. Four damaged studies rejected.')


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('tag',nargs='?')
    parser.add_argument('--pilot',action='store_true')
    opts=parser.parse_args()
    assert_order()
    if opts.tag:
        check(opts.tag,opts.pilot)
    else:
        print('Crew seat, predecessor and reversal checks passed')
