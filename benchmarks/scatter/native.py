"""Native Linux ARM64 process adapter. The transport never decodes SQL answers."""

import os
import select
from hashlib import file_digest
from pathlib import Path
from struct import pack
from time import monotonic_ns as clock
from time import sleep
from typing import ClassVar

from r2_pages import check
from runtime import Planner, Process, reader_stats, sql_text


class LostWorker(RuntimeError):
    """An attempt lost its process or delivery. The caller may retry this task."""


def image_sha(path):
    with path.open("rb") as binary:
        return file_digest(binary, "sha256").hexdigest()


class Native(Process):
    """Same pipe protocol as the VM driver, with direct wait4 accounting."""

    def __init__(self, args, *, guard=None):
        self.start = clock()
        self.guard = guard
        self._start(args)

    def __exit__(self, typ, value, trace):
        if typ is not None and self.p.returncode is None:
            # Never let a failed or expired task outlive its temporary files.
            self.p.kill()
        return super().__exit__(typ, value, trace)

    def read(self, n):
        if self.guard is None:
            return super().read(n)
        # A worker may spend the whole remaining invocation in native code
        # before its first byte. Poll the external deadline even on a quiet pipe.
        deadline = clock() + 900_000_000_000
        while True:
            self.guard()
            if select.select([self.p.stdout], [], [], 0.05)[0]:
                return os.read(self.p.stdout.fileno(), n)
            check(clock() < deadline, "worker output deadline")

    def complete(self, failure="native reader refused the input"):
        deadline = clock() + 30_000_000_000
        while True:
            pid, status, usage = os.wait4(self.p.pid, os.WNOHANG)
            if pid:
                break
            if self.guard is not None:
                self.guard()
            if clock() > deadline:
                raise LostWorker("worker exit timed out")
            sleep(0.0002)
        self.p.returncode = rc = os.waitstatus_to_exitcode(status)
        self.usage = {
            "rc": rc,
            "ns": clock() - self.start,
            "rss_kib": usage.ru_maxrss,
            "user_us": round(usage.ru_utime * 1e6),
            "system_us": round(usage.ru_stime * 1e6),
        }
        if rc < 0:
            raise LostWorker(f"worker terminated by signal {-rc}")
        self.errors.seek(0)
        diagnostic = self.errors.read(8193)
        check(len(diagnostic) <= 8192, "oversized diagnostic")
        check(rc == 0, failure)
        return diagnostic.splitlines()


class LocalPlanner(Native, Planner):
    def __init__(self, binaries, sql):
        self.schema = binaries / "schema.parquet"
        super().__init__([binaries / "plan", "--sql", sql_text(sql), "1", "0", "/tmp"])


def counted(paths):
    names = [os.fsencode(p) for p in paths]
    check(names and all(0 < len(p) < 4096 and not set(p) & {0, 10, 13} for p in names), "path frame")
    return str(len(names)).encode() + b"\n" + b"".join(p + b"\n" for p in names)


class Partial:
    """Only the worker executable needs to travel with a task runtime."""

    name = "zero"
    binary_sha = "a260671c6c6cb4f69dd213915b2ad23398bf6d4575cc68a5ca79db02cb1bbff2"

    def __init__(self, binaries, *, guard=None):
        self.guard = guard
        self.binaries = Path(binaries).resolve(strict=True)
        self.image = image_sha(self.binaries / "partial")
        check(self.image == self.binary_sha, "wrong partial image")

    def partial(self, sql, paths, groups, scratch, work):
        manifest = counted(paths)
        proc = Native(
            [self.binaries / "partial", "--sql", sql, str(groups), str(scratch), work, "1"],
            guard=self.guard,
        )
        return proc, manifest

    def stats(self, lines, files, groups, scratch):
        return reader_stats(lines, files, scratch, groups)


class Zero(Partial):
    coordinator_files: ClassVar[dict[str, str]] = {
        "plan": "4d4f8ad70c2342aff802c0229e47a40ee1eba74bebfd601504ba13208929e3e1",
        "gather": "f190744074f0c417c89bf61b0bb8d846dfee3342903477de6f56bdb76fe39da5",
        "schema.parquet": "7ae792e84803321b54846d1a06bc7cfde60461e90e607d160af296c94231ae0f",
        "empty.parquet": "f4b061259e29a19a239ffe23f268ed57f0a11579670b48d1796d85620902e774",
    }

    def __init__(self, binaries):
        super().__init__(binaries)
        for name, expected in self.coordinator_files.items():
            check(image_sha(self.binaries / name) == expected, "wrong coordinator image or schema")

    def gather(self, sql, groups, scratch, work):
        manifest = counted([self.binaries / "empty.parquet"])
        proc = Native([self.binaries / "gather", "--sql", sql, str(groups), str(scratch), work, "1"])
        return proc, manifest

    @staticmethod
    def header(sequence, size):
        return pack("<QQ", sequence, size)

    @staticmethod
    def close(tasks):
        return pack("<QQ", 0, tasks)
