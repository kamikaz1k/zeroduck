"""Record the host's load while a timed guest command runs, outside the guest."""
from datetime import datetime, timezone
from pathlib import Path
import csv
import os
import subprocess
import sys
import time


def record(path, label, command, interval=5.0, *, stdout=None):
    # No process names or command lines. The guest's monotonic clock is the
    # sole source of timing data. Load includes the VM and is never a filter.
    with path.open('a', newline='', encoding='utf-8') as log:
        out = csv.writer(log, lineterminator='\n')
        if log.tell() == 0:
            out.writerow(['utc','order','point','elapsed_s','cpus','load_1m','load_5m','load_15m'])
        started = time.monotonic()

        def sample(point):
            now = datetime.now(timezone.utc).isoformat(timespec='seconds')
            out.writerow([now, label, point, f'{time.monotonic()-started:.2f}', os.cpu_count(),
                          *(f'{v:.2f}' for v in os.getloadavg())])
            log.flush()

        if not command:
            sample('snapshot')
            return 0
        sample('start')
        with subprocess.Popen(command, stdout=stdout) as child:
            while True:
                try:
                    result = child.wait(timeout=interval)
                except subprocess.TimeoutExpired:
                    sample('active')
                else:
                    sample('finish' if result == 0 else 'error')
                    return result if result >= 0 else 128-result


if __name__ == '__main__':
    if len(sys.argv)<3:
        raise SystemExit('Usage: host_trace.py PATH ORDER [guest command ...]')
    raise SystemExit(record(Path(sys.argv[1]), sys.argv[2], sys.argv[3:]))
