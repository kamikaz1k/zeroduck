"""Identify executed operations independently of the latency measurements."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
import itertools
import re
import subprocess

from paired_lists import ALTERNATE, LABELS, alternate_oracle
from workload_sweep import EXPANDED, REFERENCE, V47, DUCK, TIMER, TRACES, VM, BIN, hashes, load

CHECKS='idle refs index queue extra'.split()
KEYS=list(EXPANDED)+list(ALTERNATE)
SOURCES=[VM/name for name in ('guests.sh','reach_check.sh','scan_cases.sh','alternate_cases.sh',
                             'reach_report.py','paired_lists.py','goal_report.py')]
ALT=TRACES/'alternate47.log'


def expected():
    _,answers,sign=load(REFERENCE,'table',True)
    assert sign==(V47,DUCK,V47,TIMER) and set(answers)==set(EXPANDED)
    return {**answers,**alternate_oracle(ALT)}


def inspect(path,order,oracle):
    digests={k:sha256((BIN/('reach-'+k)).read_bytes()).hexdigest() for k in CHECKS}
    log=path.with_suffix('.err').read_text().splitlines()
    assert log[0]==DUCK+'  ./duckdb'
    for name,code in digests.items():
        assert any(line.startswith(code+'  ') and line.endswith('/reach-'+name) for line in log[1:6])
    assert len(log)==6+len(order)*5
    entries={key:{} for key in order}
    with path.open() as f:
        rows=csv.DictReader(f)
        for row,(k,name),line in zip(rows,itertools.product(order,CHECKS),log[6:],strict=True):
            assert (row['case'],row['reader'])==(k,name)
            assert row['answer']==oracle[k]
            n,status=int(row['hits']),int(row['status'])
            assert line==f'{k} {name} returned {status}'
            assert n>=0 and status==(2 if n else 0)
            assert name!='idle' or n==0
            entries[k][name]=n
    for row in entries.values():
        assert row['queue'] or not (row['extra'] or row['refs'])
    return entries


def summarize(tag,results):
    print('# Which queries execute each operation?\n')
    print('These are separate runs of the trial with all three changes. '
          'An untimed diagnostic at each instruction prints a marker and '
          'exits with status 2 before any result. Reaching the normal exit '
          'requires the full DuckDB result. An identical control with no '
          'redirect must always finish successfully. Both directions also '
          'check every DuckDB digest against the original measurements.\n')
    print('The number is the count of query orders reaching the operation '
          'out of two, independent of the number of workers. The queue '
          'has the guard for the optional second prefetch. Entering the '
          'queue does not establish that the extra prefetch ran. The '
          'records describe the separate diagnostics. They cannot confirm '
          'the route on an individual timed call.\n')
    print('| Set | Query | Direct offset | Compact index | Queue | Extra prefetch |')
    print('|---|---|---:|---:|---:|---:|')
    for k in KEYS:
        panel='Release' if k in EXPANDED else 'Other'
        print(f'| {panel} | {LABELS[k]} | '+' | '.join(str(results[k][field]) for field in CHECKS[1:])+' |')
    print(f'\n[Forward]({tag}-a.csv) · [Reverse]({tag}-b.csv) · [Drivers]({tag}-drivers.sha256)')


def collect(tag,audit):
    assert __debug__ and re.fullmatch('[A-Za-z0-9-]+',tag)
    def stamp(suffix,value):
        path=TRACES/f'{tag}{suffix}'
        if audit:
            assert path.read_text()==value
        else:
            with path.open('x') as f:
                f.write(value)
        return path
    sources=SOURCES+[VM.parent/'runtime_cases.sh',REFERENCE,REFERENCE.with_suffix('.log'),ALT]
    sources+=[BIN/('reach-'+name) for name in CHECKS]
    signature=hashes(sources)
    evidence=[stamp('-drivers.sha256',signature)]
    oracle=expected()
    runs=[]
    for direction,order in [('a',KEYS),('b',KEYS[::-1])]:
        path=TRACES/f'{tag}-{direction}.csv'
        log=path.with_suffix('.err')
        if not audit:
            with path.open('x') as f,log.open('x') as err:
                p=subprocess.run([VM/'guests.sh','apple','bash','/scripts/vm/reach_check.sh',*order],
                                 stdout=f,stderr=err)
                if p.returncode:
                    print(*log.read_text().splitlines()[-6:],sep='\n')
                    p.check_returncode()
        assert hashes(sources)==signature
        runs.append(inspect(path,order,oracle))
        evidence.extend([path,log])
    summary={key:{k:sum(b[key][k]>0 for b in runs) for k in CHECKS[1:]} for key in KEYS}
    text=StringIO()
    with redirect_stdout(text):
        summarize(tag,summary)
    evidence.append(stamp('.md',text.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))
    return summary


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    data=collect(args.tag,args.audit)
    print(len(data),'query shapes verified in both directions')
    for key in CHECKS[1:]:
        print(key, sum(v[key]==2 for v in data.values()),'both,',sum(v[key]==1 for v in data.values()),'once')
