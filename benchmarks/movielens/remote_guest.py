"""Unprivileged guest IPC. SQL, index creation and probing use pinned images."""
from contextlib import contextmanager
from hashlib import sha256
import selectors, subprocess, struct, time

COMMAND=['container','exec','-i','zerolang-parquet','taskset','-c','0-3',
         'bash','/scripts/movielens/remote.sh']

def build(folder,kind,expected):
    start=time.perf_counter_ns()
    with (folder/'vectors').open('xb') as out:
        subprocess.run(COMMAND+[folder.name,kind,'build'],stdin=subprocess.DEVNULL,
                       stdout=out,timeout=120,check=True)
    elapsed=time.perf_counter_ns()-start
    with (folder/'vectors').open('rb') as f:
        for sha in expected:
            n,=struct.unpack('<I',f.read(4))
            assert 4<=n<=524292 and n%4==0
            assert sha256(f.read(n)).hexdigest()==sha
        assert not f.read(1)
    return dict(vectors=len(expected),bytes=(folder/'vectors').stat().st_size,build_ns=elapsed)

@contextmanager
def guest(folder,kind,count):
    with subprocess.Popen(COMMAND+[folder.name,kind],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        def exchange(cmd=None):
            if cmd:
                proc.stdin.write((cmd+'\n').encode())
                proc.stdin.flush()
            with selectors.DefaultSelector() as sel:
                sel.register(proc.stdout,selectors.EVENT_READ)
                if not sel.select(90):raise TimeoutError('guest did not respond')
            row=proc.stdout.readline(256)
            if not row.endswith(b'\n'):raise ValueError('guest command failed')
            fields=row.decode('ascii').split()
            if cmd and cmd.startswith('U E '):
                assert fields[0]=='indexed' and 4<=int(fields[-1])<=524292
                raw=proc.stdout.read(int(fields[-1]))
                assert len(raw)==int(fields[-1]) and raw[:4]==b'ZDK1'
                return fields,raw
            return fields
        try:
            assert exchange()==['ready',str(count)]
            yield exchange
        finally:
            if proc.poll() is None:
                try:
                    proc.stdin.write(b'X\n')
                    proc.stdin.close()
                    proc.wait(timeout=15)
                except (BrokenPipeError,subprocess.TimeoutExpired):
                    proc.terminate()
                    proc.wait(timeout=10)
        assert proc.returncode==0

def install(exchange,case,known):
    assert exchange('P %d %d %s'%(len(case.active),known,' '.join(map(str,case.active))))==['pinned']

def route(exchange,case,known):
    reply,bits,ns=exchange('R '+str(case.key))
    full=(1<<len(case.active))-1
    assert reply=='mask' and int(bits)==(case.hit|(full^known))
    return int(bits) or full,int(ns)
