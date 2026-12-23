"""Check the six fixed-cardinality controls, with an independent count oracle."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import subprocess
import sys

from goal_report import load
from trial_orders import VM, BIN, check_order, digests, hashes
from trial_summary import summary

ROOT=Path('benchmarks/results/goal')
NAMES=('lead16','center16','tail16','center48','binary96','pathtext')
ROW=dict(baseline='v47',rounds='20',crossover='1',
         candidates='fold-branch fold-long fold-wide',
         cases=' '.join('structured-'+name for name in NAMES))
EXTRA=[VM/name for name in ('fold_cases.sh','fold_trials.sh','fold_study.py','fold_data.py')]
EXTRA += [Path('.build/vm-input/fold.sha256')]


def shell_check():
    setup='source /scripts/vm/fold_cases.sh\n'
    changed=(VM/'fold_trials.sh').read_text()
    assert changed.count(setup)==changed.count('  fold_setup "$item"')==1
    assert changed.replace(setup,'').replace('  fold_setup "$item"','  scan_setup "$item"')==(
        VM/'scan_trials.sh').read_text()


def run_query_order(path,direction,row):
    hosts=path.with_name(path.stem+'-load.csv')
    keys=' '.join(row['cases'].split()[::direction])
    names=row['candidates'].split()[::direction]
    command=[sys.executable,VM/'host_memory.py',hosts,path.stem,VM/'guests.sh','apple','env',
             'BASELINE=v47','CASES='+keys,'ROUNDS='+row['rounds'],'RESOURCES=1','CROSSOVER=1',
             'HOST_HITS=0','DROP_INPUTS=0','bash','-ec','source /scripts/vm/fold_trials.sh',
             'goal','apple',*names]
    log=path.with_suffix('.log')
    with path.open('x') as f,log.open('x') as err:
        result=subprocess.run(command,stdout=f,stderr=err)
    if result.returncode:
        print(*log.read_text().splitlines()[-6:],sep='\n',file=sys.stderr)
        result.check_returncode()
    with path.with_name(path.stem+'-stats.csv').open('x') as f:
        for line in log.read_text().splitlines(True):
            if line.startswith('usage,'):
                f.write(line[6:])


def run(tag,audit,readers):
    assert __debug__ and tag.isalnum() and tag.startswith('structured')
    assert len(set(readers))==3 and all(name.replace('-','').isalnum() for name in readers)
    row=dict(ROW,candidates=' '.join(readers))
    shell_check()
    def stamp(suffix,text):
        path=ROOT/(tag+suffix)
        if audit:
            assert path.read_text()==text,path
        else:
            with path.open('x') as f:
                f.write(text)
    original=digests(row)+hashes(EXTRA)
    stamp('-drivers.sha256',original)
    paths=[ROOT/(tag+'-'+side+'.csv') for side in ('a','b')]
    evidence=[tag+'-drivers.sha256']
    for path,direction in zip(paths,(1,-1),strict=True):
        if not audit:
            run_query_order(path,direction,row)
        assert original==digests(row)+hashes(EXTRA)
        check_order(path,row,direction)
        _,oracle,_=load(path,readers[1])
        assert oracle=={name:sha256(b'65536\n').hexdigest() for name in row['cases'].split()}
        evidence.extend(path.stem+s for s in ('.csv','.log','-stats.csv','-load.csv',
                                              '-load-start.txt','-load-end.txt'))
    stamp('-evidence.sha256',hashes(evidence,ROOT))
    content=StringIO()
    with redirect_stdout(content):
        summary(*paths,'v47',BIN,'Apple guest, six generated inputs with 65,536 distinct keys each')
    stamp('-summary.md',content.getvalue())
    print(f'{tag} checked 40 rounds of 6 counts from each reader')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('--readers',nargs=3,default=ROW['candidates'].split())
    parser.add_argument('--audit',action='store_true')
    options=parser.parse_args()
    run(options.tag,options.audit,options.readers)
