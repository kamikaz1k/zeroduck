"""Measure just the Mac-to-guest input pipe at both recorded partial sizes."""

import argparse
from pathlib import Path
from random import Random
from time import monotonic_ns

from fleet import disk
from merge_evidence import pipe_report, reference
from r2_pages import check, encode, integer
from runtime import Process


def probe(block, size):
    # A byte counter over stdin, matching the bridge reader's Process.send.
    # The one-byte marker excludes VM command setup. No SQL or object reads.
    with Process(["sh", "-c", "printf X; exec wc -c"]) as proc:
        check(proc.exact(1) == b"X", "missing guest marker")
        start = monotonic_ns()
        for offset in range(0, size, len(block)):
            proc.send(block[:size - offset])
        sent = monotonic_ns()
        proc.end()
        response = proc.exact(len(str(size)) + 1)
        done = monotonic_ns()
        check(int(response) == size and not proc.read(1), "broken pipe")
        check(not proc.complete(), "unexpected guest diagnostics")
        return dict(
            size=size, send_ns=sent - start, ns=done - start,
            cpu_us=proc.usage["user_us"] + proc.usage["system_us"],
        )


def run(out, count):
    disk()
    check(not out.exists(), "choose new pipe output")
    _, baseline = reference()
    random = Random(1905)
    buf = random.randbytes(65536)
    blocks = []
    for i in range(count + 1):
        sizes = [0] + [r["partial_bytes"] for r in baseline.values()]
        random.shuffle(sizes)
        block = [probe(buf, size) for size in sizes]
        if i:
            blocks.append(block)
        print(i or "warmup", [(r["size"], round(r["send_ns"]/1e6)) for r in block], flush=True)
    pipe_report(blocks)
    with out.open("xb") as f:
        f.write(encode(blocks) + b"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--repeats", type=int, default=10)
    opts = parser.parse_args()
    run(opts.out, integer(opts.repeats, 1, 100))
