"""Process and pipe transport for the private, address-free native ABI."""

from __future__ import annotations

import os
import subprocess
import tempfile
from hashlib import sha256
from pathlib import Path
from threading import Event, Thread
from time import monotonic

from qa_wire import (
    ACTIVE_FIELDS, BLOCK, CONFIRM_BUILD, END, FRAME, config, group_slots, routing, schema,
    statement, text_keys, validate_size,
)

MIB = 1 << 20
FRAME_BYTES = 1 << 16
PREFIX_BYTES = 8 * MIB


class LookupFull(ValueError):
    """Only emitted by a build-side insert before any query rows are read from the probe."""


class FinalOutput:
    """Keep small CSV replies in memory. Stage only the excess on local disk.

    A failed query never opens this object for delivery. The coordinator
    seals it only after both the selector and merger have stopped cleanly.
    """

    def __init__(self, folder=None):
        self.folder = folder
        self.prefix = bytearray()
        self.file = None
        self.total = self.disk = 0
        self.sha = sha256()
        self.sealed = False
        self.room = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.sealed = False
        if self.file:
            self.file.close()
        self.prefix.clear()

    def reserve(self, grant, budget):
        if self.room is not None:
            raise ValueError("cannot reuse a final result")
        self.room = budget.scratch_mib * MIB - grant["lanes"] * grant["worker_scratch"]
        ceiling = self.room + PREFIX_BYTES
        return min(ceiling, budget.output_mib * MIB) if budget.output_mib else ceiling

    def append(self, block, spill):
        self.sha.update(block)
        self.total += len(block)
        n = min(len(block), PREFIX_BYTES - len(self.prefix))
        self.prefix.extend(block[:n])
        if n < len(block):
            # A streaming projection never creates runs. A grouped answer
            # starts only after the last run has been committed.
            self.disk += len(block) - n
            if spill + self.disk > self.room:
                raise ValueError("SQL capacity exceeded (local result scratch)")
            if self.file is None:
                self.file = tempfile.TemporaryFile(dir=self.folder)  # noqa: SIM115
            if self.file.write(block[n:]) != len(block) - n:
                raise ValueError("short local result write")

    def _blocks(self):
        if self.prefix:
            yield self.prefix
        if self.file:
            self.file.seek(0)
            while block := self.file.read(FRAME_BYTES):
                yield block

    def seal(self, spill):
        if self.sealed or self.disk + spill > self.room:
            raise ValueError("SQL capacity exceeded (local result scratch)")
        if self.file:
            actual = sha256()
            for block in self._blocks():
                actual.update(block)
            if actual.digest() != self.sha.digest():
                raise ValueError("local result verification failed")
        self.sealed = True
        return dict(output_bytes=self.total, answer=self.sha.hexdigest(), output_spill=self.disk)

    def write_to(self, target):
        if not self.sealed:
            raise ValueError("answer is incomplete")
        for block in self._blocks():
            if target.write(block) != len(block):
                raise OSError("short output write")


def batch_width(plan):
    """Round down for records such as the 96-byte (INT, COUNT) pair."""
    stride = int.from_bytes(plan[96:104], "little")
    if not 32 <= stride <= 16384 or stride % 32:
        raise ValueError("invalid partial stride")
    return FRAME_BYTES // stride * stride


def remaining(deadline):
    seconds = deadline - monotonic()
    if seconds <= 0:
        raise TimeoutError("SQL time budget exhausted")
    return seconds


def _invoke(root, header, sql, deadline):
    task = statement(header, sql)
    run = subprocess.run(
        [Path(root).resolve() / "qa-bind"],
        input=task,
        stdout=subprocess.PIPE,
        timeout=remaining(deadline),
        check=False,
    )
    if run.returncode:
        failures = {
            2: "invalid or unsupported analytical SQL for the pinned schema",
            3: "SQL capacity exceeded (256 projected values including grouping keys and measures)",
            4: "SQL capacity exceeded (4096 predicate slots including Boolean reductions)",
            5: "SQL capacity exceeded (8192 literal slots including IN alternatives)",
            6: "SQL capacity exceeded (1024 nested expression levels including CASE)",
            7: "SQL capacity exceeded (64 KiB of scalar instructions and literal bytes)",
            8: "unsupported value operation (column supports only COUNT and null tests)",
        }
        if run.stdout or run.returncode not in failures:
            raise RuntimeError(f"unexpected analytical binder failure ({run.returncode})")
        raise ValueError(failures[run.returncode])
    return run.stdout


def bind(root, header, sql, deadline):
    plan = _invoke(root, header, sql, deadline)
    routing(plan)
    return plan


def discover(root, table, fields, indexed, sql, deadline):
    """Ask the native lexer for a conservative name mask per schema window."""
    chosen = {indexed} if indexed is not None else set()
    size = len(sql.encode())
    start = 0
    while start < len(fields):
        window = fields[start:start + 63]
        # Names are variable length. Subdivide only the discovery window.
        # The final active schema still has to fit a single binder packet.
        room = (120 << 10) - max(16384, size + 1) - 4160
        while len(window) > 1 and sum(len(n.encode()) + 1 for n, _ in window) > room:
            window = window[:len(window) // 2]
        if len(window) == 1 and len(window[0][0].encode()) > size:
            # ASCII folding preserves length. Quoting an identifier can
            # only make its spelling longer.
            start += 1
            continue
        names = [(name, "int32") for name, _ in window]
        page = bytearray(schema(table, names, 1))
        page[8:12] = (0x5A5).to_bytes(4, "little")
        response = _invoke(root, page, sql, deadline)
        mask = int.from_bytes(response[:8], "little")
        if len(response) != BLOCK or mask & 1 or mask >> (len(window) + 1) or any(response[8:]):
            raise ValueError("invalid schema discovery response")
        for i in range(1, len(window) + 1):
            if mask & (1 << i):
                chosen.add(start + i)
        start += len(window)
    if len(chosen) > ACTIVE_FIELDS:
        raise ValueError(f"analytical plan needs more than {ACTIVE_FIELDS} fields including the index")
    return sorted(chosen)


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
        emit=None,
        result=None,
    ):
        validate_size(plan)
        if mode not in (1, 2, 3):
            raise ValueError("pipeline entry")
        if not (
            2 <= capacity <= 32768
            and not capacity & (capacity - 1)
            and 0 <= scratch <= 1 << 40
            and 0 < output <= ((1 << 60) if emit is not None or result is not None else PREFIX_BYTES)
            and (emit is None or mode == 1)
            and (result is None or (mode == 2 and result.room is not None))
            and 0 <= lookup <= (64 * MIB if mode == 1 else 0)
        ):
            raise ValueError("query budget outside reader limits")
        self.root, self.plan, self.mode = Path(root).resolve(), plan, mode
        self.capacity, self.scratch, self.output = group_slots(plan, capacity), scratch, output
        self.lookup = lookup
        self.folder, self.deadline = folder, deadline
        self.data = bytearray()
        self.emit = emit
        self.result = result
        self.produced = 0
        self.spill = self.label_spill = 0
        self.rank_spill = 0
        self.rank = []
        self.process = self.temp = self.labels = self.timer = self.reader = None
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
            step = batch_width(self.plan) if self.emit is not None else FRAME_BYTES
            with self.process.stdout as source:
                while block := source.read(step):
                    self.produced += len(block)
                    if self.produced > self.output:
                        raise ValueError("SQL output reservation exceeded")
                    if self.result is not None:
                        spill = self.disk_used() if self.produced > PREFIX_BYTES else 0
                        self.result.append(block, spill)
                    elif self.emit is None:
                        self.data.extend(block)
                    else:
                        # A synchronous handoff propagates backpressure up to
                        # the native write. No unbounded queue or result file.
                        if len(block) % int.from_bytes(self.plan[96:104], "little"):
                            raise ValueError("torn partial record")
                        self.emit(block)
        except BaseException as exc:  # noqa: BLE001 - propagated by _check
            self.error = exc
            self.process.kill()

    def disk_used(self):
        return sum(os.fstat(f.fileno()).st_size for f in (self.temp, self.labels, *self.rank) if f)

    def command(self):
        # Opening an anonymous file allocates no run data. A zero
        # scratch allowance doesn't even open the file.
        if self.scratch:
            self.temp = tempfile.TemporaryFile(dir=self.folder)  # noqa: SIM115 - owned by Stream
            if text_keys(self.plan):
                self.labels = tempfile.TemporaryFile(dir=self.folder)  # noqa: SIM115 - owned by Stream
            width = int.from_bytes(self.plan[96:104], "little")
            limit = int.from_bytes(self.plan[88:96], "little")
            if (self.mode == 2 and int.from_bytes(self.plan[72:80], "little")
                    and (limit * width > 2 * MIB or limit > 32768)):
                for _ in range(2):
                    self.rank.append(tempfile.TemporaryFile(dir=self.folder))  # noqa: SIM115
        fd = self.temp.fileno() if self.temp else 0
        labels = self.labels.fileno() if self.labels else 0
        rank = tuple(f.fileno() for f in self.rank) or (0, 0)
        options = config(
            self.mode, self.capacity, fd, self.scratch, self.output, self.lookup, labels, rank
        )
        packet = self.plan[:BLOCK] + options + self.plan[BLOCK:]
        return [self.root / "qa-exec"], tuple(i for i in (fd, labels, *rank) if i), packet

    terminator = END

    def __enter__(self):
        try:
            remaining(self.deadline)
            command, fds, prefix = self.command()
            self.process = subprocess.Popen(
                command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, pass_fds=fds
            )
            self.reader = Thread(target=self._drain, daemon=True)
            if not self.lookup:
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
                "SQL capacity exceeded (native working set)"
            )
        if self.process.returncode == 4:
            raise ValueError("SQL capacity exceeded (local long-key storage)")
        if self.process.returncode == 5 and self.lookup and not self.produced:
            raise LookupFull("SQL capacity exceeded (join lookup payload)")
        if self.process.returncode == 6:
            raise ValueError("SQL capacity exceeded (local ranking storage)")
        if self.process.returncode == 7:
            raise ValueError("SQL capacity exceeded (local sorted-run scratch)")
        if self.process.returncode == 8:
            raise ValueError("SQL capacity exceeded (output bytes)")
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

    def begin_probe(self):
        """Wait under the same watchdog. A rejected build never reads the probe."""
        if not self.lookup or self.reader.ident is not None:
            raise ValueError("unexpected join barrier")
        self.send(CONFIRM_BUILD)
        try:
            self.process.stdin.flush()
        except BrokenPipeError:
            self.process.wait(timeout=remaining(self.deadline))
            self._check()
            raise
        tag = self.process.stdout.read(8)
        if len(tag) != 8:
            self.process.wait(timeout=remaining(self.deadline))
            self._check()
        if tag != CONFIRM_BUILD[:8]:
            raise ValueError("invalid join acknowledgement")
        self.reader.start()

    def finish(self):
        if self.lookup and self.reader.ident is None:
            raise ValueError("missing join barrier")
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
        self.spill = self.disk_used()
        if self.labels:
            self.label_spill = os.fstat(self.labels.fileno()).st_size
        self.rank_spill = sum(os.fstat(f.fileno()).st_size for f in self.rank)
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
        if self.labels:
            self.labels.close()
        for handle in self.rank:
            handle.close()
        self.data.clear()


# Pins identify immutable, directly authored Linux AArch64 image bytes.
IMAGES = {
    "qa-bind": "ba0fe23257f1b67c9135359443ccf0c1eda98e4ca202eab529ac57978f48454a",
    "qa-exec": "e99642a85e0c028310f5a3d1ff6da66acc54eba0cd207f797e880bed7981cf54",
    "qa-route": "256362ec89c90215d3d89bd2724a32468a7e7207598b46a295ec8d2db6a80fcd",
}


def verify(root):
    for name, sha in IMAGES.items():
        p = Path(root) / name
        if not os.access(p, os.X_OK) or sha256(p.read_bytes()).hexdigest() != sha:
            raise ValueError("missing or unrecognized analytical binary " + name)
    return sha256("".join(IMAGES.values()).encode()).hexdigest()
