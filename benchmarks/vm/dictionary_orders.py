"""Run the additional two-order dictionary matrix with the original timer."""
from argparse import ArgumentParser
from pathlib import Path
import subprocess
import sys

import trial_orders as trial


VM=trial.VM
DATA=Path('.build/vm-input/dictionaries')
trial.DRIVERS.extend([VM/name for name in (
    'dictionary_cases.sh','dictionary_trials.sh','dictionary_orders.py',
    'dictionary_check.sh','dictionary_data.py')])
trial.DRIVERS.extend((DATA.with_suffix('.sha256'),DATA/'expected'))


def collect(raw,row,sense):
    assert row['storage']=='local' and row['crossover']=='1'
    cases=' '.join(row['cases'].split()[::sense])
    print(f"Starting {raw.stem}",flush=True)
    flags=[f"BASELINE={row['baseline']}",f"CASES={cases}",f"ROUNDS={row['rounds']}",
           'RESOURCES=1','CROSSOVER=1']
    command=[sys.executable,VM/'host_memory.py',raw.with_name(raw.stem+'-load.csv'),raw.stem,
             VM/'guests.sh','apple','env',*flags,'bash','/scripts/vm/dictionary_trials.sh',
             'apple',*row['candidates'].split()[::sense]]
    log=raw.with_suffix('.log')
    with raw.open('x') as out,log.open('x') as err:
        result=subprocess.run(command,stdout=out,stderr=err)
    if result.returncode:
        print('\n'.join(log.read_text().splitlines()[-5:]),file=sys.stderr)
        result.check_returncode()
    with raw.with_name(raw.stem+'-stats.csv').open('x') as stream:
        for line in log.read_text().splitlines(True):
            if line.startswith('usage,'):
                stream.write(line[6:])


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('out',type=Path)
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    row=trial.plans(VM/'dictionary_trials.tsv')[args.tag]
    trial.collect=collect
    trial.run(row,args.out,args.audit)
    expected={}
    for line in (DATA/'expected').read_text().splitlines():
        shape,_,_,_,_,full,top,composite=line.split()
        expected.update({f'dictionary-{shape}-{op}':digest
                         for op,digest in (('all',full),('d',top),('c',composite))})
    for order in ('a','b'):
        logs=(args.out/f'{args.tag}-{order}.log').read_text().splitlines()
        for case in row['cases'].split():
            assert logs.count(f'{case} {expected[case]}  -')==1,(case,order)
    print('Every measured output also matched the independent construction')
