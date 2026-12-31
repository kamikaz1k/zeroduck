"""Process and pipe transport for the private, address-free native ABI."""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path
from threading import Event, Thread
from time import monotonic

from qa_wire import BLOCK, END, FRAME, config, routing, statement

MIB = 1 << 20


def remaining(deadline):
    seconds = deadline - monotonic()
    if seconds <= 0:
        raise TimeoutError("SQL time budget exhausted")
    return seconds


def bind(root, header, sql, deadline):
    task = statement(header, sql)
    run = subprocess.run(
        [Path(root).resolve() / "qa-bind"],
        input=task,
        stdout=subprocess.PIPE,
        timeout=remaining(deadline),
        check=False,
    )
    if run.returncode or len(run.stdout) != BLOCK:
        raise ValueError("invalid or unsupported analytical SQL for the pinned schema")
    routing(run.stdout)
    return run.stdout


class Stream:
    """One process per active pipeline. Discard every byte on failure.

    A native plan must come from the installed local binder. Never pass a
    user-supplied wire plan to the executor. Workers rebind independently.
    """

    def __init__(
        self,
        root,
        plan,
        mode,
        *,
        capacity,
        scratch,
        output,
        folder,
        deadline,
        cancelled=None,
        lookup=0,
    ):
        if mode not in (1, 2, 3) or len(plan) != BLOCK:
            raise ValueError("pipeline entry")
        if not (
            2 <= capacity <= 32768
            and not capacity & (capacity - 1)
            and 0 <= scratch <= 1 << 40
            and 0 < output <= 8 * MIB
            and 0 <= lookup <= (64 * MIB if mode == 1 else 0)
        ):
            raise ValueError("query budget outside reader limits")
        self.root, self.plan, self.mode = Path(root).resolve(), plan, mode
        self.capacity, self.scratch, self.output = capacity, scratch, output
        self.lookup = lookup
        self.folder, self.deadline = folder, deadline
        self.data = bytearray()
        self.spill = 0
        self.process = self.temp = self.timer = self.reader = None
        self.stop = Event()
        self.cancelled = cancelled
        self.error = None
        self.expired = False
        self.done = False

    def _watch(self):
        try:
            while True:
                delay = remaining(self.deadline)
                if self.cancelled:
                    if self.cancelled():
                        self.error = ValueError("query cancelled")
                        self.process.kill()
                        return
                    delay = min(delay, 0.10)
                if self.stop.wait(delay):
                    return
        except TimeoutError:
            self.expired = True
            self.process.kill()
        except Exception as exc:  # noqa: BLE001 - propagated by _check
            self.error = exc
            self.process.kill()

    def _drain(self):
        try:
            with self.process.stdout as source:
                while block := source.read(65536):
                    if len(self.data) + len(block) > self.output:
                        raise ValueError("SQL output reservation exceeded")
                    self.data.extend(block)
        except BaseException as exc:  # noqa: BLE001 - propagated by _check
            self.error = exc
            self.process.kill()

    def command(self):
        # Opening an anonymous file allocates no run data. A zero
        # scratch allowance doesn't even open the file.
        if self.scratch:
            self.temp = tempfile.TemporaryFile(dir=self.folder)  # noqa: SIM115 - owned by Stream
        fd = self.temp.fileno() if self.temp else 0
        options = config(
            self.mode, self.capacity, fd, self.scratch, self.output, self.lookup
        )
        return [self.root / "qa-exec"], (fd,) if fd else (), self.plan + options

    terminator = END

    def __enter__(self):
        try:
            remaining(self.deadline)
            command, fds, prefix = self.command()
            self.process = subprocess.Popen(
                command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, pass_fds=fds
            )
            self.reader = Thread(target=self._drain, daemon=True)
            self.reader.start()
            self.timer = Thread(target=self._watch, daemon=True)
            self.timer.start()
            self.send(prefix)
            return self
        except BaseException:
            self.__exit__(None, None, None)
            raise

    def _check(self):
        if self.expired:
            raise TimeoutError("SQL time budget exhausted")
        if self.error:
            raise self.error
        if self.process.returncode == 3:
            raise ValueError(
                "SQL capacity exceeded (vectors, lookup, key width, spill runs, scratch or output)"
            )
        if self.process.returncode:
            raise ValueError(
                f"native SQL rejected a frame or expression ({self.process.returncode})"
            )

    def send(self, data):
        remaining(self.deadline)
        try:
            self.process.stdin.write(data)
        except BrokenPipeError:
            self.process.wait(timeout=remaining(self.deadline))
            self._check()
            raise

    def partial(self, data):
        # Transport is byte framed. No inspection of keys or measures.
        if not data:
            return
        stride = int.from_bytes(self.plan[96:104], "little")
        if self.mode != 2 or not stride or len(data) % stride or len(data) > 8 * MIB:
            raise ValueError("partial frame boundary")
        self.send(FRAME.pack(len(data), len(data) // stride))
        self.send(data)

    def finish(self):
        if self.done:
            raise ValueError("duplicate finalization")
        self.send(self.terminator)
        try:
            self.process.stdin.close()
        except BrokenPipeError:
            pass
        self.process.wait(timeout=remaining(self.deadline))
        self.reader.join()
        self._check()
        self.spill = os.fstat(self.temp.fileno()).st_size if self.temp else 0
        if self.spill > self.scratch:
            raise ValueError("SQL scratch reservation exceeded")
        self.done = True
        return bytes(self.data)

    def __exit__(self, *_):
        self.stop.set()
        if self.process:
            if self.process.poll() is None:
                self.process.kill()
            self.process.wait()
            try:
                self.process.stdin.close()
            except BrokenPipeError:
                pass
            if self.reader and self.reader.ident:
                self.reader.join()
            self.process.stdout.close()
        if self.timer and self.timer.ident:
            self.timer.join()
        if self.temp:
            self.temp.close()
        self.data.clear()


# Pins identify immutable, directly authored Linux AArch64 image bytes.
IMAGES = {
    "qa-bind": "f45ba27aebe451f1901fa0b3b1553e2125baea4ebf38fb611e48ebc9d6e61fa4",
    "qa-exec": "90ae11dfb743e8267381ccd104bf90a4aa300c774a9467224f8246369bea5906",
    "qa-route": "256362ec89c90215d3d89bd2724a32468a7e7207598b46a295ec8d2db6a80fcd",
}


def verify(root):
    from hashlib import sha256

    for name, sha in IMAGES.items():
        p = Path(root) / name
        if not os.access(p, os.X_OK) or sha256(p.read_bytes()).hexdigest() != sha:
            raise ValueError("missing or unrecognized analytical binary " + name)
    return sha256("".join(IMAGES.values()).encode()).hexdigest()
