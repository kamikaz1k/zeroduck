"""Confirm a selected CLI against v47 and DuckDB on two fixed sets of shards."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from datetime import datetime, timezone
from hashlib import sha256
from io import StringIO
from pathlib import Path
from statistics import median
import csv
import json
import re
import subprocess
import sys

from paired_lists import ALTERNATE, ORDERS, verify, aggregate, times
from workload_sweep import VM, BIN, TRACES, V47, DUCK, TIMER, DRIVERS, files, hashes, summary

SAMPLES={'adjacent':tuple(range(61,69)), 'spaced':tuple(range(5,83,11))}
LIMITED={'check-pages','check-country','check-visitors','check-minor'}
ALL={'check-os','check-agent','check-language','check-source'}
ROUNDS=12
EXTRA=[VM/name for name in ('sample_cases.sh','sample_lists.sh','sample_lists.py','paired_lists.py',
                            'paired_lists.sh','alternate_cases.sh','channel_client.sh')]
EXTRA.append(Path('tests/check_sample_lists.py'))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def specification(reader):
    assert re.fullmatch(r'[a-zA-Z0-9-]+',reader) and reader not in ('table','v47','duckdb','duck','monotonic')
    assert not reader.startswith('channel-')
    assert [digest(BIN/name) for name in ('v47','duckdb','monotonic')]==[V47,DUCK,TIMER]
    return dict(reader=reader,binary=digest(BIN/reader),v47=V47,duckdb=DUCK,clock=TIMER,
                samples={k:list(v) for k,v in SAMPLES.items()},directions=ORDERS,
                cases=list(ALTERNATE),rounds=ROUNDS,drivers=hashes([*DRIVERS,*EXTRA]))


def seal(path,reader):
    # The initial invocation ends after recording a reader and its drivers.
    # Later invocations must use that exact selection for both inputs.
    if reader:
        fixed=specification(reader)
        fixed['when']=datetime.now(timezone.utc).isoformat()
        with path.open('x') as f:
            json.dump(fixed,f,indent=2)
            f.write('\n')
    obj=json.loads(path.read_text())
    when=datetime.fromisoformat(obj.pop('when'))
    assert when.tzinfo and when<=datetime.now(timezone.utc)
    assert obj==specification(obj['reader'])
    return obj,when


def reference(lines,sample,reader,keys,side,*,connected=False):
    log=[line.split() for line in lines if line.strip()]
    rows,=[line for line in log if line[0]=='sample']
    assert rows[:2]==['sample',sample] and len(rows)==3 and int(rows[-1])>0
    assert [line[1:] for line in log if line[0]=='CROSSOVER']==([] if connected else [ORDERS[side]])
    inputs=[line for line in log if len(line)==2 and line[1].endswith('.parquet')]
    assert len(inputs)==8 and len(set(h[0] for h in inputs))==8
    for (key,path),index in zip(inputs,SAMPLES[sample],strict=True):
        assert re.fullmatch('[0-9a-f]{64}',key) and path.endswith(f'/hits/{index}.parquet')
    expected=[['verified',key,exe,sched] for key in keys for exe in ('table',reader) for sched in ('+','^')]
    assert [line for line in log if line[0]=='verified']==expected
    answers={}
    sizes={}
    eligible={}
    refs=[line for line in log if line[0]=='oracle']
    for key,(_,name,checksum,count,window) in zip(keys,refs,strict=True):
        assert key==name and re.fullmatch('[0-9a-f]{64}',checksum)
        assert int(count)>0 and (key in ALL or int(count)==(10 if key in LIMITED else 1))
        assert int(window)>=10 if key in LIMITED else int(window)==0
        answers[key]=checksum
        sizes[key]=int(count)
        eligible[key]=int(window)
    accepted={k:[] for k in keys}
    for _,name,value in [line for line in log if line[0]=='accepted-cutoff']:
        assert re.fullmatch('[0-9a-f]{64}',value)
        accepted[name].append(value)
    for key in keys:
        # One independent DuckDB result, two schedules per CLI and each
        # timed engine including its untimed warmup in this direction.
        engines=2 if connected else 3
        assert len(accepted[key])==(5+engines*(ROUNDS+1) if eligible[key]>10 else 0)
    return dict(rows=int(rows[-1]),input=inputs,answers=answers,sizes=sizes,eligible=eligible)


def measure(path,reader,side,sample,keys):
    command=[sys.executable,VM/'host_memory.py',path.with_name(path.stem+'-load.csv'),path.stem,
             VM/'guests.sh','apple','bash','/scripts/vm/sample_lists.sh',
             reader,str(ROUNDS),side,sample,*keys]
    log=path.with_suffix('.log')
    with path.open('x') as f,log.open('x') as msgs:
        r=subprocess.run(command,stdout=f,stderr=msgs)
    if r.returncode:
        print(log.read_text()[-940:],file=sys.stderr)
        r.check_returncode()
    with path.with_name(path.stem+'-stats.csv').open('x') as out:
        out.writelines(line[6:] for line in log.read_text().splitlines(keepends=True) if line.startswith('usage,'))


def report(tag,reader,identity,when,samples):
    keys=list(ALTERNATE)
    print(f'# Same queries on two different eight-shard inputs\n')
    print(f'The [selection]({identity.name}) fixed {reader} at {when.isoformat()} '
          'before the first timing. These sets are disjoint from each other and from '
          'the original 92–99 comparison. They overlap the full 100-shard suite. '
          'Neither adds queries to the release averages.\n')
    print('The Linux guest uses eight virtual CPUs and local Parquet. Each ZeroLang CLI '
          'opens and closes per query. DuckDB 2.0.1 keeps a process with eight threads. '
          'The [14 queries](../../vm/alternate_cases.sh) use the same arguments, '
          'SQL and measurement window as the earlier comparison with only the '
          '[file lists](../../vm/sample_cases.sh) changed. For each input run 12 '
          'whole passes in order A and 12 reversed in B after one warmup per direction. '
          'The order of the engines rotates through all six permutations twice. '
          'All measurements include output, with comparison outside the timer.\n')
    print('The geometric mean gives each query equal weight. Summed divides the sum of '
          'the DuckDB medians by the sum of the reader medians. A pass uses the actual '
          'elapsed time of one complete list on each engine. A positive gap is the '
          'number of milliseconds above half of DuckDB’s summed time. '
          'Wins against v47 are counted on the same pass.\n')
    print('| Input | Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× |')
    print('|---|---|---|---:|---:|---:|---:|---:|---:|---:|')
    for name,(passes,_,_) in samples.items():
        for direction in ('A','B','Both'):
            part=[p for p in passes if direction in ('Both',p['direction'])]
            for index,label in ((0,'v47'),(2,reader)):
                g,z,d,s,gap,r,h,_=aggregate(part,keys,index)
                print(f'| {name} | {direction} | {label} | {g:.3f}× | {s:.3f}× | {z:.2f} | '
                      f'{d:.2f} | {gap:+.2f} | {r:.3f}× | {h}/{len(part)} |')
    for name,(passes,ref,traces) in samples.items():
        print(f'\n## {name.capitalize()} · {ref["rows"]:,} rows\n')
        print('Shards '+', '.join(str(i) for i in SAMPLES[name])+'. '
              f'[Forward]({tag}-{name}-a.csv) · [Reverse]({tag}-{name}-b.csv) · '
              f'[Answer checks]({tag}-{name}-a.log) · [Reversed checks]({tag}-{name}-b.log).\n')
        changes=[times(p,keys) for p in passes]
        print(f'{reader} beat v47 in {sum(t<z for z,d,t in changes)}/{len(passes)} passes. '
              f'The median paired ratio was {median(z/t for z,d,t in changes):.3f}×, '
              f'saving {median(z-t for z,d,t in changes):+.2f} ms. '
              'Each direction also checked both reader schedules against DuckDB '
              'before timing. The eligible column counts rows above or tied at '
              'the top-ten cutoff. All groups above it are mandatory. Each row must '
              'occur once and be an exact key and count match.\n')
        print('| Query | Result rows | Eligible | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Wins over v47 | Gap ms |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
        for k in keys:
            triples=[p['times'][k] for p in passes]
            z,d,t=[median(col) for col in zip(*triples,strict=True)]
            base=median(a/c for a,b,c in triples)
            ratio=median(b/c for a,b,c in triples)
            wins=sum(a>c for a,b,c in triples)
            print(f'| {ALTERNATE[k]} | {ref["sizes"][k]} | {ref["eligible"][k] or "—"} | '
                  f'{z:.2f} | {d:.2f} | {t:.2f} | {base:.3f}× | {ratio:.3f}× | {wins}/{len(passes)} | {t-d/2:+.2f} |')
        print('\n| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs DuckDB | Guest CPU s | Disk MiB |')
        print('|---|---|---:|---:|---:|---:|---:|---:|')
        for p,triple in zip(passes,changes,strict=True):
            z,d,t=triple
            cpu=' / '.join(f'{v[0]/1e6:.2f}' for v in p['resources'].values())
            read=' / '.join(f'{v[1]/1048576:.1f}' for v in p['resources'].values())
            print(f'| {p["direction"]}{p["number"]} | {p["order"]} | {z:.2f} | {d:.2f} | {t:.2f} | {d/t:.3f}× | {cpu} | {read} |')
        print('\nSeats 0, 1 and 2 represent v47, DuckDB and the trial. CPU and disk '
              'figures use that order, regardless of seating. Guest disk reads can '
              'come from the Mac’s cache.\n')
        summary(traces)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('--selection',required=True,help='fixed stem of the reader selection')
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--choose',metavar='CLI',help='record the reader, then exit before testing')
    modes.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    assert __debug__ and all(re.fullmatch('[a-zA-Z0-9-]+',s) for s in (args.tag,args.selection))
    identity=TRACES/(args.selection+'-selection.json')
    fixed,when=seal(identity,args.choose)
    if args.choose:
        print(f'Selected {fixed["reader"]} at {fixed["binary"]}')
        return
    reader=fixed['reader']
    samples={}
    evidence=[identity]
    for sample in SAMPLES:
        passes=[]
        traces=[]
        ref=None
        for side,keys in [('a',list(ALTERNATE)),('b',list(ALTERNATE)[::-1])]:
            raw=TRACES/f'{args.tag}-{sample}-{side}.csv'
            assert specification(reader)==fixed
            if not args.audit:
                measure(raw,reader,side,sample,keys)
            assert specification(reader)==fixed
            log=raw.with_suffix('.log')
            check=reference(log.read_text().splitlines(),sample,reader,keys,side)
            assert ref is None or check==ref
            ref=check
            studied,trace=verify(raw,keys,reader,side,ROUNDS,ref['answers'])
            with trace.open() as f:
                assert datetime.fromisoformat(next(csv.DictReader(f))['utc'])>=when.replace(microsecond=0)
            evidence.extend([raw,log,raw.with_name(raw.stem+'-stats.csv'),trace,*files(trace)])
            passes+=studied
            traces.append(trace)
            print('Checked',raw.stem,flush=True)
        samples[sample]=(passes,ref,traces)
    assert len({value for _,r,_ in samples.values() for value,file in r['input']})==16
    body=StringIO()
    with redirect_stdout(body):
        report(args.tag,reader,identity,when,samples)
    for suffix in ('.md','-evidence.sha256'):
        path=TRACES/(args.tag+suffix)
        contents=body.getvalue() if suffix=='.md' else hashes(evidence)
        if args.audit:
            assert path.read_text()==contents
        else:
            with path.open('x') as f:
                f.write(contents)
        evidence.append(path)


if __name__=='__main__':
    main()
