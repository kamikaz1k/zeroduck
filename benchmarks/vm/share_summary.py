"""Which groups used the page pool? Check every traced reader against DuckDB."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import re
from statistics import median
import sys

from paired_lists import ALTERNATE, BIN, DUCK, REFERENCE, TRACES, V47, alternate_oracle, load

EXES={'shared-one':'One','share-meter':'Three','shared-soon':'Earlier'}
KEYS=['check-'+k for k in ('pages','visitors','minor','country','language','source','os')]
KEYS+=[f'report-Q{q}-{n}' for q in (11,14,15) for n in (8,100)]


def report(path):
    log=path.with_suffix('.err').read_text()
    assert all(digest in log for digest in (V47,DUCK,*(sha256((BIN/e).read_bytes()).hexdigest()
                                                     for e in EXES)))
    expected={**alternate_oracle(TRACES/'alternate47.log'),**load(REFERENCE,'table',True)[1]}
    marks=re.findall(r'^(\S+) ([0-9a-f]{64}) +-$',log,re.MULTILINE)
    assert [k for k,_ in marks]==KEYS
    assert all(k.endswith('-8') or expected[k]==digest for k,digest in marks)
    with path.open() as f:
        records=list(csv.DictReader(f))
    rounds=max(int(r['round']) for r in records)
    assert rounds>=2 and len(records)==len(KEYS)*rounds*2*len(EXES)
    data=defaultdict(dict)
    for r in records:
        k,e,s,n=r['case'],r['reader'],r['schedule'],int(r['round'])
        assert k in KEYS and e in EXES and s in ('+','^') and 1<=n<=rounds
        obs=[int(r[f]) for f in ('helpers','active','pages','rows','subtotal')]
        helpers,active,pages,rows,subtotal=obs
        assert 0<=active<=helpers and active<=pages<=rows and 0<=subtotal<=rows
        if k.startswith('check-'):
            assert rows<=7997497
        if k=='check-os':
            assert obs==[0]*5
        assert n not in data[k,e,s]
        data[k,e,s][n]=obs
    assert len(data)==len(KEYS)*6 and all(len(d)==rounds for d in data.values())
    print('# Idle workers on the byte group column\n')
    print(f'{len(records)} untimed runs. All answers match the original reader and DuckDB. '
          'A worker may start and claim no pages. Active counts only those processing data. '
          'Rows here include nulls and filtered values. X7 is the helper subtotal at exit. '
          'Each column reports a median across the indicated launches. Timing runs omit the diagnostic.\n')
    print('| Input | Policy | Schedule | Used pool | Started | Active | Pages | Rows | X7 |')
    print('|---|---|---|---:|---:|---:|---:|---:|---:|')
    for k in KEYS:
        for e,label in EXES.items():
            for s,schedule in [('+','Files'),('^','Groups')]:
                series=list(data[k,e,s].values())
                line=' | '.join(f'{median(col):,.1f}' for col in zip(*series,strict=True))
                print(f'| {ALTERNATE.get(k,k)} | {label} | {schedule} | '
                      f'{sum(v[1]>0 for v in series)}/{len(series)} | {line} |')
    print(f'\n[All calls]({path.name}) · [Driver](../../vm/share_counts.sh) · '
          '[Memory checks](../../../tests/check_share.py)')


if __name__=='__main__':
    report(Path(sys.argv[1]))
