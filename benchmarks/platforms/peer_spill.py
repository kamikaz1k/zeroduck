"""Optional private spill space for dedicated SQL peers.

Only deployment settings name a directory. Prefix files are opaque to the
transport. They never become GET targets and disappear on close. Final
replies stay private until the attempt and both byte commitments match.
"""

import json
import os
import zlib
from hashlib import sha256
from pathlib import Path
from shutil import disk_usage
from tempfile import TemporaryFile

from r2_pages import MIB, check, encode, hexword, integer
from route_wire import MAX_META, MAX_OWNER, MAX_RANK, Route

BLOCK = 65536
PAD = 4 * BLOCK
MIN_DISK = 192
MAX_DISK = 3072


class External(Route):
    program = "external"
    sha = "eaa8aa783c05e6082bebcd062b732c4e5a2f387905517b2f6119392d713eec2e"


def configuration(mib):
    return dict(mib=integer(mib, MIN_DISK, MAX_DISK), image=External.sha)


def allocation(plan):
    entry = plan["disk"]
    mib = integer(entry["mib"], MIN_DISK, MAX_DISK)
    check(entry == configuration(mib) and "relation" in plan, "invalid spill profile")
    return mib


def run_limit(plan):
    # During a merge, allow four shares for old files, the current
    # input, new files and output, plus two for native SQL scratch.
    # Each share also fits a 64-byte header or worst-case zlib expansion.
    return allocation(plan) // 6 * MIB - PAD if "disk" in plan else MAX_OWNER


def merge_limit(plan):
    return run_limit(plan) if "disk" in plan else MAX_RANK


def scratch_mib(plan):
    return 2 * (allocation(plan) // 6) if "disk" in plan else plan["scratch"]


def padding(plan):
    return PAD if "disk" in plan else BLOCK


def location(plan):
    if "disk" not in plan:
        return None
    cap = allocation(plan)
    # Per-process configuration. The client supplies only the requested
    # byte allowance. Do not fall back to /tmp (usually RAM in this lab).
    path = Path(os.environ.get("ZERODUCK_PEER_DIR", ""))
    maximum = int(os.environ.get("ZERODUCK_PEER_MIB", "0"))
    check(cap <= maximum and path.is_absolute(), "peer disk not enabled")
    info = path.stat()
    check(
        path.is_dir() and info.st_uid == os.geteuid() and not (info.st_mode & 0o077),
        "private peer directory required",
    )
    check(disk_usage(path).free >= (cap + 64) * MIB, "peer disk reserve")
    return path


WRITE_WINDOW = 16 * MIB


class PacedFile:
    """Let the kernel reclaim written pages while the next chunk is produced.

    An unlinked disk file still counts against a Linux memory cgroup. Dirty
    pages cannot simply be evicted. Wait for writeback every 16 MiB on the
    disk path. This is backpressure only. No recovery log is published.
    """

    def __init__(self, file):
        self.file = file
        self.pending = 0

    def __enter__(self):
        self.file.__enter__()
        return self

    def __exit__(self, *args):
        return self.file.__exit__(*args)

    def __getattr__(self, name):
        return getattr(self.file, name)

    def write(self, data):
        count = self.file.write(data)
        self.pending += count
        if self.pending >= WRITE_WINDOW:
            self.file.flush()
            fd = self.file.fileno()
            getattr(os, "fdatasync", os.fsync)(fd)
            # The next pass reopens the run from the beginning. Limit the
            # previous pass's footprint, particularly on non-swapping slots.
            if hasattr(os, "posix_fadvise"):
                os.posix_fadvise(fd, 0, 0, os.POSIX_FADV_DONTNEED)
            self.pending = 0
        return count


def paced(file, enabled):
    return PacedFile(file) if enabled else file


class LocalRun:
    """An unlinked immutable run after seal. Reads use an independent offset."""

    def __init__(self, root, limit):
        self.limit = integer(limit)
        self.file = PacedFile(TemporaryFile(dir=root))
        self.hash = sha256()
        self.part = None
        self.size = 0

    def __len__(self):
        return self.size

    def tell(self):
        return self.size

    def write(self, data):
        check(
            self.part is None and self.size + len(data) <= self.limit,
            "spill run budget",
        )
        check(self.file.write(data) == len(data), "short spill write")
        self.hash.update(data)
        self.size += len(data)
        return len(data)

    def put_header(self, header, guard):
        """Commit a trailer-first view of a newly merged binary run."""
        check(self.part is None and len(header) == 48 <= self.size, "spill header")
        self.file.seek(0)
        check(self.file.write(header) == len(header), "short spill header")
        self.file.flush()
        self.file.seek(0)
        self.hash = sha256()
        left = self.size
        while left:
            guard()
            block = self.file.read(min(BLOCK, left))
            check(block, "short spill body")
            self.hash.update(block)
            left -= len(block)

    def flush(self):
        self.file.flush()

    def seal(self):
        self.file.flush()
        h = self.hash.hexdigest()
        self.part = dict(size=self.size, wire=self.size, sha=h, hash=h)
        return self.part.copy()

    def verify(self, part):
        check(
            self.part is not None and all(part[k] == v for k, v in self.part.items()),
            "wrong spill commitment",
        )
        return self

    def blocks(self):
        check(self.part is not None, "uncommitted spill")
        h = sha256()
        offset = 0
        while offset < self.size:
            data = os.pread(self.file.fileno(), min(BLOCK, self.size - offset), offset)
            check(len(data), "short retained run")
            offset += len(data)
            h.update(data)
            yield data
        check(
            os.fstat(self.file.fileno()).st_size == self.size
            and h.hexdigest() == self.part["sha"],
            "damaged retained run",
        )

    def close(self):
        self.file.close()


def blocks(body):
    if isinstance(body, LocalRun):
        yield from body.blocks()
    else:
        yield body


def release(entries, keep=()):
    for key, data in entries.items():
        if key not in keep and isinstance(data, LocalRun):
            data.close()


class Reply:
    """Encode the answer a block at a time. The HTTP header carries both hashes."""

    def __init__(self, root, limit, codec):
        self.limit = integer(limit, 1, (512 * MIB) - PAD)
        check(codec in ("raw", "zlib1"), "reply codec")
        self.z = zlib.compressobj(1) if codec == "zlib1" else None
        self.wire = LocalRun(root, limit + PAD)
        self.hash = sha256()
        self.size = 0
        self.sealed = False

    def __len__(self):
        return len(self.wire)

    def write(self, data):
        check(
            not self.sealed and self.size + len(data) <= self.limit,
            "reply exceeds allowance",
        )
        self.size += len(data)
        self.hash.update(data)
        self.wire.write(self.z.compress(data) if self.z else data)
        return len(data)

    def flush(self):
        self.wire.flush()

    def seal(self):
        check(not self.sealed, "repeated reply")
        if self.z:
            self.wire.write(self.z.flush())
        self.sealed = True
        part = self.wire.seal()
        part.update(size=self.size, sha=self.hash.hexdigest())
        return part

    def send(self, target):
        for block in self.wire.blocks():
            check(target.write(block) == len(block), "reply write failure")

    def close(self):
        self.wire.close()


def receive(response, length, limit, codec, out, guard):
    """Decode to a private attempt file, even when a reply exceeds memory."""
    header = response.readline(min(length, MAX_META + 1))
    check(header.endswith(b"\n"), "missing spill receipt")
    meta = json.loads(header)
    check(encode(meta) == header[:-1], "noncanonical spill receipt")
    part = meta["part"]
    size = integer(part["size"], 0, limit)
    wire = integer(part["wire"], 0, size + PAD)
    check(wire == length - len(header) and codec in ("raw", "zlib1"), "bad reply length")
    hexword(part["hash"])
    hexword(part["sha"])
    encoded, decoded = sha256(), sha256()
    z = zlib.decompressobj() if codec == "zlib1" else None
    rows = 0
    last = None
    while wire:
        guard()
        chunk = response.read(min(wire, BLOCK))
        check(chunk, "truncated reply")
        wire -= len(chunk)
        encoded.update(chunk)
        while chunk:
            guard()
            if z:
                before = len(chunk)
                data = z.decompress(chunk, BLOCK)
                chunk = z.unconsumed_tail
                check(
                    not z.unused_data and (data or len(chunk) < before),
                    "invalid deflate stream",
                )
            else:
                data, chunk = chunk, b""
            if data:
                check(out.tell() + len(data) <= size, "inflated reply")
                check(out.write(data) == len(data), "short private spool")
                decoded.update(data)
                rows += data.count(b"\n")
                last = data[-1]
    check(
        z is None or (z.eof and not z.unused_data and not z.unconsumed_tail),
        "unfinished reply",
    )
    check(
        out.tell() == size
        and rows == integer(meta["rows"])
        and last in (None, 10)
        and encoded.hexdigest() == part["hash"]
        and decoded.hexdigest() == part["sha"],
        "corrupt streamed reply",
    )
    return meta
