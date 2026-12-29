"""One empty, reusable staging inode per simultaneous guest input.

Each guest open still sees a fresh, exclusive request path. A slot is
truncated after the synchronous guest reply, then removed from that request.
The backing file exists only for this one local benchmark server's lifetime.
"""
from contextlib import ExitStack,contextmanager
from threading import Lock
import os,tempfile
from pathlib import Path
from common import SHARED

class Scratch:
    def __init__(self,count,*,move=False):
        self.move=move
        if not 1<=count<=256:raise ValueError('invalid staging width')
        self.count=count
        self.lock=Lock()
        self.files={}
        self.busy=set()
        self.stack=ExitStack()
        self.directory=None
        self.closed=False

    def __enter__(self):return self

    def __exit__(self,*args):
        with self.lock:
            if self.busy:raise RuntimeError('staging files in use')
            self.closed=True
            self.stack.close()

    @contextmanager
    def lease(self,slot,path):
        if not 0<=slot<self.count:raise ValueError('invalid file number')
        with self.lock:
            if self.closed or slot in self.busy:raise RuntimeError('unavailable staging slot')
            if self.directory is None:
                base=SHARED/'project'
                base.mkdir(exist_ok=True,parents=True)
                self.directory=Path(tempfile.mkdtemp(prefix='.scratch-',dir=base))
                self.stack.callback(self.directory.rmdir)
            if slot not in self.files:
                p=self.directory/str(slot)
                fd=os.open(p,os.O_EXCL|os.O_CREAT|os.O_WRONLY,0o600)
                self.stack.callback(p.unlink)
                self.stack.callback(os.close,fd)
                self.files[slot]=p,fd
            p,fd=self.files[slot]
            stat=os.fstat(fd)
            if stat.st_size or stat.st_nlink!=1:raise RuntimeError('dirty staging slot')
            if self.move:
                # Only for a fresh per-query directory exclusively reserved by
                # the adapter, mode 0700. Moving its parent would let virtiofs
                # reuse a cached child length from a previous query.
                if os.path.lexists(path):raise FileExistsError(path)
                os.rename(p,path)
            else:os.link(p,path)
            self.busy.add(slot)
        try:
            yield fd
        finally:
            try:os.ftruncate(fd,0)
            finally:
                try:
                    if self.move:os.rename(path,p)
                    else:path.unlink()
                finally:
                    with self.lock:self.busy.remove(slot)
