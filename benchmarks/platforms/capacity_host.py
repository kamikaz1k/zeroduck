"""Optional, low-duty Mac pacing for a single local, read-only benchmark.

The regular runner waits for green pressure. In a long-running warning,
use the measured change in swap-outs plus independent headroom signals.
A single warning sample never suffices. No system settings are changed.
"""

import os
import re
import shutil
import subprocess
import sys
from collections import deque
from time import monotonic, sleep

from r2_pages import MIB, check

WINDOW = 60
MAX_SWAP = 32 * MIB
STOP = "host busy, stopping before the next query"


def metric(text, pattern):
    m = re.search(pattern, text)
    check(m is not None, "missing Mac pressure metric")
    return int(m[1])


def sample():
    def read(*cmd):
        return subprocess.check_output(cmd, text=True, timeout=5)

    pressure = int(read("sysctl", "-n", "kern.memorystatus_vm_pressure_level"))
    check(pressure in (1, 2), "critical or unknown Mac memory pressure")
    v = read("vm_stat")
    page = metric(v, r"page size of (\d+) bytes")
    return dict(
        pressure=pressure,
        free_pct=metric(read("memory_pressure", "-Q"), r"free percentage: (\d+)%"),
        file_mib=metric(v, r"File-backed pages:\s+(\d+)") * page // MIB,
        throttled=metric(v, r"Pages throttled:\s+(\d+)"),
        swapouts=metric(v, r"Swapouts:\s+(\d+)") * page,
        load_pct=round(os.getloadavg()[0] * 100 / os.cpu_count(), 1),
        disk_gib=shutil.disk_usage(".").free // (1024 * MIB),
    )


def permits(row):
    """Both the study and the offline receipt audit enforce these limits."""
    return (
        row["pressure"] in (1, 2)
        and row["disk_gib"] >= 48
        and row["throttled"] == 0
        and row["free_pct"] >= 35
        and row["file_mib"] >= 3072
        and 0 <= row["load_pct"] <= 70
        and row["span_s"] >= WINDOW
        and 0 <= row["swap_bytes"] <= MAX_SWAP
    )


class MacPacing:
    def __init__(self):
        self.history = deque()
        self.last = None

    def consider(self, now, snapshot):
        r = dict(snapshot)
        check(r["pressure"] in (1, 2), "critical or unknown Mac memory pressure")
        check(r["disk_gib"] >= 48, "Mac free space reserve")
        total = r.pop("swapouts")
        h = self.history
        if h:
            check(h[-1][1] <= total and h[-1][0] <= now, "Mac counter reset")
        h.append((now, total))
        while len(h) > 1 and h[1][0] <= now - WINDOW:
            h.popleft()
        r.update(span_s=int(now - h[0][0]), swap_bytes=total - h[0][1])
        self.last = r
        return permits(r)

    def wait(self):
        check(sys.platform == "darwin", "Mac pacing requires macOS")
        # One serial query at a time with a full two-second gap. No
        # sampler runs inside the timed query or in a compute container.
        sleep(2)
        for delay in range(0, 301, 5):
            if self.consider(monotonic(), sample()):
                return delay + 2
            check(delay < 300, STOP)
            if delay % 60 == 0:
                print("waiting for Mac", self.last, flush=True)
            sleep(5)
