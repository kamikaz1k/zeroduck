"""Read actual guest lengths *before* opening a series of changing files.

The rejected parent-rename arm is a reproducer only. Its statistics never
qualify a SQL path for service. Keep raw file names and data out of results.
"""
from contextlib import ExitStack
from hashlib import sha256
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
import argparse,os,subprocess
from common import WORK,SHARED,step,write
from scratch import Scratch

def verify(kind,rounds=96):
    root=SHARED/'project'
    root.mkdir(exist_ok=True,parents=True)
    rng=Random(3301)
    entries=[]
    ids=set()
    with TemporaryDirectory(prefix='vfs-',dir=root) as tmp,Scratch(1,move=kind=='move') as slots:
        folder=Path(tmp)
        # POSIX stat and read can disagree for a reused virtiofs dentry.
        # Force a separate stat first, prior to opening the file.
        code='cd /inputs/census/project/'+folder.name+''' && while read -r name; do
        stat -c "%s %i" "$name" || exit 1
        sha256sum "$name" || exit 1
        done'''
        with subprocess.Popen(['container','exec','-i','zerolang-parquet','bash','-c',code],
                               stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
            prior=None
            for i in range(rounds):
                n=(1935,1935,4021,2007,4124,4001,65536,2048)[i%8]
                raw=rng.randbytes(n)
                d=folder/('q'+str(i))
                path=d/'0000.parquet'
                with ExitStack() as cleanup:
                    if kind=='parent' and prior:
                        prior.rename(d)
                        fd=cleanup.enter_context(path.open('wb')).fileno()
                    else:
                        d.mkdir(mode=0o700)
                        if kind in ('link','move'):
                            fd=cleanup.enter_context(slots.lease(0,path))
                        else:fd=cleanup.enter_context(path.open('xb')).fileno()
                    if os.pwrite(fd,raw,0)!=len(raw):raise OSError('short staging write')
                    proc.stdin.write((str(path.relative_to(folder))+'\n').encode())
                    proc.stdin.flush()
                    size,ino=map(int,proc.stdout.readline().split())
                    actual=proc.stdout.readline().split()[0].decode()
                    entries.append([n,size,actual==sha256(raw).hexdigest()])
                    ids.add(ino)
                    os.ftruncate(fd,0)
                prior=d
            proc.stdin.close()
            assert proc.wait(timeout=30)==0
    print(kind,'sizes',sum(n==a for n,a,b in entries),'contents',sum(b for n,a,b in entries),
          'of',len(entries),'inodes',len(ids),flush=True)
    if kind!='parent':
        assert all(n==a and b for n,a,b in entries)
        assert len(ids)==(rounds if kind=='fresh' else 1)
    return dict(kind=kind,rows=entries,inodes=len(ids))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--save',action='store_true')
    args=parser.parse_args()
    target=WORK/'guard'/'slots.json'
    if args.save and target.exists():raise FileExistsError(target)
    step('Checking guest-visible lengths and contents on changing files')
    result=[verify(k) for k in ('fresh','link','move','parent')]
    if args.save:write(target,result)
