"""Report two-engine full sweeps separately from the three-engine comparison."""
from collections import defaultdict
import csv
from pathlib import Path
import re
from statistics import geometric_mean,median
import subprocess
import sys

from control_distance import score
from goal_io import usage
from goal_report import SUITE,EXPANDED
from workload_sweep import VM, TRACES

FIELDS=('us','cpu_us','read_bytes','major')
MIB=2**20


def collect(tag):
    assert re.fullmatch('[a-zA-Z0-9-]+',tag)
    reader,n,*keys=(TRACES/(tag+'-config.txt')).read_text().split()
    assert keys==list(EXPANDED)
    n=int(n)
    assert n>0 and n%2==0
    audit=[sys.executable,VM/'workload_sweep.py',tag,reader,'--audit','--rounds',str(n)]
    subprocess.run(audit,stdout=subprocess.DEVNULL,check=True)
    records=[]
    for side in 'ab':
        path=TRACES/f'{tag}-{side}.csv'
        resource=list(usage(path))
        with path.open() as f:
            full=list(csv.DictReader(f))
        assert len(full)==(n+1)*len(keys)*2 and len(resource)==n*len(keys)*2
        previous=full[len(keys)*2-1]['engine']
        assert previous=='duck'
        for block in range(n):
            calls=resource[block*len(keys)*2:(block+1)*len(keys)*2]
            parts={}
            for seat in (0,1):
                rows=calls[len(keys)*seat:len(keys)*(seat+1)]
                engine=rows[0]['engine']
                # Seat zero follows a complete list on this engine.
                # Seat one immediately follows the competing engine.
                assert (engine==previous)==(seat==0)
                assert all(r['engine']==engine and int(r['position'])==seat and
                           int(r['round'])==block+1 for r in rows)
                assert [r['case'] for r in rows]==keys[::1 if side=='a' else -1]
                parts[engine]={r['case']:tuple(int(r[k]) for k in FIELDS) for r in rows}
                previous=engine
            assert set(parts)=={'table','duck'}
            timing={key:tuple(parts[engine][key][0] for engine in ('table','duck')) for key in keys}
            records.append(dict(side=side,first=next(iter(parts)),timing=timing,parts=parts))
    assert sum(rec['first']=='table' for rec in records)==n
    return reader,records


def check_scores(rows,keys):
    # Calculate by engine first as a second check against per-query pairs.
    times=score([r['timing'] for r in rows],keys)
    values=[[[r['parts'][name][k][0] for k in keys] for r in rows] for name in ('table','duck')]
    a,b=values
    z,d=[sum(median(col) for col in zip(*side,strict=True))/1000 for side in values]
    ratios=[sum(y)/sum(x) for x,y in zip(a,b,strict=True)]
    geo=geometric_mean(median(y/x for x,y in zip(za,db,strict=True))
                       for za,db in zip(zip(*a,strict=True),zip(*b,strict=True),strict=True))
    assert times['hit']==sum(x>=2 for x in ratios)
    assert times['n']==len(rows) and median(ratios)==times['r']
    assert times['z']==z and times['d']==d and times['g']==geo
    return times


def print_result(name,group,rows,keys):
    v=check_scores(rows,keys)
    print(f"| {name} | {group} | {v['g']:.3f}× | {v['s']:.3f}× | {v['z']:,.1f} | "
          f"{v['d']:,.1f} | {v['gap']:+.1f} | {v['r']:.3f}× | {v['hit']}/{v['n']} | {v['need']:.1%} |")


def by_seat(rows):
    for subject in ('table','duck'):
        for repeat in (True,False):
            selected=[r for r in rows if (r['first']==subject)==repeat]
            assert len(selected)*2==len(rows)
            vals=[tuple(sum(key[i] for key in r['parts'][subject].values())
                        for i in range(len(FIELDS))) for r in selected]
            wall,cpu,io,major=[median(col) for col in zip(*vals,strict=True)]
            yield (subject,'Same' if repeat else 'Other',len(vals),wall/1000,cpu/1000,io/MIB,major)


def report(tags):
    assert tags and len(tags)==len(set(tags))
    groups=defaultdict(list)
    print('# Two engines on complete analytical passes\n')
    print('Each comparison has one ZeroLang reader and DuckDB 2.0.1 on the same eight '
          'Apple VM CPUs. A fresh reader runs each query and the DuckDB process persists '
          'through each direction. Every measured pass appears, including guest reads. '
          'The warmup in each direction checks answers and sets the initial ordering. '
          'All output and timing audits are rerun before calculating the table.\n')
    print('Speeds compare each reader to the DuckDB timings in that study. Each suite '
          'has its own paired DuckDB observations. The different ZeroLang builds '
          'did not execute in the same rounds. The original 14 and the four additions '
          'are subsets of a full pass. A positive gap means excess milliseconds over '
          'half of DuckDB by summed medians. The time cut applies to the median pass ratio.\n')
    header=('| Reader | Subset | Geometric | Summed | ZeroLang ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut |\n'
            '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    print(header)
    for tag in tags:
        reader,rows=collect(tag)
        groups[reader].extend(rows)
        print_result(f'[{reader} · {tag}]({tag}.md)','All',rows,list(EXPANDED))
    print('\n## Pooled by reader\n')
    print(header)
    for reader,rows in groups.items():
        for label,subset in (('All',rows),('Forward',[r for r in rows if r['side']=='a']),
                             ('Reverse',[r for r in rows if r['side']=='b']),
                             ('ZeroLang first',[r for r in rows if r['first']=='table']),
                             ('DuckDB first',[r for r in rows if r['first']=='duck'])):
            print_result(reader,label,subset,list(EXPANDED))
        for label,keys in (('Original 14',list(SUITE)),
                           ('Added four',[k for k in EXPANDED if k not in SUITE])):
            print_result(reader,label,rows,keys)
    print('\n## Which engine ran the preceding list?\n')
    print('Each pass reverses the previous engine order. The first engine follows its '
          'own list. The second engine follows its competitor. These are medians '
          'of separate sets of passes. Counters include the rest of the guest. Guest '
          'reads may be served by the host cache.\n')
    print('| Study reader | Engine | Preceding | Passes | Wall ms | CPU ms | Guest MiB | Major faults |')
    print('|---|---|---|---:|---:|---:|---:|---:|')
    for reader,rows in groups.items():
        for engine,prior,count,wall,cpu,io,faults in by_seat(rows):
            name='DuckDB' if engine=='duck' else 'ZeroLang'
            print(f'| {reader} | {name} | {prior} | {count} | {wall:,.1f} | {cpu:,.1f} | {io:,.1f} | {faults:,.1f} |')
    for reader,rows in groups.items():
        print(f'\n## {reader} query budgets\n')
        print(header)
        for key in sorted(EXPANDED,key=lambda k:-score([r['timing'] for r in rows],[k])['gap']):
            print_result(reader,EXPANDED[key],rows,[key])
    print('\n[Audit and calculation](../../vm/solo_summary.py)')


if __name__=='__main__':
    assert __debug__
    report(sys.argv[1:])
