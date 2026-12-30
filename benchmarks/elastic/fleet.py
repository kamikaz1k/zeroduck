"""Bounded Apple Container pool. The opaque relay only services assigned spans."""

import os
import shutil
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from queue import LifoQueue, Queue
from secrets import token_hex
from time import monotonic, monotonic_ns

from envelope import unpack
from exchange_wire import DUCK_SHA, Link
from native import LostWorker, Partial, image_sha
from objects import deadline_at
from package import stage
from r2_pages import MIB, check, digest, encode, integer
from scatter_limits import VERSION
from space import GIB, require_space
from worker import decode

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "benchmarks/elastic"
WORK = ROOT / ".build/elastic"
PYTHON = ROOT / ".build/vm-input/scatter-runtime/cpython-3.13.16-linux-aarch64-gnu"
IMAGE = "rust:1.90-slim-bookworm"
SCRATCH = 320 * MIB


def disk():
    # Always measure the Mac directly, never the sparse root image. Keep
    # another 4 GiB beyond the configured host reserve during experiments.
    require_space(ROOT, WORK, 4 * GIB)
    return shutil.disk_usage(ROOT).free


def prepare(dest, *, controls=True):
    WORK.mkdir(parents=True, exist_ok=True)
    disk()
    stage(dest)
    for p in (HERE / "exchange_wire.py", HERE / "agent.py", HERE / "envelope.py"):
        shutil.copyfile(p, dest / p.name)
    if not controls:
        return
    for p in (ROOT / "benchmarks/scatter/duck_control.py", ROOT / "benchmarks/remote_stream/cases.py"):
        shutil.copyfile(p, dest / p.name)
    db = WORK / "duckdb"
    if not db.exists():
        with tempfile.NamedTemporaryFile(dir=WORK) as f:
            subprocess.run(
                ["container", "exec", "zerolang-parquet", "cat", "/store/parquet/duckdb"],
                stdout=f,
                check=True,
                timeout=60,
            )
            check(image_sha(Path(f.name)) == DUCK_SHA, "reference CLI transfer failed")
            os.chmod(f.name, 0o755)
            os.link(f.name, db)
    check(image_sha(db) == DUCK_SHA, "unexpected cached DuckDB")
    os.link(db, dest / "duckdb")


class Guest:
    def __init__(self, app, name):
        disk()
        self.name = name
        self.start = monotonic_ns()
        cmd = [
            "container",
            "run",
            "-i",
            "--name",
            name,
            "--rm",
            "--progress",
            "none",
            "--cap-drop",
            "ALL",
            "--user",
            "65534:65534",
            "--read-only",
            "--network",
            "none",
            "--platform",
            "linux/arm64",
            "--cpus",
            "1",
            "--memory",
            "768m",
            "--shm-size",
            "320m",
            "-e",
            "HOME=/dev/shm",
            "-e",
            "TMPDIR=/dev/shm",
            "-w",
            "/dev/shm",
            "-v",
            f"{app}:/worker:ro",
            "-v",
            f"{PYTHON}:/runtime:ro",
            IMAGE,
            "/runtime/bin/python3.13",
            "-B",
            "-S",
            "/worker/agent.py",
        ]
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0)
        try:
            self.link = Link(self.p.stdout.fileno(), self.p.stdin.fileno())
            os.set_blocking(self.link.sink, False)
            msg, raw = self.link.receive(monotonic() + 65)
            want = DUCK_SHA if (app / "duckdb").is_file() else None
            check(
                msg["op"] == "ready"
                and not raw
                and msg["zero"] == Partial.binary_sha
                and msg["duck"] == want
                and msg["space"] >= SCRATCH,
                "unexpected guest environment",
            )
            self.ready = msg
            self.boot_ns = monotonic_ns() - self.start
        except BaseException:
            self.close(force=True)
            raise

    def close(self, force=False):
        if self.p.poll() is None and not force:
            try:
                self.link.send({"op": "stop"}, deadline=monotonic() + 2)
            except OSError:
                pass
        self.p.stdin.close()
        self.p.stdout.close()
        try:
            self.p.wait(timeout=1 if force else 10)
        except subprocess.TimeoutExpired:
            subprocess.run(["container", "stop", "-t", "1", self.name], timeout=25, check=False)
            try:
                self.p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.p.kill()
                self.p.wait(timeout=10)

    def perform(self, store, job, t, attempt, case, timeout, fault=None, codec="raw", reply=None):
        deadline = monotonic() + timeout
        with deadline_at(deadline):
            return self.serve(store, job, t, attempt, case, deadline, fault, codec, reply)

    def serve(self, store, job, t, attempt, case, deadline, fault, codec, reply=None):
        event = {"version": VERSION, "key": t.key, "attempt": attempt}
        spec, items, _ = decode(t.payload, t.key, Partial.binary_sha if case is None else DUCK_SHA)
        # Sparse files have a larger logical length than their resident
        # ranges. Charge page rounding, footers, output, spill and margin.
        check(
            t.size
            + t.gets * 8192
            + t.files * 73728
            + spec["scratch"] * MIB
            + spec["partial_limit"]
            + 8 * MIB
            <= SCRATCH,
            "worker RAM scratch budget",
        )
        expects = iter((obj, a, b) for obj, _, _, _, blocks in items for a, b, _ in blocks)
        self.link.send({"op": "run", "event": event, "case": case, "codec": codec}, deadline=deadline)
        fetched = False
        committed = None
        while True:
            m, raw = self.link.receive(deadline)
            check(not raw or m["op"] == "result", "invalid worker data")
            if m["op"] == "fetch":
                check(not fetched and m["key"] == t.key, "wrong assignment")
                # The local pipes already carry descriptors and results.
                payload = t.payload if reply is not None else store.get(job, "task", t.key)[1]
                check(payload == t.payload, "wrong task")
                fetched = True
                result = payload
            elif m["op"] == "read":
                check(fetched and committed is None, "read order")
                expected = next(expects, None)
                check(expected is not None, "extra range")
                obj, a, b = expected
                check(m == {"op": "read", "obj": obj.ref(), "lo": a, "hi": b}, "unassigned range")
                if fault == "kill":
                    subprocess.run(
                        ["container", "kill", self.name], timeout=15, check=True, stdout=subprocess.DEVNULL
                    )
                    raise LostWorker("guest killed before first range")
                if fault == "stall":
                    # The guest is waiting for a range. Withhold its reply
                    # and test that the transport tears down a silent guest.
                    self.link.receive(monotonic() + 0.15)
                    raise ValueError("unexpected progress during stall")
                result = store.span(obj, a, b, "data")
            elif m["op"] == "result":
                check(
                    fetched and committed is None and next(expects, None) is None,
                    "early or duplicate result",
                )
                r = m["receipt"]
                check(
                    r["key"] == t.key and r["attempt"] == attempt and r["number"] == t.number,
                    "receipt identity",
                )
                check(r["size"] <= spec["partial_limit"], "wrong body")
                decoded = unpack(raw, r, codec)
                if reply is None:
                    store.put(job, "part", raw)
                else:
                    reply(raw, decoded)
                committed = {"op": "done", "receipt": r, "state": digest(raw)}
                result = committed["state"].encode()
            elif m["op"] == "done":
                check(committed is not None and encode(m) == encode(committed), "invalid completion")
                if fault == "lost":
                    raise LostWorker("acknowledgement lost after result")
                return dict(m["receipt"], state=m["state"])
            elif m["op"] == "failed":
                raise ValueError("guest refused task. " + m["reason"])
            else:
                raise ValueError("unexpected guest message")
            self.link.send({"op": "ok"}, result, deadline)


class Fleet:
    def __init__(self, app, n, *, lazy=False):
        self.app = app
        self.lazy = lazy
        self.controls = (app / "duckdb").is_file()
        self.prefix = "zd-r2-" + token_hex(6)
        self.width = integer(n, 1, 4)
        # Reuse a returned guest before claiming an empty lazy slot.
        self.q = LifoQueue() if lazy else Queue()
        self.lock = threading.Lock()
        self.launches = []
        self.serial = 0

    def new(self):
        with self.lock:
            self.serial += 1
            name = self.prefix + "-" + str(self.serial)
        guest = Guest(self.app, name)
        with self.lock:
            self.launches.append(guest.boot_ns)
        return guest

    def __enter__(self):
        if self.lazy:
            # CLI replays of sealed jobs and empty selections need no guests.
            # A running query uses at most pool.readers concurrent calls.
            for _ in range(self.width):
                self.q.put(None)
            return self
        try:
            with ThreadPoolExecutor(self.width) as pool:
                pending = [pool.submit(self.new) for _ in range(self.width)]
            for future in pending:
                if future.exception() is None:
                    self.q.put(future.result())
            for future in pending:
                future.result()
            return self
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def __exit__(self, *unused):
        guests = []
        while not self.q.empty():
            g = self.q.get()
            if g is not None:
                guests.append(g)
        with ThreadPoolExecutor(self.width) as pool:
            list(pool.map(lambda g: g.close(), guests))

    def call(self, *args, **kw):
        g = self.q.get(timeout=75)
        try:
            if g is None:
                g = self.new()
            try:
                return g.perform(*args, **kw)
            except (EOFError, BrokenPipeError, TimeoutError) as exc:
                raise LostWorker("guest deadline or connection lost") from exc
        except BaseException:
            if g is not None:
                g.close(force=True)
                g = None
            raise
        finally:
            self.q.put(g)


@contextmanager
def staged(*, controls=True):
    WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK, prefix="workers-") as tmp:
        dest = Path(tmp) / "bundle"
        prepare(dest, controls=controls)
        yield dest


if __name__ == "__main__":
    with staged() as path, Fleet(path, 1) as f:
        print("guest ready", f.launches, f.q.queue[0].ready, "host free", round(disk() / GIB, 1), "GiB")
