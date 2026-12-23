"""Audit the untimed counters and compute per-range lookup costs."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys


def totals(rows):
    return tuple(sum(a) for a in zip(*rows,strict=True))


def verify(groups):
    assert set(groups)==set(range(4))
    banks=[groups[0],totals([groups[1],groups[2]]),groups[3]]
    overflow=0
    for k in (2,1,0):
        probes,empty,tags,lengths,published,finished=banks[k]
        assert min(banks[k])>=0
        assert probes>=empty+tags and empty>=published
        assert tags>=lengths>=finished-published>=0
        # Lost races reread this slot. Discount exactly one subsequent
        # acquisition per failed reservation before bounding probes.
        unique=probes-empty+published
        if k!=2:
            assert 4*overflow+finished <= unique <= 4*(overflow+finished)
        else:
            assert unique>=finished
        overflow+=finished
    return banks


def analyze(path):
    output=defaultdict(lambda:defaultdict(lambda:defaultdict(dict)))
    err=path.with_suffix('.err').read_text()
    oracle='d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627'
    assert oracle+'  ./duckdb' in err
    with path.open() as f:
        for row in csv.DictReader(f):
            engine=row['engine']
            item=row['case']
            w=output[item,engine][int(row['repeat'])][int(row['worker'])]
            bank=int(row['bank'])
            assert bank not in w
            w[bank]=tuple(int(row[k]) for k in ('probes','empty','tags','lengths','published','resolved'))
    assert output
    print('## Byte lookups by probe range\n')
    print('Counts per run averaged across repetitions. The diagnostic reader checks every result '
          'against DuckDB. The second range combines two blocks of four million slots each. '
          'A tag match still needs exact length and byte comparison. A lost publication causes '
          'one more probe. These counters are collected separately from latency.\n')
    print('| Case | Reader | Runs | Lookups | New keys | Probes per lookup | Past first four | Past eight | Wrong tag | Wrong length | Different bytes | Lost races |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    detail=[]
    n=set()
    for (item,engine),samples in output.items():
        assert engine.isascii() and engine.replace('-','').isalnum()
        assert sha256((Path('.build/runtime-bin')/engine).read_bytes()).hexdigest() in err
        assert item+' ' in err
        n.add(len(samples))
        assert set(samples)==set(range(1,len(samples)+1))
        data=[]
        for workers in samples.values():
            assert set(workers)==set(range(8))
            grouped=[verify(v) for v in workers.values()]
            data.append([totals(bank) for bank in zip(*grouped,strict=True)])
        assert len({(totals(run)[4],totals(run)[5]) for run in data})==1, item
        banks=[tuple(map(mean,zip(*rep,strict=True))) for rep in zip(*data,strict=True)]
        p,e,t,l,a,f=totals(banks)
        assert f and a
        second=banks[1][5]+banks[2][5]
        third=banks[2][5]
        print(f'| {item} | {engine} | {len(data)} | {f:,.0f} | {a:,.0f} | {p/f:.2f} | '
              f'{second/f:.1%} | {third/f:.2%} | {p-e-t:,.0f} | {t-l:,.0f} | '
              f'{l-f+a:,.0f} | {e-a:,.0f} |')
        for i,(p,e,t,l,a,f) in enumerate(banks,1):
            detail.append(f'| {item} | {engine} | {i} | {p:,.0f} | {p-e-t:,.0f} | '
                          f'{t:,.0f} | {l:,.0f} | {f-a:,.0f} | {a:,.0f} | {e-a:,.0f} |')
    assert len(n)==1
    print('\n| Case | Reader | Range | Probes | Rejected by tag | Tags equal | Lengths equal | Existing hits | New keys | Lost races |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    print('\n'.join(detail))
    print(f'\n[Per-worker data]({path.name}) · [Query and program checksums]({path.stem}.err)')


if __name__=='__main__':
    analyze(Path(sys.argv[1]))
