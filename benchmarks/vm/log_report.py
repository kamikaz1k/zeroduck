"""Check every shared-log control and summarize idle memory and child faults."""
from hashlib import sha256
from pathlib import Path
import csv
from statistics import median
from paired_lists import alternate_oracle
from goal_report import load
from workload_sweep import TRACES, BIN, REFERENCE, DUCK

LARGE=('idle','wipe','punch','log','poison')
SUFFIXES=(*LARGE[:-1],'nolog','fallbacklog','tightlog','forklog','deniedlog','poison')
READERS=['channel-'+n for n in SUFFIXES]
NEG=('channel-hitlog','channel-badlog')
BASE=('hot','check-os','check-agent','check-source','check-language','check-campaign',
      'wide','spike','check-os','hot')
SOURCE=TRACES/'log48-check.csv'


def validate():
    _,official,_=load(REFERENCE,'table',True)
    oracle=alternate_oracle(TRACES/'alternate47.log')
    oracle['report-Q9-100']=official['report-Q9-100']
    patterns={'wide':'wide users +#d ','hot':'hot distinct +#d ','spike':'hot spike +#d '}
    fan=(TRACES/'blendhelper48-fan.log').read_text().splitlines()
    for name,start in patterns.items():
        oracle[name],=[line.split()[-2] for line in fan if line.startswith(start) and line.endswith('  -')]
        assert len(oracle[name])==64
    lines=SOURCE.with_suffix('.err').read_text().splitlines()
    expected=sorted([*READERS,*NEG])+['duckdb']
    for i,reader in enumerate(expected):
        key,file=lines[i].split()
        assert Path(file).name==reader
        assert key==sha256((BIN/reader).read_bytes()).hexdigest()
        if reader=='duckdb':
            assert key==DUCK
    i=len(expected)
    for name in ('hot','wide','spike','check-os','check-agent','check-language',
                 'check-source','check-campaign','report-Q9-100'):
        key,n,digest,count=lines[i].split()
        assert key=='oracle' and n==name and digest==oracle[name] and int(count)>0
        i+=1
    for reader in NEG:
        assert lines[i]==reader+' stopped without acknowledgement'
        i+=1
    data={}
    with SOURCE.open() as f:
        stream=csv.DictReader(f)
        assert stream.fieldnames=='reader schedule key step minor major rss_kib shared_kib virtual_kib'.split()
        for reader,suffix in zip(READERS,SUFFIXES,strict=True):
            keys=BASE+(('report-Q9-100','check-os') if suffix in LARGE else ())
            step=0
            sizes=set()
            for schedule in ('+','^'):
                for key in keys:
                    row=next(stream)
                    assert (row['reader'],row['schedule'],row['key'],int(row['step']))==(reader,schedule,key,step)
                    values=tuple(int(row[k]) for k in stream.fieldnames[4:])
                    minor,major,rss,held,size=values
                    assert minor>0 and major>=0 and size>=rss>=held>=0
                    assert held<=512*1024
                    assert (held>0)==(suffix in ('log','poison','tightlog','forklog'))
                    if suffix=='poison':
                        assert held==512*1024
                    if suffix=='log' and key=='report-Q9-100':
                        assert held>=300*1024
                    sizes.add(size)
                    data[reader,schedule,step%len(keys)]=values
                    step+=1
            assert lines[i]==f'{reader} {step} matched, then stopped on damage'
            i+=1
            assert len(sizes)==1
        assert next(stream,None) is None
    assert i==len(lines)
    base=data['channel-idle','+',0][-1]
    for reader,suffix in zip(READERS,SUFFIXES,strict=True):
        size=data[reader,'+',0][-1]
        extra=0 if suffix in ('idle','wipe','nolog') else 520*1024
        assert abs(size-base-extra)<=64
    return data


def report():
    data=validate()
    print('# Grouped DISTINCT scratch between requests\n')
    print(f'All {len(data)} valid calls across ten ZeroLang variants and two schedules '
          'matched DuckDB 2.0.1. The input set includes integer and byte groups, '
          'a naturally full partition, a forced one-block limit, separate worker '
          'address spaces, and a missing partition log. Every reader then stopped '
          'on late damage before a further valid command. Two additional readers '
          'stopped at checkout or cleanup without acknowledging the first command.\n')
    print('The log has 64 partitions of 8 MiB, with 8 MiB for metadata. '
          'Each successful reservation clears all 4 KiB before appending. '
          'The poison control fills the 512 MiB log with 0xff before any request. '
          'The punch control removes the whole mapping’s backing data on return. '
          'The retained version removes the metadata region only. These readers '
          'serve one trusted client. See the [memory map](../../../engine/MEMORY.md).\n')
    print('Each row reports the largest resident size observed between calls. '
          'The virtual column compares with the idle reader. '
          'The last two columns give [child minor faults](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html) '
          'on the full Q9 when it runs. Both calls share a process, with the shorter '
          'list repeated before each. Other queries may have warmed some pages. '
          'These are diagnostic samples, separate from elapsed-time measurements.\n')
    print('| Reader | Calls | Virtual Δ MiB | Peak idle MiB | Peak log MiB | Q9 first | Q9 second |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for reader,suffix in zip(READERS,SUFFIXES,strict=True):
        rows=[r for (e,_,_),r in data.items() if e==reader]
        extra=rows[0][-1]-data['channel-idle','+',0][-1]
        q9=[f'{data[reader,s,10][0]:,}' if suffix in LARGE else '—' for s in ('+','^')]
        print(f'| {reader} | {len(rows)} | {extra/1024:+.2f} | {max(r[2] for r in rows)/1024:.2f} | '
              f'{max(r[3] for r in rows)/1024:.2f} | {q9[0]} | {q9[1]} |')
    print('\n## Minor faults by position in each list\n')
    print('Medians of the two schedules. Only the four timed variants are shown.\n')
    print('| Position | Query | Idle | Clear blocks | Discard | Retain |')
    print('|---:|---|---:|---:|---:|---:|')
    for i,k in enumerate((*BASE,'report-Q9-100','check-os')):
        ns=[median(data['channel-'+r,s,i][0] for s in '+^') for r in LARGE[:-1]]
        print(f'| {i+1} | {k} | '+' | '.join(f'{v:,.1f}' for v in ns)+' |')
    print('\n[Raw calls](log48-check.csv) · [Answers](log48-check.err) · '
          '[Guest checks](../../vm/log_check.sh) · [Layout tests](../../../tests/check_channel_log.py)')


if __name__=='__main__':
    assert __debug__
    report()
