"""Run or audit one diagnostic comparison in two orders in the Apple guest."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

import goal_io
import goal_report
import host_memory
import trial_summary

VM=Path('benchmarks/vm')
BIN=Path('.build/runtime-bin')
STORAGE={'local':'Apple guest, local files', 'cold':'Apple guest, cold guest files',
         'mounted':'Apple guest, host-mounted originals'}
DRIVERS=[VM/name for name in ('scan_cases.sh','scan_trials.sh','clock.sh','host_memory.py',
                              'host_trace.py','guests.sh','trial_orders.py','trial_summary.py',
                              'goal_report.py','goal_io.py')]
DRIVERS.append(Path('benchmarks/runtime_cases.sh'))


def plans(path):
    result={}
    reports=set()
    with path.open() as stream:
        contents=csv.DictReader(stream,delimiter='\t')
        assert contents.fieldnames=='tag report storage baseline rounds crossover candidates cases'.split()
        for row in contents:
            assert None not in row and None not in row.values()
            names=row['candidates'].split()
            cases=row['cases'].split()
            assert names and cases and len(set(cases))==len(cases)
            engines=['table','duck','duckdb','monotonic',row['baseline'],*names]
            assert len(set(engines))==len(engines)
            for engine in engines:
                assert re.fullmatch('[A-Za-z0-9][A-Za-z0-9-]*',engine),engine
            for word in [row['tag'],row['report'],*cases]:
                assert re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]*',word),word
            assert row['storage'] in STORAGE and row['crossover'] in ('0','1')
            width=len(names)+2
            block=width*(width-1) if int(row['crossover']) else width
            assert width<=5 and int(row['rounds'])>0 and int(row['rounds'])%block==0
            assert row['tag'] not in result
            for trial in names:
                assert (trial,row['report']) not in reports
                reports.add((trial,row['report']))
            result[row['tag']]=row
    assert result
    return result


def hashes(files,root=Path('.')):
    def digest(path):
        with path.open('rb') as fd:
            h=sha256()
            for block in iter(lambda:fd.read(1<<20),b''):
                h.update(block)
        return h.hexdigest()
    return ''.join(f'{digest(root/p)}  {p}\n' for p in files)


def digests(row):
    binaries=('duckdb','monotonic',row['baseline'],*row['candidates'].split())
    return hashes([*DRIVERS,*(BIN/p for p in binaries)])


def check_order(raw,row,sense):
    with raw.open() as stream:
        records=list(csv.DictReader(stream))
    names=row['candidates'].split()[::sense]
    queries=row['cases'].split()[::sense]
    warm=['table','duck',*names]
    assert len(records)==len(queries)*len(warm)*(int(row['rounds'])+1)
    assert list(dict.fromkeys(r['case'] for r in records))==queries
    assert [r['engine'] for r in records if r['round']=='0']==warm*len(queries)
    logs=raw.with_suffix('.log').read_text().splitlines()
    assert sum(line.startswith('CROSSOVER ') for line in logs)==int(row['crossover'])
    for name in names:
        data,_,identities=goal_report.load(raw,name)
        assert all(len(a)==int(row['rounds']) for a in data.values())
        assert identities==tuple(sha256((BIN/s).read_bytes()).hexdigest()
                                 for s in (row['baseline'],'duckdb',name,'monotonic'))
    assert len(list(goal_io.usage(raw)))==len(queries)*len(warm)*int(row['rounds'])


def collect(raw,row,sense):
    print(f"Starting {raw.stem}",flush=True)
    case_order=' '.join(row['cases'].split()[::sense])
    readers=row['candidates'].split()[::sense]
    load=raw.with_name(raw.stem+'-load.csv')
    stats=raw.with_name(raw.stem+'-stats.csv')
    flags=[f"BASELINE={row['baseline']}",f"CASES={case_order}",f"ROUNDS={row['rounds']}",
           'RESOURCES=1',f"CROSSOVER={row['crossover']}",
           f"HOST_HITS={int(row['storage']=='mounted')}",f"DROP_INPUTS={int(row['storage']=='cold')}"]
    command=[sys.executable,VM/'host_memory.py',load,raw.stem,VM/'guests.sh','apple','env',
             *flags,'bash','-ec','source /scripts/vm/scan_trials.sh','goal','apple',*readers]
    log=raw.with_suffix('.log')
    with raw.open('x') as out, log.open('x') as err:
        result=subprocess.run(command,stdout=out,stderr=err)
    if result.returncode:
        print('\n'.join(log.read_text().splitlines()[-5:]),file=sys.stderr)
        result.check_returncode()
    with stats.open('x') as stream:
        for line in log.read_text().splitlines(True):
            if line.startswith('usage,'):
                stream.write(line[6:])


def run(row,folder,audit=False):
    assert __debug__
    tag=row['tag']
    folder.mkdir(parents=True,exist_ok=True)
    signature=digests(row)
    config='\t'.join(row.values())+'\n'
    def stamp(suffix,text):
        path=folder/(tag+suffix)
        if audit:
            assert path.read_text()==text,path
        else:
            with path.open('x') as stream:
                stream.write(text)
    stamp('-config.tsv',config)
    stamp('-drivers.sha256',signature)
    paths=[folder/f'{tag}-{label}.csv' for label in ('a','b')]
    evidence=[tag+'-config.tsv',tag+'-drivers.sha256']
    for p,sense in zip(paths,(1,-1)):
        if not audit:
            collect(p,row,sense)
        assert signature==digests(row), 'An input executable or driver changed'
        check_order(p,row,sense)
        evidence.extend(p.stem+s for s in ('.csv','.log','-stats.csv','-load.csv',
                                            '-load-start.txt','-load-end.txt'))
    # Keep microsecond changes and accidental edits visible even when the
    # rendered summaries have the same rounded medians.
    stamp('-evidence.sha256',hashes(evidence,folder))
    base=row['baseline']
    cold=row['storage']=='cold'
    label=STORAGE[row['storage']]
    def render(filename,fn,*args,**opts):
        from io import StringIO
        capture=StringIO()
        with redirect_stdout(capture):
            fn(*args,**opts)
        if audit:
            assert (folder/filename).read_text()==capture.getvalue(),filename
        else:
            with (folder/filename).open('x') as stream:
                stream.write(capture.getvalue())
    render(tag+'-summary.md',trial_summary.summary,*paths,base,BIN,label)
    render(tag+'-paging.md',host_memory.summary,[p.with_name(p.stem+'-load.csv') for p in paths])
    for p in paths:
        render(p.stem+'-io.md',goal_io.report,[p],base,cold)
    render(tag+'-io.md',goal_io.report,paths,base,cold)
    for trial in row['candidates'].split():
        for suffix,selection in [('A',paths[:1]),('B',paths[1:]),('',paths)]:
            render(f"{trial}-{row['report']}{suffix}.md",goal_report.report,
                   selection,trial,base,controls=True,monotonic=True,cold=cold)
    print(f"Checked {tag} with {2*int(row['rounds'])} pairs on {len(row['cases'].split())} inputs")


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('out',type=Path)
    parser.add_argument('--audit',action='store_true',help='Read existing evidence and compare regenerated reports')
    parser.add_argument('--manifest',type=Path,default=VM/'trials48.tsv')
    args=parser.parse_args()
    run(plans(args.manifest)[args.tag],args.out,args.audit)
