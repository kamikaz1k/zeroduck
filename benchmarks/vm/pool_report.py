"""Verify changing-request attempts, scratch memory limits and oracle identities."""
from hashlib import sha256
from pathlib import Path
import csv
import sys
from statistics import median
from paired_lists import alternate_oracle
from workload_sweep import BIN,DUCK,TRACES

CAP={'channel-'+k:v for k,v in (('hard',0),('reset',0),('brief',24),('pool',96),
                                 ('nomap',0),('partial',0),('poolnowipe',0),('poolnohide',0),
                                 ('limited',12),('dirty',96))}
LIST='original original ip referer-serial referer prefix campaign titles titles prefix-serial'.split()
NEG=('channel-hitpool','channel-badpool')


def check(tag,rounds):
    assert rounds>=2
    oracle=alternate_oracle(TRACES/'alternate47.log')
    lines=(TRACES/f'{tag}.err').read_text().splitlines()
    names=sorted([*CAP,*NEG])+['duckdb']
    assert len(lines)==len(names)+6+len(NEG)+1+len(CAP)
    for name,line in zip(names,lines[:len(names)],strict=True):
        digest,path=line.split()
        assert Path(path).name==name
        assert sha256((BIN/name).read_bytes()).hexdigest()==digest
        if name=='duckdb':
            assert digest==DUCK
    idx=len(names)
    for key in ('original','titles','ip','prefix','referer','campaign'):
        field='check-'+key
        assert lines[idx].split()==[field,oracle[field],'-']
        idx+=1
    for name in NEG:
        assert lines[idx]==name+' stopped with no acknowledgement'
        idx+=1
    assert lines[idx]=='two replies under a 4 GiB address-space limit'
    idx+=1
    schedule=((name,r,i) for name in CAP for r in range(1,rounds+1) for i in range(len(LIST)))
    data={}
    with (TRACES/f'{tag}.csv').open() as f:
        reader=csv.DictReader(f)
        assert reader.fieldnames=='reader key trial minor major rss_kib vsz_kib'.split()
        for row,(name,r,i) in zip(reader,schedule,strict=True):
            assert (row['reader'],row['key'],int(row['trial']))==(name,'check-'+LIST[i],r)
            values=tuple(int(row[field]) for field in reader.fieldnames[3:])
            minor,major,rss,vsz=values
            assert minor>0 and major>=0 and 0<rss<=(CAP[name]+2)*1024
            data[name,r,i]=values
    base=data['channel-hard',1,0][-1]
    for name in CAP:
        rss=max(obs[2] for (e,r,i),obs in data.items() if name==e)
        areas={obs[3] for (e,r,i),obs in data.items() if name==e}
        assert len(areas)==1
        extra=0 if name in ('channel-hard','channel-nomap','channel-partial',
                            'channel-poolnowipe','channel-poolnohide') else 8*656*1024
        assert abs(areas.pop()-base-extra)<=64
        assert not CAP[name] or rss>2048
        assert name!='channel-dirty' or rss>=96*1024
        assert lines[idx]==f'{name} {rounds*len(LIST)} requests, peak idle RSS {rss} KiB, cap {CAP[name]} MiB'
        idx+=1
    return data


def report(tag,rounds):
    data=check(tag,rounds)
    print('# Reusing small decoder ranges across unrelated requests\n')
    print(f'{len(data):,} requests with answers checked against DuckDB 2.0.1 and the '
          '[archived digests](alternate47.log). Each reader executes the same ten requests '
          f'{rounds} times in a single process. The sequence includes consecutive DISTINCT on '
          'original URL and title, exact IP and campaign counts, and serial and parallel '
          'prefix and substring filters. No timing uses these diagnostic requests.\n')
    print('Every used private mapping is erased except the first 0, 1 or 4 MiB at each of '
          'the three decoder offsets. “Dirty” fills the retained bytes with 0xff between '
          'requests. Checkout and cleanup traps both exited with no acknowledgement. '
          'Two additional serial requests succeeded under a 4 GiB address-space limit '
          'that prevented reservation of the 5,248 MiB pool. '
          'The [reservation checks](pool48-private-reserve.log) exercise both one large '
          'reservation and the eight individual worker mappings. The partial '
          'control forces failure after three successful reservations. '
          'The [fork checks](pool48-fork.log) cover inherited address space, a private '
          'directory reset and fallback after either advice call is refused. '
          'The address map was stable at each acknowledgement with no remaining input '
          'mappings. Virtual address space and resident memory are reported separately.\n')
    print('| Reader | Cap MiB | Added virtual MiB | Peak idle RSS MiB | Minor faults per list | Major faults per list |')
    print('|---|---:|---:|---:|---:|---:|')
    def sums(name,field):
        return [sum(data[name,r,i][field] for i in range(len(LIST))) for r in range(1,rounds+1)]
    for name,cap in CAP.items():
        extra=(data[name,1,0][-1]-data['channel-hard',1,0][-1])/1024
        peak=max(v[2] for (e,r,i),v in data.items() if e==name)/1024
        print(f'| {name} | {cap} | {extra:,.1f} | {peak:.2f} | '
              f'{median(sums(name,0)):,.0f} | {median(sums(name,1)):,.0f} |')
    print('\nMinor faults cover the [children waited for by the coordinator]'
          '(https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). '
          'The coordinator’s own discard and poison writes are outside this count. '
          'Both columns use the median of per-list totals.\n')
    print('| Position | Field | Unmap | Reset | Brief | Pool | Pool minus reset |')
    print('|---:|---|---:|---:|---:|---:|---:|')
    for i,key in enumerate(LIST):
        def sample(name):
            return [data['channel-'+name,r,i][0] for r in range(1,rounds+1)]
        vals=' | '.join(f'{median(sample(k)):,.0f}' for k in ('hard','reset','brief','pool'))
        delta=median(a-b for a,b in zip(sample('pool'),sample('reset'),strict=True))
        print(f'| {i+1} | {key} | {vals} | {delta:+,.0f} |')
    print(f'\n[Measurements]({tag}.csv) · [Inputs and checks]({tag}.err) · '
          '[Script](../../vm/pool_check.sh) · [Packed checks](../../../tests/check_pool.py)')


if __name__=='__main__':
    assert __debug__
    report(sys.argv[1],int(sys.argv[2]))
