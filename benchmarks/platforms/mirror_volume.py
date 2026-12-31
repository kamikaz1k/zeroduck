"""Local lab only. Populate one Docker volume per lab before benchmark traffic."""

import fcntl
import json
import select
import shutil
import subprocess
from contextlib import ExitStack, contextmanager
from io import BufferedWriter, BytesIO
from secrets import token_hex
from time import monotonic_ns

from lab import LAB, ROOT, capacity, lab_id, run
from mirror_store import (
    BATCH,
    END,
    LEGACY,
    LIMIT,
    MOUNT,
    SESSION,
    destination,
    transfer,
)
from r2_pages import (
    MIB,
    Blob,
    Directory,
    Local,
    check,
    decode_files,
    digest,
    encode,
    hexword,
    integer,
    read_ticket,
)

GIB = 1024 * MIB
OWNER = "org.zeroduck.study"
PURPOSE = "org.zeroduck.mirror"
RECORD = LAB / "mirror-volume"


@contextmanager
def lease():
    """Exclude import, a concurrent timing study and teardown from each other."""
    with (LAB / "mirror.lock").open("ab") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def inspect_volume(name, token):
    (info,) = json.loads(run("docker", "volume", "inspect", name))
    labels = info["Labels"] or {}
    check(
        info["Name"] == name
        and info["Driver"] == "local"
        and not info["Options"]
        and labels.get(OWNER) == lab_id()
        and labels.get(PURPOSE) == token,
        "unrecognized mirror volume",
    )


def volume():
    # Record an unpredictable suffix before create. An interrupted setup is
    # recoverable, and a same-named foreign volume is never adopted or deleted.
    if not RECORD.exists():
        with RECORD.open("x") as f:
            f.write(token_hex(16))
    token = hexword(RECORD.read_text(), 32)
    name = f"{lab_id()}-mirror-{token}"
    check(
        run(
            "docker",
            "volume",
            "create",
            "--driver",
            "local",
            "--label",
            OWNER + "=" + lab_id(),
            "--label",
            PURPOSE + "=" + token,
            name,
        )
        == name,
        "unexpected volume identity",
    )
    inspect_volume(name, token)
    return name


def remove():
    """Called on lab stop. Never prune globally or force-detach an active volume."""
    if RECORD.exists():
        token = hexword(RECORD.read_text(), 32)
        name = f"{lab_id()}-mirror-{token}"
        listed = run("docker", "volume", "ls", "--filter", "name=" + name, "-q").splitlines()
        if name in listed:
            inspect_volume(name, token)
            check(run("docker", "volume", "rm", name, timeout=240) == name, "mirror cleanup failed")
        RECORD.unlink()


def validate_mounts(mounts, name, *, compute=False):
    check(all(m["Type"] != "bind" for m in mounts), "unexpected host share")
    if compute:
        check(
            not any(m["Destination"] == str(MOUNT) or m.get("Name") == name for m in mounts),
            "mirror in compute slot",
        )
    else:
        matches = [m for m in mounts if m["Type"] == "volume"]
        check(len(matches) == 1, "missing mirror mount")
        m = matches[0]
        check(
            m["Type"] == "volume"
            and m["Driver"] == "local"
            and m["Name"] == name
            and m["Destination"] == str(MOUNT)
            and m["RW"] is False,
            "mirror must be a read-only local volume",
        )


def snapshot(run_id, pages, data, pin):
    """Walk only this pin's immutable trees. Keep one descent path per tree."""
    legacy = run_id == LEGACY
    check(pin["mode"] == "emulator" and (legacy or pin["run"] == run_id), "wrong mirror pin")
    check(pages.is_dir() and data.is_dir(), "missing mirror inputs")
    tree = Directory(Local(pages), pin, byte_limit=GIB, get_limit=1_000_000)
    check(not tree.alias, "expected a physical mirror")
    total = count = 0

    def page(ref):
        obj = Blob(*ref)
        return (run_id, "index", obj.sha, obj.size), pages / obj.sha

    def walk(node, kind):
        nonlocal count, total
        yield page(node[4])
        if node[3]:
            for child in tree.children(node, kind):
                yield from walk(child, kind)
        elif kind == "file":
            for obj, _, _ in decode_files(tree.page(node[4]), node[2]):
                path = data / obj.sha if legacy else data / obj.sha[:2] / (obj.sha + ".parquet")
                yield (run_id, "data", obj.sha, obj.size), path
                count += 1
                total += obj.size
        else:
            tree.page(node[4])

    yield page(pin["root"])
    yield from walk(tree.root["inventory"], "file")
    check(count == tree.count and total == tree.meta["size"], "incomplete mirror inventory")
    for key in ("hits", "scan"):
        if node := tree.root[key]:
            yield from walk(node, "post")


def sources(ice, pins):
    if not ice:
        from direct_fixture import LOCAL, MIRROR

        check(not pins, "unexpected classic pins")
        for key in ("pin", "inventory"):
            raw = encode(read_ticket(MIRROR / key))
            yield (LEGACY, key, digest(raw), len(raw)), raw
        yield from snapshot(LEGACY, MIRROR / "pages", LOCAL, read_ticket(MIRROR / "pin"))
        return

    check(0 < len(pins) <= 32 and set(ice) == {p["run"] for p in pins}, "unbound mirror route")
    for pin in pins:
        key = hexword(pin["run"], 16)
        yield from snapshot(key, *ice[key], pin)


def send_batch(tx, reply, batch):
    headers = [header for header, _ in batch]
    for header in headers:
        destination(MOUNT, *header)
    tx.write(encode(headers) + b"\n")
    tx.flush()
    wanted = json.loads(reply())
    check(type(wanted) is list and wanted == sorted(set(wanted)), "invalid mirror request")
    transferred = 0
    for i in wanted:
        (_, _, sha, size), src = batch[integer(i, 0, len(batch) - 1)]
        if isinstance(src, bytes):
            handle = BytesIO(src)
        else:
            check(src.is_file() and not src.is_symlink(), "bad source file")
            handle = src.open("rb")
        with handle:
            check(
                transfer(handle, tx, size) == sha and not handle.read(1), "source digest mismatch"
            )
        transferred += size
    tx.flush()
    check(reply() == b"ok\n", "mirror import failed")
    return len(wanted), transferred


@contextmanager
def loader(tag, name, budget, spare, finish):
    """Own a single guest process and verify its final acknowledgement."""
    command = [
        "docker",
        "run",
        "-i",
        "--rm",
        "--network=none",
        "--pull=never",
        "--platform=linux/arm64",
        "--label",
        OWNER + "=" + lab_id(),
        "--read-only",
        "--user=10001:10001",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        *capacity(1, 128, 16),
        "--mount",
        f"type=volume,src={name},dst={MOUNT}",
        "--entrypoint=/var/lang/bin/python",
        tag,
        "-B",
        "/var/task/mirror_store.py",
        str(budget),
        str(spare),
    ]
    count = written = local = size = 0
    with subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0
    ) as proc:

        def reply():
            check(select.select([proc.stdout], [], [], 180)[0], "mirror loader timeout")
            raw = proc.stdout.readline(4096)
            if not raw:
                raise ValueError(
                    f"mirror loader exited before acknowledgement (exit {proc.wait(timeout=30)})"
                )
            check(raw.endswith(b"\n"), "bad loader response")
            return raw

        def send(batch):
            nonlocal written, local, size, count
            n, amount = send_batch(tx, reply, batch)
            written += n
            local += amount
            count += len(batch)
            size += sum(k[3] for k, _ in batch)

        try:
            with BufferedWriter(proc.stdin, buffer_size=128 * 1024) as tx:
                yield send
                tx.write(END)
        except BrokenPipeError as exc:
            code = proc.wait(timeout=30)
            raise ValueError(f"mirror loader stopped during transfer (exit {code})") from exc
        receipt = json.loads(reply())
        check(proc.wait(timeout=30) == 0, "mirror loader exit")
    check(
        0 < count <= SESSION
        and (count, size, written, local)
        == tuple(receipt[k] for k in ("references", "bytes", "written", "local_bytes")),
        "mirror acknowledgement mismatch",
    )
    finish(receipt)


def populate(tag, name, records, spill, host_guard):
    """A network-disabled, short-lived writer. No bind mount or cloud secrets."""
    host_guard()
    start = monotonic_ns()
    # The five private spill allowances remain available after loading.
    extra = 5 * (spill + 64) * MIB if spill else 0
    reserve = 24 * GIB + extra
    budget = min(LIMIT, shutil.disk_usage(ROOT).free - reserve)
    check(budget >= 0, "host mirror reserve")
    totals = dict(
        references=0,
        bytes=0,
        written=0,
        local_bytes=0,
        reserved=0,
        file_blocks_bytes=0,
        referenced_blocks_bytes=0,
    )
    high = dict(peak=0, anon=0, file=0, slab_reclaimable=0)
    sessions = 0

    def finish(receipt):
        nonlocal sessions
        for k in totals:
            totals[k] += integer(receipt[k])
        for k in high:
            high[k] = max(high[k], integer(receipt["memory"][k]))
        sessions += 1
        check(totals["reserved"] <= budget, "mirror budget exhausted")
        if sessions % 4 == 0:
            print(
                "Verified",
                totals["references"],
                "object references in",
                sessions,
                "sequential loaders. Peak cgroup bytes",
                high["peak"],
                flush=True,
            )

    with ExitStack() as active:
        send = None
        batch = []
        count = batch_size = 0
        next_check = start + 15_000_000_000

        def flush():
            nonlocal count, send, batch_size, next_check
            if not batch:
                return
            if count + len(batch) > SESSION:
                active.close()
                count = 0
                send = None
            if monotonic_ns() >= next_check:
                host_guard()
                next_check = monotonic_ns() + 15_000_000_000
            remaining = shutil.disk_usage(ROOT).free - reserve
            check(remaining >= 0, "host disk reserve")
            if send is None:
                room = min(remaining, budget - totals["reserved"])
                send = active.enter_context(loader(tag, name, room, GIB + extra, finish))
            send(batch)
            count += len(batch)
            batch_size = 0
            batch.clear()

        def emit(key, source):
            nonlocal batch_size
            if batch_size + key[3] > 128 * MIB:
                flush()
            batch.append((key, source))
            batch_size += key[3]
            if len(batch) >= BATCH:
                flush()

        if callable(records):
            records(emit)
        else:
            for key, source in records:
                emit(key, source)
        flush()
    check(sessions and totals["references"], "empty mirror import")
    check(shutil.disk_usage(ROOT).free >= reserve, "host disk reserve")
    return dict(
        totals, storage="volume", setup_ns=monotonic_ns() - start, sessions=sessions, memory=high
    )
