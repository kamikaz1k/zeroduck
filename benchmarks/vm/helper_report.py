"""Count primary V1 page entries and overlapping helper time, without double billing retired producers."""
from collections import defaultdict
from pathlib import Path
from statistics import median
import csv
from hashlib import sha256
import sys

from worker_phases import observe


def examine(rows, num_groups):
    n,_,scan,_,_,_,_,_,reducers,*_ = observe(rows)
    assert reducers==0
    assert sum(r['claimed'] for r in rows)==num_groups
    ms = 1000/rows[0]['hz']
    launch = rows[0]['launch']
    end = max(r['done'] for r in rows)
    available = sum(end - r['done'] for r in rows)
    borrowed, helper_pages, owner_pages = 0,0,0
    for r in rows:
        assert r['kept']<=r['claimed']
        assert bool(r['kept'])==bool(r['first_kept'])
        if r['kept']:
            assert r['ready']<=r['first_kept']<=r['done']
        assert r['checks']>=r['launched']==sum(r[f'count{j}'] for j in (1,2,3))
        if r['launched']:
            assert r['ready']<=r['join_start']<=r['done']
        else:
            assert r['join_start']==r['join_ticks']==0
        assert r['join_ticks']<=r['done']-r['ready']
        owner_pages+=r['own_pages']
        for j in (1,2,3):
            start,ticks,pages,count=(r[f'{name}{j}'] for name in ('start','ticks','pages','count'))
            if not count:
                assert start==ticks==pages==0
            else:
                assert r['ready']<=start<=r['done'] and 0<ticks<=r['done']-r['ready']
                borrowed+=ticks
                helper_pages+=pages
    # A retiring producer returns a token just before recording its last
    # timestamp. The few instructions in between can overlap a helper.
    assert borrowed<=available+n*rows[0]['hz']//1000
    first = [r['first_kept'] for r in rows if r['kept']]
    assert first
    return (sum(r['opens'] for r in rows),sum(r['kept'] for r in rows),
            len(first),(max(first)-launch)*ms,scan,
            sum(r['checks'] for r in rows),sum(r['launched'] for r in rows),
            helper_pages,owner_pages+helper_pages,
            available*ms,borrowed*ms,sum(r['join_ticks'] for r in rows)*ms)


def load(path):
    log = path.with_suffix('.err').read_text()
    options=('helper-phases','helpers-trace-off','helpers-trace-soon','helpers-trace-burst')
    reader, = [name for name in options if '/'+name+'\n' in log]
    for name in ('duckdb','v47',reader):
        assert sha256((Path('.build/runtime-bin')/name).read_bytes()).hexdigest() in log
    metadata,answers = {},{}
    for line in log.splitlines():
        if line.startswith('groups '):
            _,case,files,groups,order=line.split()
            assert case not in metadata
            metadata[case] = int(files),int(groups),int(order)
        elif line.endswith('  -'):
            case,digest,_=line.split()
            assert len(digest)==64 and case not in answers
            answers[case]=digest
    cases=defaultdict(lambda: defaultdict(list))
    with path.open() as f:
        for row in csv.DictReader(f):
            name=row.pop('case')
            k=int(row.pop('round'))
            cases[name][k].append({key:int(s) for key,s in row.items()})
    assert cases and list(cases)==list(metadata)==list(answers)
    measures={}
    for name,rounds in cases.items():
        files,groups,order=metadata[name]
        assert list(rounds)==list(range(len(rounds))) and len(rounds)>1
        runs=[examine(rows,groups) for rows in rounds.values()]
        if reader=='helpers-trace-off':
            assert all(row[5:8]==(0,0,0) and row[10:]==(0,0) for row in runs)
        assert len(set(row[1] for row in runs))==1
        measures[name]=[files,groups,order,len(rounds)-1,*map(median,zip(*runs[1:],strict=True))]
    return measures,answers,reader


def report(paths):
    panels = [load(p) for p in paths]
    assert 1<=len(panels)<=2
    if len(panels)==2:
        assert panels[0][1]==panels[1][1]
        assert panels[0][2]==panels[1][2]
        assert list(panels[0][0])==list(reversed(panels[1][0]))
        for name,row in panels[0][0].items():
            other=panels[1][0][name]
            assert row[:2]==other[:2] and (row[2],other[2])==(0,1) and row[5]==other[5]
    count={r[3] for panel,_,_ in panels for r in panel.values()}
    assert len(count)==1
    print('## Who handles the work after metadata pruning?\n')
    print(f'Medians across {count.pop()} instrumented calls with {panels[0][2]} per input and order after one warmup. '
          'The reader must match v47 and DuckDB. Claimed row groups must match DuckDB file metadata. '
          'The second order, when present, reverses the list of files as well as the list of queries.\n')
    print('Kept is the number of groups that pass metadata. Active counts producers with at least one such group. '
          'Last start is the time until every active producer reaches one. Scan includes worker launch and '
          'excludes ranking. Primary V1 page entries count calls into decoding, regardless of codec. '
          'Only eligible masked Snappy pages can use helpers.\n')
    print('The last three columns sum elapsed time across workers. Released covers the rest of the scan '
          'after each producer exits. Helper time can overlap this interval and includes scheduling delays. '
          'Join measures the time owners spend waiting for their helper team. These numbers describe '
          'concurrency and do not estimate CPU cycles or attainable speedup.\n')
    print('| Input | Order | Files | Opens | Groups | Kept | Active | Last start ms | Scan ms | Pool checks | Helpers | Helper pages | All pages | Released ms | Helper ms | Join ms |')
    print('|---|---|'+'---:|'*14)
    for name in panels[0][0]:
        for panel,_,_ in panels:
            files,groups,order,_,opens,kept,n,start,scan,checks,helped,hpages,total,gap,ticks,wait=panel[name]
            label='reverse' if order else 'original'
            print(f'| {name} | {label} | {files} | {opens:g} | {groups} | {kept:g} | {n:g} | {start:.2f} | {scan:.2f} | {checks:g} | {helped:g} | {hpages:g} | {total:g} | {gap:.2f} | {ticks:.2f} | {wait:.2f} |')
    print()
    print(' · '.join(f'[{p.stem}]({p.name}) [answers]({p.stem}.err)' for p in paths)
          +' · [Packed hooks](../../../tests/check_helper_phases.py)')


if __name__=='__main__':
    report(list(map(Path,sys.argv[1:])))
