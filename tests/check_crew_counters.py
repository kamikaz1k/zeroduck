"""Exercise the exact shell sampler against incomplete cumulative snapshots."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT=Path('benchmarks/vm')


def test(session):
    driver=(ROOT/('request_sweep.sh' if session else 'crew_sweep.sh')).read_text()
    name='resources' if session else 'sample'
    start=driver.index(name+'() {')
    sample=driver[start:driver.index('\n}',start)+2]
    assert driver.count('      '+name+'\n')==2
    assert name not in driver[driver.index('      start=$stamp'):driver.index('elapsed=$((stamp-start))')]
    assert 'clock_' not in sample
    # Only the file paths change. The counter parser and retry boundaries use
    # the same shell code as the guest.
    text=sample.replace('/sys/fs/cgroup/','./').replace('./memory.stat','./memory.$attempt')
    key='kern' if session else 'kernel'
    command=('set -euo pipefail\nitem=case r=2 e=trial engine=trial query_id=case faults=100 major=5\n'+
             text+'\n'+name+'\necho "$faults $major $cpu $'+key+' $io"\n')
    with TemporaryDirectory() as tmp:
        path=Path(tmp)
        (path/'io.stat').write_text('1:0 wbytes=400 rbytes=304\n2:0 rbytes=9\n')
        (path/'cpu.stat').write_text('usage_usec 85\nsystem_usec 23\nthrottled_usec 0\n')
        current='pgfault 115\npgmajfault 6\n'
        for bad in ('','pgfault 114\n','pgmajfault 5\n','pgfault 99\npgmajfault 6\n',
                    'pgfault 110\npgmajfault 4\n','pgfault bogus\npgmajfault 6\n'):
            for failures in range(5):
                for i in range(1,5):
                    (path/f'memory.{i}').write_text(bad if i<=failures else current)
                r=subprocess.run(['bash','-c',command],cwd=tmp,capture_output=True,text=True)
                assert r.stderr.count('retry')==failures, r
                if failures==4:
                    assert r.returncode and not r.stdout,r
                else:
                    assert r.returncode==0 and r.stdout.strip()=='115 6 85 23 313',r
    print(name,'passed 30 full, partial, stale, invalid and missing counter cases')


if __name__=='__main__':
    assert __debug__
    test(False)
    test(True)
