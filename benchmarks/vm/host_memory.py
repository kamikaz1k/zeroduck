"""Record system-wide macOS memory counters outside a timed guest command."""
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys
from host_trace import record


def parse(stats):
    page=int(re.search(r'page size of (\d+) bytes',stats)[1])
    lines=dict(re.findall(r'^([^:\n]+):\s+(\d+)\.',stats,re.M))
    assert page>0 and not page&(page-1)
    return page,{k:int(lines[k]) for k in ('Swapins','Swapouts','Pageins','Pageouts',
                                           'Compressions','Decompressions')}


def snapshot(output):
    text=subprocess.check_output(['/usr/bin/vm_stat'],text=True)
    value=parse(text)
    with output.open('x') as f:
        print(datetime.now(timezone.utc).isoformat(),file=f)
        print(text,file=f)
    return value


def summary(paths):
    print('## Host paging during complete benchmark orders\n')
    print('System-wide changes in macOS VM counters in MiB of pages. '
          'They include all other applications and the guest. '
          'Compressed pages use their original page size. These counts '
          'cannot identify an individual engine or physical disk traffic. '
          'No measurements were removed or adjusted.\n')
    print('| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |')
    print('|---|---:|---:|---:|---:|---:|---:|---|')
    for p in paths:
        start,end=files(p)
        size,before=parse(start.read_text())
        end_size,after=parse(end.read_text())
        assert size==end_size and all(after[k]>=v for k,v in before.items())
        delta=' | '.join(f'{(after[k]-v)*size/(1<<20):,.0f}' for k,v in before.items())
        print(f'| [{p.stem}]({p.name}) | {delta} | [Before]({start.name}) · [After]({end.name}) |')


def files(path):
    return tuple(path.with_name(path.stem+'-'+n+'.txt') for n in ('start','end'))


def main(args):
    if args[0]=='--summary':
        summary(list(map(Path,args[1:])))
        return 0
    path=Path(args[0])
    start,end=files(path)
    assert not path.exists() and not start.exists() and not end.exists()
    snapshot(start)
    try:
        return record(path,args[1],args[2:])
    finally:
        snapshot(end)


if __name__=='__main__':
    raise SystemExit(main(sys.argv[1:]))
