"""Publisher-only pipe to one Linux ARM64 guest on a development Mac."""

import platform
import struct
import subprocess
import sys
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from time import monotonic

from qa_native import Stream, bind, verify

GUEST = "/inputs/scatter-runtime/cpython-3.13.16-linux-aarch64-gnu/bin/python3.13"


def native_codes(root, header, sql, block):
    deadline = monotonic() + 60
    plan = bind(root, header, sql, deadline)
    with Stream(
        root, plan, 3, capacity=2, scratch=0, output=4 << 20, folder=None, deadline=deadline
    ) as job:
        job.send(block)
        return job.finish()


@contextmanager
def producer(root):
    stamp = verify(root)
    if platform.system() == "Linux":
        yield partial(native_codes, root)
        return
    # Reuse one guest invocation across every row group.
    command = [
        "container",
        "exec",
        "-i",
        "zerolang-parquet",
        "taskset",
        "-c",
        "0",
        GUEST,
        "-B",
        "-S",
        "/scripts/analytics/qa_codes.py",
        "/inputs/analytics",
        stamp,
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as job:

        def send(header, sql, frame):
            text = sql.encode()
            job.stdin.write(struct.pack("<II", len(text), len(frame)))
            job.stdin.write(header)
            job.stdin.write(text)
            job.stdin.write(frame)
            job.stdin.flush()
            length = job.stdout.read(4)
            if len(length) != 4:
                raise ValueError("native posting producer stopped before replying")
            (n,) = struct.unpack("<I", length)
            if n > 4 << 20:
                raise ValueError("invalid routing code length")
            data = job.stdout.read(n)
            if len(data) != n:
                raise ValueError("short routing response")
            return data

        try:
            yield send
            job.stdin.close()
            if job.wait(timeout=30):
                raise ValueError("posting producer failed")
        finally:
            if job.poll() is None:
                job.kill()


def serve(root, stamp):
    if verify(root) != stamp:
        raise ValueError("rebuild the guest images")
    stream, out = sys.stdin.buffer, sys.stdout.buffer
    while size := stream.read(8):
        k, n = struct.unpack("<II", size)
        if k > 16384 or n > (9 << 20) + 16:
            raise ValueError("invalid publication input")
        reply = native_codes(root, stream.read(4096), stream.read(k).decode(), stream.read(n))
        out.write(struct.pack("<I", len(reply)))
        out.write(reply)
        out.flush()


if __name__ == "__main__":
    serve(Path(sys.argv[1]), sys.argv[2])
