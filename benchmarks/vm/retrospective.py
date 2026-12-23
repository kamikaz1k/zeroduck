"""Replay archived ZeroLang readers under one present-day clock and DuckDB."""
import argparse
import csv
import hashlib
from pathlib import Path
import subprocess

if __package__:
    from .goal_report import load
    from .host_trace import record
else:
    from goal_report import load
    from host_trace import record

ROOT = Path(__file__).resolve().parents[2]
DUCK = 'd889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627'
TIMER = '925ead931c4c2dab5dec8f7093ce171223e6786fb0d9a1eceba0ecd06d3b9bf0'
# v6 is intentionally kept only as a failing memory-layout fixture.
READERS = [i for i in range(1,46) if i != 6]
# Predeclare checkpoints for the longer queries, including the first
# distinct implementation and releases either side of the VM change.
SAMPLES = [20,22,24,26,28,30,31,32,34,36,37,38,40,42,44,45]
# Grouped DISTINCT arrived in v20, composite counts in v27 and chained
# filters in v29. Freeze the full-scale subset before measuring it.
GROUP_SAMPLES = [20,24,27,29,31,32,34,36,38,40,42,43,44,45,46,47]
# Fixed checkpoints for the costly full URL scan. The three other byte
# predicates use the projected eight-shard suite files throughout.
# String predicates arrived in v15. The six exact COUNT(*) commands
# first work in v18. Older readers rejected them in the untimed check.
URL_SAMPLES = [18,20,24,27,29,31,32,34,36,38,40,42,43,44,45,46,47]
PANELS = {'taxi': (READERS, ['archive-taxi']),
          'click8': (list(range(20,46)), ['users8','phrases8','top8']),
          'full100': (SAMPLES, ['users100','phrases100','top100']),
          'grouped8': (list(range(20,48)), ['report-Q9-8','report-Q11-8','report-Q14-8']),
          'composite8': (list(range(27,48)), ['report-Q15-8']),
          'grouped100': (GROUP_SAMPLES, ['report-Q9-100','report-Q11-100','report-Q14-100']),
          'composite100': ([v for v in GROUP_SAMPLES if v >= 27], ['report-Q15-100']),
          'filtered100': (list(range(29,48)), ['original37','original38']),
          'measures': ([i for i in range(3,48) if i!=6], ['taxi','regions','lineitem']),
          'advertising': (list(range(18,48)), ['adcount','adgroups']),
          'strings': (list(range(18,48)), ['URL','Title','MobilePhoneModel']),
          'substring': (URL_SAMPLES, ['google100']),
          'release46': ([46], ['archive-taxi','users8','phrases8','top8',
                               'users100','phrases100','top100']),
          'release47': ([47], ['archive-taxi','users8','phrases8','top8',
                               'users100','phrases100','top100'])}


def reader(i):
    return ROOT / ('experiments/byte-v15.hex' if i==15 else f'engine/table-v{i}.hex')


def digest(i):
    h = hashlib.sha256()
    for line in reader(i).read_text().splitlines():
        h.update(bytes.fromhex(line.partition(';')[0]))
    return h.hexdigest()


def pack(versions):
    dest = ROOT/'.build/runtime-bin'
    dest.mkdir(parents=True,exist_ok=True)
    for i in versions:
        target = dest/f'archive-v{i}'
        subprocess.run([ROOT/'.tools/zero','pack','--file',reader(i),
                        '--out',target,'--executable'],check=True,stdout=subprocess.DEVNULL)
        assert hashlib.sha256(target.read_bytes()).hexdigest() == digest(i)


def results(folder,panel):
    versions, keys = PANELS[panel]
    checks = {}
    out = {}
    for letter, order in [('a',versions),('b',versions[::-1])]:
        log = folder/f'{letter}-load.csv'
        with log.open() as f:
            host = list(csv.DictReader(f))
        assert host[0]['point']=='start' and host[-1]['point']=='finish'
        for i in order:
            src = folder/f'{letter}-v{i}.csv'
            cases, hashes, bins = load(src, 'table', True)
            assert bins == (digest(i),DUCK,digest(i),TIMER), src
            assert list(cases)==(keys if letter=='a' else keys[::-1]), src
            for k,rows in cases.items():
                assert checks.setdefault(k,hashes[k])==hashes[k], (k,src)
                out.setdefault(i,{}).setdefault(k,[]).extend(rows)
    if panel=='taxi':
        assert checks['archive-taxi']==hashlib.sha256(b'6805040,12578090197,6805040\n').hexdigest()
    counts = {len(rows) for cases in out.values() for rows in cases.values()}
    assert len(counts)==1 and min(counts)>=4
    return out, checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('panel', choices=PANELS)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--rounds', type=int, default=6, help='even number per direction')
    parser.add_argument('--verify-only',action='store_true')
    args = parser.parse_args()
    versions, keys = PANELS[args.panel]
    folder = args.folder
    if not args.verify_only:
        assert args.rounds>=2 and args.rounds%2==0
        folder.mkdir(parents=True,exist_ok=False)
        pack(versions)
        for letter, order in [('a',versions),('b',versions[::-1])]:
            command = [str(ROOT/'benchmarks/vm/guests.sh'),'apple','env',
                       f'ROUNDS={args.rounds}', 'CASES='+' '.join(keys if letter=='a' else keys[::-1]),
                       'bash','-ec', """
for version; do
  echo "BEGIN $version"
  BASELINE="archive-v$version" bash /scripts/vm/scan_trials.sh apple 2>&1
  echo "END $version"
done
""", 'history', *map(str,order)]
            stream = folder/f'{letter}.txt'
            with stream.open('w') as target:
                rc = record(folder/f'{letter}-load.csv',letter,command,stdout=target)
            lines = iter(stream.read_text().splitlines())
            if rc:
                raise RuntimeError(f'guest exited {rc}, see {stream}')
            for i in order:
                assert next(lines)==f'BEGIN {i}'
                with (folder/f'{letter}-v{i}.csv').open('w') as data, (folder/f'{letter}-v{i}.log').open('w') as log:
                    for line in lines:
                        if line==f'END {i}':
                            break
                        print(line,file=data if line.partition(',')[0] in ['case',*keys] else log)
                    else:
                        raise ValueError(f'Truncated history for v{i}')
            assert not list(lines)
            print(f'{letter} complete',flush=True)
    out, checks = results(folder,args.panel)
    print(len(out),'readers',len(checks),'queries',len(out[versions[0]][keys[0]]),'pairs each')


if __name__=='__main__':
    main()
