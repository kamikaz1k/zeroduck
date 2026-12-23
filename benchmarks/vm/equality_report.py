"""Separate length checks, exact byte comparison and the modified instructions."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys


def collect(folder,prefix,tag,reader,sampler,limit):
    path = folder/(prefix+'-'+tag+'-profile')
    check = path.with_suffix('.log').read_text().splitlines()
    for binary,line in zip((reader,'duckdb',sampler),check):
        digest = sha256((Path('.build/runtime-bin')/binary).read_bytes()).hexdigest()
        assert line.split()[0] == digest
    data = {}
    with path.with_suffix('.csv').open() as f:
        for row in csv.DictReader(f):
            pc,rem = divmod(int(row['pc'])-0x400078,4)
            assert 0<=pc<limit+54 and not rem
            data.setdefault(row['case'],Counter())[pc]+=int(row['samples'])
    answers = {}
    for line in check[3:]:
        key,count,digest,source = line.split()
        assert key not in answers and source=='-' and len(digest)==64
        assert int(count)==8*data.get(key,Counter()).total()
        answers[key]=digest
    assert list(data)==[key for key in answers if key in data]
    def stats(c):
        if not c:
            return (0,None,None,None)
        def percent(*ranges):
            return 100*sum(c[i] for a,b in ranges for i in range(a,b))/c.total()
        return (c.total(), percent((8989,8992)),
                percent((5413,5422),(5704,5715),(10143,10158),(10561,10574),(12155,limit)),
                percent((10147,10158),(12155,limit)))
    return answers,{k:stats(data.get(k)) for k in answers}


def report(folder,prefix='long48'):
    readers = [('v47','v47','profile47',12155),('two','page-compared','profile-page-compared',12162),
               ('four','compare-lines','profile-compare-lines',12183)]
    data = [collect(folder,prefix,*r) for r in readers]
    assert data[0][0]
    assert all(d[0]==data[0][0] for d in data)
    print('## Time in exact byte comparisons\n')
    if prefix!='long48':
        assert all('-repeat' in key for key in data[0][0])
        print('Each call repeats the same eight input files the indicated number of times. '
              'DuckDB and all three ZeroLang readers process the full list. The working set and '
              'cardinality stay fixed while the number of lookups grows.\n')
    print('Share of sampled instruction locations for v47, two vectors and four vectors in that order. '
          'Samples cover ten instrumented calls per reader, separate from the '
          '[paired timings](strings47-summary.md). Length checks include their load. '
          'Payload covers every byte-equality path. The last column narrows this to the '
          'long comparison loop, including its common tail. The columns overlap. '
          'A dash indicates no interrupt during these very short calls. '
          'Small percentages and short queries can vary substantially with sample placement.\n')
    print('| Input | Samples | Length, % | Payload, % | Long loop, % |')
    print('|---|---:|---:|---:|---:|')
    for key in data[0][0]:
        row = []
        for values in zip(*(d[1][key] for d in data)):
            row.append(' / '.join('—' if v is None else f'{v:,}' if isinstance(v,int) else f'{v:.2f}' for v in values))
        print('| '+key+' | '+' | '.join(row)+' |')
    print('\n'+' · '.join(f'[{name}]({prefix}-{tag}-profile.md)' for tag,name,_,_ in readers))


if __name__=='__main__':
    report(Path(sys.argv[1]),*sys.argv[2:])
