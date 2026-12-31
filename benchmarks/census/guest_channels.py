"""Reuse interactive Apple exec connections during offline regression tests.

Every invocation runs a fresh Linux process. Frame opaque bytes on a
connection dedicated to that one invocation until both sides finish.
Only workspace checks enable this adapter. There is no listening socket,
persistent service, shared scratch data or change to the reader protocol.
"""

import atexit
import json
import os
import select
import subprocess
import sys
import threading
from struct import Struct

PREFIX = ["container", "exec", "-i", "zerolang-parquet"]
PYTHON = "/inputs/scatter-runtime/cpython-3.13.16-linux-aarch64-gnu/bin/python3.13"
RELAY = PREFIX + [PYTHON, "-I", "-B", "-S", "-u", "/scripts/census/guest_channels.py"]
HEADER = Struct("<cI")
STATUS = Struct("<i")
CHUNK = 32768
LIMIT = 16


def write_all(out, data):
    rest = memoryview(data)
    while rest:
        n = out.write(rest)
        if not n:
            raise BrokenPipeError("short guest write")
        rest = rest[n:]


def send(out, kind, payload=b""):
    if len(payload) > CHUNK:
        raise ValueError("oversized guest frame")
    write_all(out, HEADER.pack(kind, len(payload)) + bytes(payload))


def exact(src, size):
    data = bytearray()
    while len(data) < size:
        b = src.read(size - len(data))
        if not b:
            raise EOFError("lost guest connection")
        data.extend(b)
    return bytes(data)


def receive(src):
    kind, n = HEADER.unpack(exact(src, HEADER.size))
    if n > CHUNK:
        raise ValueError("oversized guest reply")
    return kind, exact(src, n)


def command(args):
    if (
        not isinstance(args, list)
        or not all(type(a) is str and "\0" not in a for a in args)
        or len(args) < 4
        or args[:2] != ["taskset", "-c"]
        or args[2] not in [*map(str, range(8)), "0-3"]
    ):
        raise ValueError("offline exercise command required")
    return args


def relay(run=command):
    """Inside the existing offline VM. Relay short reads and preserve exit status."""
    src, out = sys.stdin.buffer, sys.stdout.buffer
    while True:
        kind, request = receive(src)
        if kind == b"Q" and not request:
            return
        if kind != b"A":
            raise ValueError("missing guest command")
        argv = run(json.loads(request))
        with subprocess.Popen(
            argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=0
        ) as p:

            def drain():
                try:
                    pipes = {p.stdout: b"O", p.stderr: b"E"}
                    while pipes:
                        for stream in select.select(list(pipes), [], [])[0]:
                            data = os.read(stream.fileno(), CHUNK)
                            if data:
                                send(out, pipes[stream], data)
                            else:
                                del pipes[stream]
                    send(out, b"X", STATUS.pack(p.wait()))
                except BaseException:
                    # Never let a later command inherit a broken return path.
                    p.kill()
                    os._exit(1)

            thread = threading.Thread(target=drain)
            thread.start()
            try:
                while True:
                    kind, data = receive(src)
                    if kind == b"Z" and not data:
                        break
                    if kind != b"I" or not data:
                        raise ValueError("bad guest input")
                    if not p.stdin.closed:
                        try:
                            write_all(p.stdin, data)
                        except BrokenPipeError:
                            # A reader may reject input and exit early. Its
                            # status is delivered even if the sender is busy.
                            p.stdin.close()
            except BaseException:
                p.kill()
                raise
            finally:
                p.stdin.close()
                thread.join()
        send(out, b"K")


def stop(link, *, clean=False):
    if clean and link.poll() is None:
        try:
            send(link.stdin, b"Q")
            link.wait(timeout=4)
        except (OSError, subprocess.TimeoutExpired):
            pass
    if link.poll() is None:
        link.kill()
    link.stdin.close()
    link.stdout.close()
    link.wait(timeout=10)


class Pool:
    def __init__(self, relay_command=RELAY):
        self.command = relay_command
        self.lock = threading.Lock()
        self.idle = []
        self.started = self.calls = 0

    def open(self, args, *, stderr=None, bufsize=-1):
        argv = command(args[len(PREFIX) :])
        if args[: len(PREFIX)] != PREFIX or bufsize not in (-1, 0):
            raise ValueError("unexpected guest arguments")
        with self.lock:
            if self.idle:
                link = self.idle.pop()
            else:
                if self.started >= LIMIT:
                    raise RuntimeError("offline interactive guest limit")
                link = subprocess.Popen(
                    self.command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, bufsize=0
                )
                self.started += 1
            self.calls += 1
        try:
            return Job(self, link, argv, stderr, bufsize)
        except BaseException:
            stop(link)
            raise

    def release(self, link):
        with self.lock:
            self.idle.append(link)

    def close(self):
        with self.lock:
            links, self.idle = self.idle, []
        for link in links:
            stop(link, clean=True)
        meter = os.environ.get("ZD_TEST_CHANNEL_LOG")
        if self.started and self.command == RELAY and meter:
            # Nested CLI tests check stdout and stderr byte for byte. Append a
            # single short line to the runner's separate local diagnostic file.
            fd = os.open(meter, os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW)
            try:
                row = f"{self.started} {self.calls}\n".encode("ascii")
                if os.write(fd, row) != len(row):
                    raise OSError("short guest meter write")
            finally:
                os.close(fd)


def runtime_transport():
    """Swap only runtime's launcher during a test module. Child CLIs run as shipped."""
    import runtime
    from types import SimpleNamespace
    from unittest.mock import patch

    def launch(cmd, *, stdin, stdout, stderr, bufsize):
        if (stdin, stdout, bufsize) != (subprocess.PIPE, subprocess.PIPE, 0):
            raise ValueError("unexpected runtime pipes")
        return channels.open(cmd, stderr=stderr, bufsize=bufsize)

    adapter = SimpleNamespace(
        PIPE=subprocess.PIPE, TimeoutExpired=subprocess.TimeoutExpired, Popen=launch
    )
    return patch.object(runtime, "subprocess", adapter)


class Job:
    """Just the binary pipe interface the offline tests use."""

    def __init__(self, pool, link, argv, stderr, bufsize):
        self.pool, self.link = pool, link
        self.returncode = None
        self.released = False
        self.error = None
        self.exited = threading.Event()
        send(link.stdin, b"A", json.dumps(argv, ensure_ascii=False).encode())
        # Provide real descriptors, including for runtime.Process.send which
        # passes the input descriptor to select() and os.write().
        incoming, writer = os.pipe()
        self.stdin = os.fdopen(writer, "wb", buffering=bufsize)
        self.sender = threading.Thread(target=self.forward, args=(incoming,), daemon=True)
        r, w = os.pipe()
        self.stdout = os.fdopen(r, "rb", buffering=bufsize)
        self.thread = threading.Thread(target=self.drain, args=(w, stderr), daemon=True)
        self.thread.start()
        self.sender.start()

    def forward(self, incoming):
        try:
            with os.fdopen(incoming, "rb", buffering=0) as stream:
                while data := stream.read(CHUNK):
                    send(self.link.stdin, b"I", data)
                send(self.link.stdin, b"Z")
        except BaseException as exc:
            self.error = exc
            self.exited.set()

    def drain(self, w, stderr):
        try:
            with os.fdopen(w, "wb", buffering=0) as out:
                while True:
                    kind, data = receive(self.link.stdout)
                    if kind == b"X":
                        (self.returncode,) = STATUS.unpack(data)
                        break
                    if kind == b"O":
                        try:
                            write_all(out, data)
                        except BrokenPipeError:
                            # The caller rejected a reply and closed its end.
                            pass
                    elif kind == b"E":
                        write_all(sys.stderr.buffer if stderr is None else stderr, data)
                    else:
                        raise ValueError("unexpected guest output")
            self.exited.set()
            if receive(self.link.stdout) != (b"K", b""):
                raise ValueError("unclean guest channel")
        except BaseException as exc:
            self.error = exc
            self.returncode = 1
            self.exited.set()

    def poll(self):
        return self.returncode

    def wait(self, timeout=None):
        if self.released:
            return self.returncode
        if not self.exited.wait(timeout):
            raise subprocess.TimeoutExpired("Apple test job", timeout)
        try:
            self.stdin.close()
            self.sender.join(timeout=10)
            self.thread.join(timeout=10)
            if self.sender.is_alive() or self.thread.is_alive() or self.error:
                raise RuntimeError("failed guest channel") from self.error
        except BaseException:
            self.terminate()
            raise
        self.released = True
        self.pool.release(self.link)
        return self.returncode

    def terminate(self):
        if not self.released:
            self.released = True
            self.stdout.close()
            stop(self.link)
            try:
                self.stdin.close()
            except BrokenPipeError:
                pass
            self.sender.join(timeout=5)
            self.thread.join(timeout=5)
            self.returncode = 1

    kill = terminate

    def __enter__(self):
        return self

    def __exit__(self, typ, exc, tb):
        self.stdout.close()
        try:
            self.stdin.close()
            self.wait(5)
        except BaseException:
            self.terminate()
            if typ is None:
                raise


if __name__ == "__main__":
    relay()
else:
    channels = Pool()
    atexit.register(channels.close)
