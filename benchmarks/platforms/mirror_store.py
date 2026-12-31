"""Offline ingestion of immutable objects into the local Linux mirror volume.

Only the short-lived loader can write. The host names a run, a kind, a
digest and a length. No host path, archive entry or credential goes over
this channel. Missing bodies arrive in order after the guest checks space.
"""

import json
import os
import stat
import sys
from hashlib import sha256
from pathlib import Path

from r2_pages import DATA_CAP, MIB, PACKED, check, encode, hexword, integer

MOUNT = Path("/mirror")
BATCH = 128
# Bound file and directory metadata as well as transfer buffers. A large
# tree can exhaust the cgroup even with a small userspace working set.
SESSION = 16_384
BLOCK = 128 * 1024
# Limit dirty data on large local mirror imports. The Linux loader shares
# its 128 MiB cgroup with the file cache. One CELLxGENE file can exceed
# half that allowance. Query processes never use this write path.
WRITEBACK = 8 * MIB
LIMIT = 12 * 1024 * MIB
LEGACY = "cell"
END = b"[]\n"


def destination(root, run, kind, sha, size):
    hexword(sha)
    if run == LEGACY:
        if kind in ("pin", "inventory"):
            integer(size, 1, 8192)
            return root / "fixture" / kind
        if kind == "data":
            integer(size, 1, DATA_CAP)
            return root / "data" / sha
        base = root / "fixture"
    else:
        base = root / "lake" / hexword(run, 16)
        if kind == "data":
            integer(size, 1, DATA_CAP)
            return base / "data" / sha[:2] / (sha + ".parquet")
    check(kind == "index", "invalid mirror kind")
    integer(size, 1, PACKED)
    return base / "pages" / sha


def transfer(reader, writer, size, *, sync_large=False):
    """Bound every read and reject both premature EOF and a short write."""
    h = sha256()
    pending = 0
    sync = sync_large and size >= WRITEBACK
    while size:
        limit = min(BLOCK, WRITEBACK - pending) if sync else BLOCK
        raw = reader.read(min(limit, size))
        check(raw and len(raw) <= size, "incomplete mirror object")
        if writer is not None:
            check(writer.write(raw) == len(raw), "short mirror write")
            if sync:
                pending += len(raw)
                if pending == WRITEBACK or size == len(raw):
                    writer.flush()
                    getattr(os, "fdatasync", os.fsync)(writer.fileno())
                    pending = 0
        h.update(raw)
        size -= len(raw)
    return h.hexdigest()


def verify(file, sha, size):
    with file.open("rb") as src:
        check(
            os.fstat(src.fileno()).st_size == size and transfer(src, None, size) == sha,
            "corrupt mirror object",
        )


def reserve(root, sizes, spare):
    v = os.statvfs(root)
    # A 300-byte file occupies a full filesystem block. Include an additional
    # block for directory entries, staging and filesystem metadata per object.
    block = max(4096, v.f_frsize)
    charge = sum(((n + block - 1) // block + 1) * block for n in sizes)
    check(
        v.f_bavail * v.f_frsize >= spare + charge
        and (not v.f_files or v.f_favail > 2 * len(sizes) + 1024),
        "mirror disk reserve",
    )
    return charge


def memory():
    group = Path("/sys/fs/cgroup")
    stats = dict(line.split() for line in (group / "memory.stat").read_text().splitlines())
    return dict(
        peak=int((group / "memory.peak").read_text()),
        **{k: int(stats[k]) for k in ("anon", "file", "slab_reclaimable")},
    )


def ingest(root, rx, tx, *, budget, spare, report_memory=False):
    """One exclusive writer. A stopped batch can leave verified objects only."""
    integer(budget, 0, LIMIT)
    integer(spare, MIB)
    partial = root / ".upload"
    partial.unlink(missing_ok=True)
    # Charge the entire lab, including earlier imports. Record each reservation
    # before accepting bytes so an interruption can only overcharge the lab.
    account = root / ".reserved"
    if account.exists():
        allocated = integer(int(account.read_text()), 0, LIMIT)
    else:
        check(not (root / "content").exists(), "missing mirror reservation")
        allocated = 0
    totals = dict(
        references=0,
        bytes=0,
        written=0,
        local_bytes=0,
        reserved=0,
        file_blocks_bytes=0,
        referenced_blocks_bytes=0,
    )
    while True:
        line = rx.readline(32769)
        check(len(line) <= 32768 and line.endswith(b"\n"), "incomplete mirror batch")
        if line == END:
            check(totals["references"] and rx.read(1) == b"", "invalid mirror completion")
            if report_memory:
                totals["memory"] = memory()
            tx.write(encode(totals) + b"\n")
            tx.flush()
            return
        batch = json.loads(line)
        check(type(batch) is list and 1 <= len(batch) <= BATCH, "invalid mirror batch")
        check(totals["references"] + len(batch) <= SESSION, "mirror session limit")
        pending, wanted, links = {}, [], []
        for i, (run, kind, sha, size) in enumerate(batch):
            path = destination(root, run, kind, sha, size)
            obj = root / "content" / sha[:2] / sha
            if sha not in pending:
                pending[sha] = size
                if obj.exists():
                    check(stat.S_ISREG(obj.lstat().st_mode), "bad mirror inode")
                    verify(obj, sha, size)
                else:
                    wanted.append(i)
            check(pending[sha] == size, "conflicting mirror object")
            links.append((obj, path))
        # One destination link is included in the charge for each new object.
        # Charge one metadata block for each additional, previously unseen path.
        paths = {p for _, p in links if not p.exists()}
        sizes = [batch[i][3] for i in wanted]
        sizes.extend([0] * max(0, len(paths) - len(wanted)))
        amount = reserve(root, sizes, spare)
        check(totals["reserved"] + amount <= budget, "mirror import limit")
        if amount:
            allocated += amount
            check(allocated <= LIMIT, "mirror lab limit")
            partial.write_text(str(allocated))
            partial.replace(account)
        totals["reserved"] += amount
        tx.write(encode(wanted) + b"\n")
        tx.flush()
        for i in wanted:
            _, _, sha, size = batch[i]
            obj = links[i][0]
            obj.parent.mkdir(parents=True, exist_ok=True)
            try:
                with partial.open("xb") as f:
                    check(transfer(rx, f, size, sync_large=True) == sha, "mirror digest mismatch")
                verify(partial, sha, size)
                os.link(partial, obj)
                totals["file_blocks_bytes"] += obj.stat().st_blocks * 512
            finally:
                partial.unlink(missing_ok=True)
            totals["written"] += 1
            totals["local_bytes"] += size
        for (obj, path), (_, _, _, size) in zip(links, batch, strict=True):
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists():
                check(
                    stat.S_ISREG(path.lstat().st_mode) and path.samefile(obj), "changed mirror link"
                )
            else:
                os.link(obj, path)
            totals["references"] += 1
            totals["bytes"] += size
            totals["referenced_blocks_bytes"] += obj.stat().st_blocks * 512
        tx.write(b"ok\n")
        tx.flush()


if __name__ == "__main__":
    os.umask(0o077)
    check(os.path.ismount(MOUNT) and os.getuid() == 10001, "expected lab volume")
    ingest(
        MOUNT,
        sys.stdin.buffer,
        sys.stdout.buffer,
        budget=int(sys.argv[1]),
        spare=int(sys.argv[2]),
        report_memory=True,
    )
