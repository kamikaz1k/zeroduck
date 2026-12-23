"""Check the identity of queries, advice state and child faults after intervening work."""
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys
from paired_lists import ALTERNATE, alternate_oracle
from workload_sweep import BIN, DUCK, TRACES

READERS=tuple('channel-'+k for k in ('hard','keys','advice','idle','denied','unavailable'))
KEYS=('check-original','check-titles')
STEPS=('none','check-ip','check-prefix-serial','check-prefix','check-referer-serial','check-referer')


def checked(tag,repeats):
    oracle=alternate_oracle(TRACES/'alternate47.log')
    lines=[line.split() for line in (TRACES/(tag+'.err')).read_text().splitlines()]
    names=sorted(READERS)+['duckdb']
    assert [Path(p).name for h,p in lines[:7]]==names
    assert [h for h,p in lines[:7]]==[sha256((BIN/e).read_bytes()).hexdigest() for e in names]
    assert lines[6][0]==DUCK
    assert lines[7:]==[[k,oracle[k],'-'] for k in (*KEYS,'check-ip','check-prefix','check-referer')]
    schedule=((e,k,r,q) for e in READERS for k in KEYS for r in range(1,repeats+1)
              for q in STEPS[::1 if r%2 else -1])
    data={}
    with (TRACES/(tag+'.csv')).open() as src:
        for row, pos in zip(csv.DictReader(src),schedule,strict=True):
            assert pos==(row['reader'],row['key'],int(row['trial']),row['intervening'])
            who=pos[0]
            vals=[int(row[k]) for k in ('minor','major','user_ticks','kernel_ticks','rss_kib','excluded_kib','hz')]
            minor,major,user,kernel,rss,excluded,hz=vals
            assert min(vals)>=0 and hz>0 and minor>0 and pos not in data
            assert excluded==(1284*1024 if who=='channel-idle' else 0)
            if who in ('channel-denied','channel-hard'):
                assert 0<rss<8192
            else:
                assert rss>131072
            data[pos]=(minor,major,user/hz*1000,kernel/hz*1000,rss/1024)
    return data


def report(tag,repeats):
    data=checked(tag,repeats)
    print('# Does a different query change the cost of writing the same keys?\n')
    print(f'All {len(data)} measured DISTINCT answers, all priming calls and all intervening '
          'queries matched DuckDB. Every request revisits the same eight original shards. '
          'Each reader has an independent coordinator. The URL and title tests use the same '
          'session in that order. The table reports median minor faults on the returning '
          'DISTINCT request only, summed over waited-for children. Kernel time uses clock '
          f'ticks and sessions have {repeats} rounds. The order reverses on even rounds. '
          'The serial and parallel string filters use identical inputs and predicates. '
          'There are no latency measurements in this diagnostic.\n')
    print('Hard discards all storage. Keys keeps private records. Advice requests normal '
          'inheritance going in and out. Idle excludes the unused mapping from separate '
          'address spaces and restores normal inheritance before publication. Denied '
          'forces a failed restore and falls back to the original map. Unavailable '
          'forces a rejected exclusion request. The [memory flags](https://man7.org/linux/man-pages/man5/proc_pid_smaps.5.html) '
          'are checked after every measured reply. Only Idle excluded 1,284 MiB of virtual '
          'space, with a smaller resident portion. The count uses '
          '[waited-for child faults](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html).\n')
    print(f'[Process readings]({tag}.csv) · [Answer checks]({tag}.err) · [Packed checks](../../../tests/check_idle.py)\n')
    print('| Reader | Next DISTINCT | None | Distinct IP | Prefix serial | Parallel | Contains serial | Parallel | RSS MiB |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
    def obs(e,k,q,i=0):
        return [data[e,k,r,q][i] for r in range(1,repeats+1)]
    for e in READERS:
        for k in KEYS:
            rss=median(sum((obs(e,k,q,4) for q in STEPS),[]))
            print(f'| {e} | {ALTERNATE[k]} | '+' | '.join(f'{median(obs(e,k,q)):,.0f}' for q in STEPS)+f' | {rss:.2f} |')
    print('\n## Paired effect on the next DISTINCT query\n')
    print('Each value subtracts the observation after the serial filter from '
          'the same round after the parallel filter, taking the median across both '
          'filters and all rounds. Positive values mean the next query did more work. '
          'Kernel CPU is summed over workers, so it may exceed wall time.\n')
    print('| Reader | Field | Pairs | More minor faults | Median extra minor | Extra major | Extra kernel ms |')
    print('|---|---|---:|---:|---:|---:|---:|')
    for e in READERS:
        for k in KEYS:
            def difference(i):
                return [a-b for q in ('check-prefix','check-referer')
                        for a,b in zip(obs(e,k,q,i),obs(e,k,q+'-serial',i),strict=True)]
            x=difference(0)
            print(f'| {e} | {ALTERNATE[k]} | {len(x)} | {sum(v>0 for v in x)} | '
                  f'{median(x):+,.0f} | {median(difference(1)):+,.0f} | {median(difference(3)):+.2f} |')


if __name__=='__main__':
    assert __debug__
    report(sys.argv[1],int(sys.argv[2]))
