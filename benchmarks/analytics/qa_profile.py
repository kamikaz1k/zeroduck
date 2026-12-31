"""Diagnostic only, sampled in a separate untimed query on the Linux mirror.

Every slot has a private PID namespace and scratch volume. Include the slot
supervisor, transport and its children. No names or file contents leave it.
"""

import os
import stat
from pathlib import Path
from threading import Event, Thread
from time import monotonic_ns

from r2_pages import check

PERIOD_MS = 5


def snapshot():
    memory = int(Path("/sys/fs/cgroup/memory.current").read_text())
    handles = missed = 0
    disk = {}
    for proc in os.listdir("/proc"):
        if not proc.isdecimal():
            continue
        base = f"/proc/{proc}/fd"
        try:
            entries = os.listdir(base)
        except (FileNotFoundError, ProcessLookupError, PermissionError):
            # A child can be exiting or between fork and exec. Keep the
            # cgroup sample and count incomplete descriptor observations.
            missed += 1
            continue
        handles += len(entries)
        for number in entries:
            try:
                path = f"{base}/{number}"
                if os.readlink(path).startswith("/retained/"):
                    st = os.stat(path)
                    if stat.S_ISREG(st.st_mode):
                        disk[st.st_dev, st.st_ino] = st.st_blocks * 512
            except (FileNotFoundError, ProcessLookupError, PermissionError):
                continue
    return [monotonic_ns() // 1000000, memory, handles, sum(disk.values()), missed]


class Profile:
    def __init__(self):
        self.start = Event()
        self.stop = Event()
        self.error = None
        self.points = []
        self.job = Thread(target=self.sample, daemon=True)
        self.job.start()
        if not self.start.wait(2) or self.error:
            self.stop.set()
            raise ValueError("Linux sampling is unavailable")

    def sample(self):
        try:
            for _ in range(5000):
                self.points.append(snapshot())
                self.start.set()
                if self.stop.wait(PERIOD_MS / 1000):
                    return
            raise ValueError("profile sample capacity exceeded")
        except Exception as exc:  # noqa: BLE001 - re-raised on the caller thread
            self.error = exc
            self.start.set()

    def finish(self):
        self.stop.set()
        self.job.join()
        if self.error:
            raise self.error
        return self.points


def totals(series):
    """Use each slot's latest observation at each tick of a common clock."""
    check(len(series) == 5 and all(s for s in series), "incomplete Linux samples")
    low = max(s[0][0] for s in series)
    high = min(s[-1][0] for s in series)
    check(high > low, "no common sampling interval")
    pos = [0] * 5
    peak = [0, 0, 0]
    gap = reads = 0
    for now in range(low, high + 1, PERIOD_MS):
        summed = [0, 0, 0]
        for i, seq in enumerate(series):
            while pos[i] + 1 < len(seq) and seq[pos[i] + 1][0] <= now:
                pos[i] += 1
            at, *x = seq[pos[i]]
            gap = max(gap, now - at)
            for k in range(3):
                summed[k] += x[k]
        reads += 1
        peak = [max(a, b) for a, b in zip(summed, peak, strict=True)]
    return {
        "period_ms": PERIOD_MS,
        "ticks": reads,
        "max_age_ms": gap,
        "memory": peak[0],
        "descriptors": peak[1],
        "scratch": peak[2],
        "incomplete": sum(int(x[4] > 0) for s in series for x in s),
        "samples": sum(map(len, series)),
        "process_peaks": [[max(x[i] for x in seq) for i in (1, 2, 3)] for seq in series],
    }
