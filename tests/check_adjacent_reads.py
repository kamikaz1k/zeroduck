"""Trial integrity, duplicate query handling and measured subtotal arithmetic."""
from contextlib import redirect_stdout
import csv
from io import StringIO
from pathlib import Path
from statistics import median
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,'benchmarks/vm')
from adjacent_reads import EXPANDED, REFERENCE, TRACES, grouped, load, report, verify


def unit():
    # Replay a sealed comparison into a disposable directory, duplicating
    # each call with a known multiplier to test both sides of the audit.
    # No synthetic observations are added to a benchmark.
    _,oracle,_=load(REFERENCE,'table',True)
    for side in 'ab':
        base=TRACES/('controllists47-'+side+'.csv')
        keys=list(EXPANDED)[::1 if side=='a' else -1]
        raw=base.with_suffix('.log').read_text().splitlines()
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/base.name
            logs=raw[:6]
            for line in raw[6:]:
                logs.append(line)
                fields=line.split(',')
                if fields[0]=='usage':
                    fields[5]=str(2*int(fields[5]))
                logs.append(','.join(fields))
            stats=[s[6:] for s in logs if s.startswith('usage,')]
            def put(f,lines):
                f.write_text('\n'.join(lines)+'\n')
            logfile=path.with_suffix('.log')
            put(logfile,logs)
            put(path.with_name(path.stem+'-stats.csv'),stats)
            csvdata=[','.join(r.split(',')[:5]) for r in stats]
            put(path,csvdata)
            trace=path.with_name(path.stem+'-load.csv')
            trace.write_text(base.with_name(base.stem+'-load.csv').read_text())
            def decode():
                return verify(path,keys,'control-copy',side,12,oracle)
            calls,source=decode()
            assert len(calls)==12 and source==trace
            a,b,all36=[grouped(calls,'control-copy',entry) for entry in ([0],[1],[0,1])]
            for k in keys:
                for i in range(len(a)):
                    for j in range(3):
                        x,y,z=(row[i]['times'][k][j] for row in (a,b,all36))
                        assert y==2*x and abs(z-3*x)<1e-8
            with redirect_stdout(StringIO()) as out:
                report('test','control-copy',calls)
            assert out.getvalue().count('| Both | All 36 |')==2
            for f,entries,ix in ((path,csvdata,26),(logfile,logs,8),
                                 (logfile,logs,6),(logfile,logs,1)):
                broken=entries.copy()
                del broken[ix]
                put(f,broken)
                try:
                    decode()
                except (ValueError,AssertionError,StopIteration):
                    pass
                else:
                    raise AssertionError(f'{ix} deletion went unnoticed')
                put(f,entries)
    print('Verified both schedules, per-call and combined totals, eight missing-record controls')


def audit(tag):
    reader,rounds,mode,*keys=(TRACES/f'{tag}-protocol.txt').read_text().split()
    assert mode=='each-query-twice' and keys==list(EXPANDED)
    totals=[]
    for side in 'ab':
        with (TRACES/f'{tag}-{side}.csv').open() as f:
            all_rows=list(csv.DictReader(f))
        for n in range(1,int(rounds)+1):
            engines=[]
            for exe in ('table','duck',reader):
                rows=[r for r in all_rows if r['round']==str(n) and r['engine']==exe]
                assert len(rows)==36 and all(rows[i]['case']==rows[i+1]['case'] for i in range(0,36,2))
                assert [r['case'] for r in rows[::2]]==keys[::1 if side=='a' else -1]
                # Align the query identity before taking medians across
                # directions. Keep the two attempts in their original order.
                engines.append([int(r['us']) for key in keys for r in rows if r['case']==key])
            totals.append(engines)
    text=(TRACES/f'{tag}.md').read_text().splitlines()
    for label,start,stride in [('First',0,2),('Repeat',1,2),('All 36',0,1)]:
        for name,j in (('v47',0),(reader,2)):
            line,=[r for r in text if r.startswith(f'| Both | {label} | {name} |')]
            parts=[field.strip() for field in line.split('|')]
            pairs=[(sum(p[j][start::stride]),sum(p[1][start::stride])) for p in totals]
            assert abs(float(parts[9][:-1])-median(d/z for z,d in pairs))<0.000501
            assert parts[10]==str(sum(d>=2*z for z,d in pairs))+'/'+str(len(totals))
            def sums(idx):
                groups=[range(start,36,stride)] if stride==2 else [range(0,36,2),range(1,36,2)]
                return sum(median(sum(p[idx][i] for i in positions) for p in totals)
                           for positions in zip(*groups,strict=True))/1000
            z,d=sums(j),sums(1)
            geo=1
            for i in range(0,36,2):
                selection=range(i+start,i+2,stride)
                geo*=median(sum(p[1][t] for t in selection)/sum(p[j][t] for t in selection)
                            for p in totals)
            assert abs(float(parts[4][:-1])-geo**(1/len(keys)))<0.000501
            assert abs(float(parts[5])-z)<0.005001 and abs(float(parts[6])-d)<0.005001
            assert abs(float(parts[7][:-1])-d/z)<0.000501
            assert abs(float(parts[8])-z+d/2)<0.005001
    print('Cross-checked all subtotal and complete-pass ratios from raw calls in',tag)


if __name__=='__main__':
    if len(sys.argv)>1:
        for tag in sys.argv[1:]:
            audit(tag)
    else:
        unit()
