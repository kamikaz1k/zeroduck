"""Opt-in restart on the same trusted, single-writer POSIX volume.

Only the coordinator opens this directory. Immutable files precede the
atomic head replacement. Anything the head doesn't reference is ignored
after a crash, but still counts against the per-job storage limit.
"""

import fcntl
import os
import shutil
import stat
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from threading import RLock

from journal import document
from objects import CAP, Conflict
from r2_pages import MIB, check, digest, hexword, integer

MAX_BYTES = 1024 * MIB
RESERVE = 1024 * MIB
HEADER = 32


class Attached:
    def __init__(self, path, *, resume=False, limit=MAX_BYTES):
        self.path = Path(path)
        self.resume = resume
        self.limit = integer(limit, 1, MAX_BYTES)
        self.mutex = RLock()
        self.meter = defaultdict(Counter)
        self.lock = self.folder = self.job = None

    def __enter__(self):
        if not self.resume:
            self.path.mkdir(mode=0o700)
        info = self.path.lstat()
        check(
            stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid() and not (info.st_mode & 0o077),
            "use a private checkpoint directory owned by the coordinator",
        )
        self.folder = os.open(self.path, os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW)
        try:
            flags = os.O_RDWR | os.O_NOFOLLOW
            if not self.resume:
                flags |= os.O_CREAT | os.O_EXCL
            self.lock = os.open("lease", flags, 0o600, dir_fd=self.folder)
            fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.used = 0
            with os.scandir(self.path) as files:
                for f in files:
                    check(f.is_file(follow_symlinks=False), "unexpected checkpoint directory entry")
                    self.used += f.stat(follow_symlinks=False).st_size
                    check(self.used <= self.limit, "checkpoint disk quota")
            if self.resume:
                self.job = self._read("job", self.path / "job")[0]
            return self
        except BaseException:
            self.__exit__()
            raise

    def __exit__(self, *unused):
        for fd in (self.lock, self.folder):
            if fd is not None:
                os.close(fd)
        self.lock = self.folder = None

    def stats(self):
        with self.mutex:
            return {k: dict(v) for k, v in self.meter.items()}

    def identity(self):
        raw = self.get(self.job, "job")[1]
        return hexword(document(raw)["pin"]["run"], 16), self.job

    def _file(self, job, kind, key):
        check(self.lock is not None and self.job == hexword(job), "inactive or different checkpoint")
        if kind in ("job", "head"):
            check(key is None, "unexpected local key")
            return self.path / kind
        check(kind in ("page", "part"), "unexpected checkpoint type")
        return self.path / (kind + "-" + hexword(key))

    def _read(self, kind, path):
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as f:
            check(stat.S_ISREG(os.fstat(fd).st_mode), "invalid checkpoint file")
            frame = f.read(HEADER + CAP[kind] + 1)
        check(HEADER < len(frame) <= HEADER + CAP[kind], "local object size")
        tag, raw = frame[:HEADER].hex(), frame[HEADER:]
        check(tag == digest(raw), "corrupt checkpoint")
        self.meter[kind].update(read=len(frame), gets=1)
        return tag, raw

    def get(self, job, kind, key=None):
        with self.mutex:
            tag, raw = self._read(kind, self._file(job, kind, key))
            if kind != "head":
                check(tag == (job if kind == "job" else key), "wrong checkpoint content")
            return tag, raw

    def put(self, job, kind, raw, *, match=None):
        check(kind in CAP and type(raw) is bytes and 0 < len(raw) <= CAP[kind], "local object size")
        check(kind == "head" or match is None, "replacing immutable checkpoint")
        sha = digest(raw)
        with self.mutex:
            if kind == "job":
                check(sha == job, "wrong checkpoint identity")
                if self.job is None:
                    self.job = hexword(job)
            path = self._file(job, kind, None if kind in ("job", "head") else sha)
            previous = 0
            if path.exists():
                tag, old = self._read(kind, path)
                if raw == old:
                    return sha
                if kind != "head" or match != tag:
                    raise Conflict("stale checkpoint owner")
                previous = HEADER + len(old)
            elif match is not None:
                raise Conflict("missing previous head")
            size = HEADER + len(raw)
            check(self.used + size <= self.limit, "checkpoint disk quota")
            check(shutil.disk_usage(self.path).free >= RESERVE + size, "checkpoint volume low on space")
            # Same directory, exclusive writer, file sync before rename, then
            # directory sync. A killed process may leave an unreferenced temp.
            with tempfile.NamedTemporaryFile(dir=self.path, prefix=".pending-", delete=False) as temp:
                check(temp.write(bytes.fromhex(sha) + raw) == size, "short checkpoint write")
                temp.flush()
                os.fsync(temp.fileno())
            os.replace(temp.name, path)
            os.fsync(self.folder)
            self.used += size - previous
            self.meter[kind].update(write=size, puts=1)
            return sha
