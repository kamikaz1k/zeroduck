"""Test the selected session reader on the same new files as a frozen CLI."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from datetime import datetime, timezone
from io import StringIO
from pathlib import Path
import csv
import json
import re
import subprocess
import sys

import connected
import sample_lists as cli
from sample_lists import ALTERNATE, BIN, TRACES, SAMPLES, ROUNDS, VM, digest, files, hashes, summary

SOURCES = [VM/'sample_open.py', Path('tests/check_sample_open.py'), Path('tests/check_connected.py'),
           *connected.EXTRA, *cli.DRIVERS, *cli.EXTRA]


def signature(identity, reader):
    assert reader in connected.CODES
    return dict(selection=identity.name, selection_hash=digest(identity), reader=reader,
                executable=digest(BIN/reader), drivers=hashes(list(dict.fromkeys(SOURCES))),
                schedules={s:connected.rotation(reader,s,ROUNDS) for s in 'ab'})


def lock(identity, path, choose):
    _, start = cli.seal(identity, None)
    if choose:
        rec = signature(identity, choose)
        rec['when'] = datetime.now(timezone.utc).isoformat()
        with path.open('x') as f:
            json.dump(rec,f,indent=2)
            f.write('\n')
    rec = json.loads(path.read_text())
    when = datetime.fromisoformat(rec.pop('when'))
    assert start <= when <= datetime.now(timezone.utc)
    assert rec == json.loads(json.dumps(signature(identity,rec['reader'])))
    return rec,when


def began(path, when):
    with path.open() as f:
        first = next(csv.DictReader(f))
    assert first['point']=='start' and datetime.fromisoformat(first['utc']) >= when.replace(microsecond=0)


def oracle(source, sample, cli_reader, keys, side):
    # The additional record follows the ordinary connection transcript.
    _, details = source.split('SAMPLE\n')
    lines = details.splitlines()
    for line, name, recorded in zip(lines[:2],('table',cli_reader),(cli.V47,digest(BIN/cli_reader)),strict=True):
        hash_value, path = line.split()
        assert hash_value == recorded and Path(path).name==name
    assert all(t and (t.split()[0] in ('sample','oracle','verified','accepted-cutoff') or
                      t.endswith('.parquet')) for t in lines[2:])
    ref = cli.reference(lines[2:],sample,cli_reader,keys,side,connected=True)
    return ref,details


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('--selection',required=True)
    parser.add_argument('--paired',help='CLI results tag, defaults to the selection stem')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--choose',choices=connected.CODES)
    mode.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    paired=args.paired or args.selection
    assert __debug__ and all(re.fullmatch('[a-zA-Z0-9-]+',s) for s in (args.tag,args.selection,paired))
    identity=TRACES/(args.selection+'-selection.json')
    lockfile=TRACES/(args.selection+'-open-selection.json')
    if args.choose:
        for stem in (paired,args.tag):
            for sample in SAMPLES:
                for side in 'ab':
                    assert not (TRACES/f'{stem}-{sample}-{side}.csv').exists()
    spec,when=lock(identity,lockfile,args.choose)
    reader=spec['reader']
    if args.choose:
        print(f'Selected {reader} at {spec["executable"]}')
        return
    config,_=cli.seal(identity,None)
    original=config['reader']
    subprocess.run([sys.executable,VM/'sample_lists.py',paired,'--selection',args.selection,'--audit'],check=True)
    def record(path,text):
        if args.audit:
            assert path.read_text()==text,path
        else:
            with path.open('x') as f:
                f.write(text)
        return path

    for sample in SAMPLES:
        tag=f'{args.tag}-{sample}'
        header=f'{reader} {sample} {ROUNDS} ' + ' '.join(ALTERNATE) + '\n'
        evidence=[identity,lockfile,TRACES/(paired+'-evidence.sha256'),
                  record(TRACES/f'{tag}-sample-open.txt',header)]
        phases,trials,traces={},{},[]
        for side,keys in [('a',list(ALTERNATE)),('b',list(ALTERNATE)[::-1])]:
            base=TRACES/f'{paired}-{sample}-{side}'
            began(TRACES/f'{base.name}-load.csv',when)
            expected=cli.reference(base.with_suffix('.log').read_text().splitlines(),sample,original,keys,side)
            assert lock(identity,lockfile,None)==(spec,when)
            path=TRACES/f'{tag}-{side}.csv'
            if not args.audit:
                connected.measure(path,reader,side,ROUNDS,['--sample',sample,original,*keys])
            assert lock(identity,lockfile,None)==(spec,when)
            log=path.with_suffix('.log')
            checked,suffix=oracle(log.read_text(),sample,original,keys,side)
            assert checked==expected
            values,phases[side],trace=connected.read(path,reader,side,ROUNDS,keys,
                                                     checked['answers'],sample_log=suffix)
            began(trace,when)
            trials.update(values)
            traces.append(trace)
            evidence.extend([path,log,trace,*files(trace)])
            print(f'Verified {path.stem}',flush=True)
        note=(f'File set **{sample}** with {checked["rows"]:,} rows in ClickBench shards '
              f'{", ".join(map(str,SAMPLES[sample]))}. The [session executable]({lockfile.name}) '
              f'and [CLI]({identity.name}) were recorded before these file-list trials. '
              f'See the [CLI comparison]({paired}.md). File digests, row counts, all answers '
              'and cutoff sizes match that comparison. These files overlap the full dataset. '
              'Each result at a tied limit must contain every winner above the cutoff, '
              'ten distinct eligible rows and no other row before normalization.')
        buf=StringIO()
        with redirect_stdout(buf):
            connected.report(tag,trials,phases,reader,ALTERNATE,protocol='sample-open',description=note)
            summary(traces)
        evidence.append(record(TRACES/f'{tag}.md',buf.getvalue()))
        record(TRACES/f'{tag}-evidence.sha256',hashes(evidence))


if __name__=='__main__':
    main()
