"""Build the evidence tables for checked replays, independent of release scoring."""
import argparse
import csv
from pathlib import Path
from statistics import median
from datetime import datetime

if __package__:
    from .retrospective import ROOT, PANELS, results
else:
    from retrospective import ROOT, PANELS, results


def summarize(root, name):
    folder=root/f'history-{name}'
    readings, _=results(folder,name)
    versions, keys=PANELS[name]
    samples=[]
    for side in 'ab':
        with (folder/f'{side}-load.csv').open() as f:
            log=list(csv.DictReader(f))
        assert all(e['order']==side for e in log)
        samples.extend(log)
    load=[float(e['load_1m']) for e in samples]
    start,end=(datetime.fromisoformat(e['utc']) for e in (samples[0],samples[-1]))
    total=sum(len(rows) for cases in readings.values() for rows in cases.values())
    print(f'## {name} · {len(versions)} versions · {total:,} paired timings\n')
    print(f'{start:%Y-%m-%d %H:%M} to {end:%Y-%m-%d %H:%M} UTC. '
          f'One-minute host load ranged from {min(load):.2f} to {max(load):.2f} '
          f'on {samples[0]["cpus"]} logical CPUs.\n')
    print(' · '.join(f'[{label}]({folder.name}/{path})' for label,path in
                     [('Forward','a.txt'),('Reverse','b.txt'),('Forward load','a-load.csv'),
                      ('Reverse load','b-load.csv')])+'\n')
    for key in keys:
        print(f'### {key}\n')
        print('| Build | ZeroLang ms | DuckDB ms | Paired speedup | Forward | Reverse | Wins |')
        print('|---|---:|---:|---:|---:|---:|---:|')
        for v in versions:
            rows=readings[v][key]
            ratios=[r[1]/r[0] for r in rows]
            a,b=ratios[:len(rows)//2],ratios[len(rows)//2:]
            assert len(a)==len(b) and len(a)%2==0
            z,d=[median(r[i] for r in rows) for i in (0,1)]
            print(f'| v{v} | {z:.2f} | {d:.2f} | {median(ratios):.2f}× | '
                  f'{median(a):.2f}× | {median(b):.2f}× | {sum(x>1 for x in ratios)}/{len(rows)} |')
        print()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('panels',choices=PANELS,nargs='+')
    parser.add_argument('--folder',type=Path,default=ROOT/'benchmarks/results/goal')
    args=parser.parse_args()
    assert len(set(args.panels))==len(args.panels)
    print('# Matched archive replays\n')
    print('[Dashboard](../../../PROGRESS.html) · [Method and original campaigns](history.md)\n')
    print('The two time columns use separate medians. Speedup is the median of '
          'DuckDB time divided by ZeroLang time within each measured round. '
          'The reverse pass visits both versions and queries in the opposite order. '
          'Wins count rounds where ZeroLang finished first. All runs include output, '
          'exclude a warmup and verify the result after timing.\n')
    for panel in args.panels:
        summarize(args.folder,panel)


if __name__=='__main__':
    main()
