"""Quantify the reach of idle workers without including tracing in the timings."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import median
from hashlib import sha256
import sys

from paired_lists import ALTERNATE, alternate_oracle, TRACES, BIN, DUCK

READERS={'lent-one':'One','lend-meter':'Three','lent-soon':'Earlier'}
KEYS=('check-original','check-titles','check-campaign','phrases8','phrases100',
      'exact-URL-8','exact-Title-8','exact-Referer-8','exact-MobilePhoneModel-8')


def checked(path):
    log=path.with_suffix('.err').read_text()
    assert DUCK in log and all(sha256((BIN/k).read_bytes()).hexdigest() in log for k in READERS)
    answers=alternate_oracle(TRACES/'alternate47.log')
    with path.open() as f:
        tab=list(csv.DictReader(f))
    assert list(dict.fromkeys(r['case'] for r in tab))==list(KEYS)
    n=max(int(r['round']) for r in tab)
    assert n>=2 and len(tab)==len(KEYS)*n*6
    calls=defaultdict(dict)
    results={}
    for r in tab:
        key=r['case']
        exe=r['reader']
        sched=r['schedule']
        i,total,helpers,active,pages,rows,wins=[int(r[f]) for f in
            ('round','distinct','helpers','active','pages','rows','first')]
        assert exe in READERS and sched in ('+','^') and 1<=i<=n
        assert 0<=active<=helpers and 0<=active<=pages<=rows
        if key.startswith('check-'):
            assert rows<=7997497
        assert 0<=wins<=min(total,rows)
        digest=sha256(f'{total}\n'.encode()).hexdigest()
        assert [key,digest,'-'] in [line.split() for line in log.splitlines()]
        if key in ALTERNATE:
            assert answers[key]==digest
        assert results.setdefault(key,total)==total
        series=calls[key,exe,sched]
        assert i not in series
        series[i]=(helpers,active,pages,rows,wins,wins/total if total else 0)
    assert len(calls)==len(KEYS)*6 and all(len(r)==n for r in calls.values())
    return calls,n


def report(path):
    data,n=checked(path)
    print('# Page work contributed by idle workers\n')
    print(f'Each row shows the median of {n} independent calls. Helpers counts '
          'successful helper launches. Active counts those that acquired a page. '
          'The last two columns count first occurrences won by helpers and their '
          'share of the final exact count. Rows includes nulls and rejected values. '
          'A zero share can reflect no launches or a duplicate-heavy input. '
          'These instrumented calls only check coverage and answers.\n')
    for sched,title in (('+','Files first'),('^','Row groups first')):
        print('## '+title+'\n')
        print('| Query | Limit | Helpers | Active | Pages | Rows | First occurrences | Share |')
        print('|---|---|---:|---:|---:|---:|---:|---:|')
        for key in KEYS:
            for reader,name in READERS.items():
                h,a,p,r,w,f=map(median,zip(*data[key,reader,sched].values()))
                print(f'| {ALTERNATE.get(key,key)} | {name} | {h:g} | {a:g} | {p:g} | '
                      f'{r:,.1f} | {w:,.1f} | {f:.1%} |')
        print()
    print('One and Three require at least 1 MiB of compressed input beyond the current page. '
          'Earlier allows up to three helpers at 256 KiB. The ordinary reader keeps '
          'the entire scalar chunk with its row-group owner.\n')
    print(f'[Events]({path.name}) · [Answers and checksums]({path.stem}.err)')


if __name__=='__main__':
    report(Path(sys.argv[1]))
