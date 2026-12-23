"""Check raw sample counts and result consistency before reporting warm medians."""
import csv
from pathlib import Path
from statistics import median
from decimal import Decimal
import sys

def report(path, mode):
    codecs=mode=="codecs"
    parallel=mode=="parallel" or codecs
    group=mode=="group"
    warm, answers, cold, memory = {}, {}, {}, {}
    rounds=5 if parallel or group else 4
    with (path/'runs.csv').open() as stream:
        for row in csv.DictReader(stream):
            key=tuple(list(row.values())[:3])
            engine=row.get('engine','table')
            elapsed=float(Decimal(row['end'])-Decimal(row['start']))*1000
            if parallel:
                result=','.join(row[k] for k in ('matches','sum','defined'))
                assert answers.setdefault(key[0],result)==result
            if row['round']=='cold':
                cold[key,engine]=elapsed
                continue
            series=warm.setdefault((key,engine),[])
            assert int(row['round'])==len(series)
            series.append(elapsed)
    lines=iter((path/'runs.log').read_text().splitlines())
    for line in lines:
        if line.startswith('memory '):
            _,n,c,k,*sizes=line.split()
            memory[n,c,k]=[int(x)/1024 for x in sizes]
        if not line.startswith('resident '): continue
        _,n,c,k,mode=line.split()
        threads=int(next(lines))
        assert (mode=='default' and threads==10) or str(threads)==mode
        samples=warm[(n,c,k),mode]=[]
        for _ in range(rounds):
            if parallel: assert next(lines)==answers[n]
            timer=next(lines)
            assert timer.startswith('Run Time (s): real ')
            samples.append(float(timer.split()[4])*1000)
    print('rows layout case', 'Zero1 Zero8 Duck1 Duck8 Duck10 peakMiB anonMiB fileMiB' if parallel else 'Zero1 Zero8 Duck1 Duck8' if group else 'Zero1 Duck1 Duck10')
    if parallel:
        keys=[('100000000',c,k) for c in ('uncompressed','snappy') for k in ('1','8','64')]
        if codecs: keys=[("100000000",c,"8") for c in ("uncompressed","snappy","zstd")]
    elif group:
        keys=[(str(n),c,k) for n in (10**7,10**8) for c in ('scatter','cluster') for k in ('0','50','group')]
    else:
        keys=[(str(n),c,k) for n in (10**6,10**7,10**8) for c in ('scatter','cluster') for k in ('0','1','10','50','100','group')]
    for key in keys:
        row=list(key)
        for engine in (['table','parallel','1','8','default'] if parallel else ['table','parallel','1','8'] if group else ['table','1','default']):
            samples=warm[key,engine]
            assert len(samples)==rounds and min(samples)>=0
            row.append(f'{median(samples[1:]):.2f}')
        if parallel: row.extend(f'{v:.1f}' for v in memory[key])
        print(*row)
    if parallel:
        print('Advisory eviction, one run each, CLI included. Zero1 Zero8 Duck1 Duck8')
        for key in keys:
            print(*key,*(f'{cold[key,e]:.2f}' for e in ['table','parallel','duck1','duck8']))

if __name__=='__main__':
    if len(sys.argv)>1:
        report(Path(sys.argv[2]),sys.argv[1])
    else:
        for name in ('advanced','parallel','group'):
            report(Path(__file__).parent/'results'/name,name)
        report(Path(__file__).parent/'results'/'final','group')
        report(Path(__file__).parent/'results'/'codecs','codecs')
