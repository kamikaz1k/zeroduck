"""ZQW2. One reply stream per authenticated dedicated-worker request.

Each frame carries a sequence and a bounded payload. A single final receipt
binds every decoded byte and all reads to the original request. A consumer
must discard the entire merge if any check fails, including after the last
record. There is no replay, remote checkpoint or persistent worker state.
"""

from __future__ import annotations

import json
import struct
import zlib
from hashlib import sha256

from qa_native import FRAME_BYTES, remaining
from qa_wire import ROW_BYTES
from r2_pages import check, encode, integer

RPC = "ZQW2"
HEADER = struct.Struct("!BII")
RAW, COMPRESSED, COMMIT = range(3)
RECEIPT = 2048


def reservation(limit, width):
    """Worst possible body size. Never rely on a chosen compression ratio."""
    return limit + HEADER.size * ((limit + width - 1) // width + 1) + RECEIPT


class Sender:
    def __init__(self, write, deadline, cancelled, budget):
        self.write, self.deadline, self.cancelled = write, deadline, cancelled
        self.left = budget
        self.sha = sha256()
        self.frames = self.size = 0

    def send(self, kind, body):
        remaining(self.deadline)
        check(not self.cancelled(), "analytical stream cancelled")
        packet = HEADER.pack(kind, self.frames, len(body)) + body
        check(len(packet) <= self.left, "analytical stream exchange budget")
        self.left -= len(packet)
        self.write(packet)

    def partial(self, data):
        # Native batches never split a record. A row wider than 64 KiB
        # must travel alone. The receiver also checks the exact bound
        # derived from its own independently bound plan.
        check(0 < len(data) <= ROW_BYTES, "analytical batch bound")
        coded = zlib.compress(data, 1)
        if len(coded) < len(data):
            self.send(COMPRESSED, coded)
        else:
            self.send(RAW, data)
        self.sha.update(data)
        self.frames += 1
        self.size += len(data)

    def finish(self, receipt):
        body = encode(dict(receipt, sha=self.sha.hexdigest(), frames=self.frames, size=self.size))
        check(len(body) <= RECEIPT, "analytical receipt size")
        self.send(COMMIT, body)


def receive(response, emit, limit, width, stride, budget, deadline):
    """Receive, validate and forward one complete block at a time."""
    check(32 <= stride <= ROW_BYTES and stride % 32 == 0
          and width == max(1, FRAME_BYTES // stride) * stride, "analytical frame width")
    used = frames = decoded = 0
    sha = sha256()
    short = False

    def read(n):
        nonlocal used
        remaining(deadline)
        used += n
        check(used <= budget, "analytical stream exchange budget")
        data = response.read(n)
        check(len(data) == n, "truncated analytical stream")
        return data

    while True:
        kind, seq, n = HEADER.unpack(read(HEADER.size))
        check(seq == frames, "analytical stream sequence")
        if kind == COMMIT:
            payload = read(integer(n, 1, RECEIPT))
            reply = json.loads(payload)
            check(
                isinstance(reply, dict)
                and encode(reply) == payload
                and integer(reply["size"]) == decoded
                and integer(reply["frames"]) == frames
                and reply["sha"] == sha.hexdigest()
                and not response.read(1),
                "analytical stream final receipt",
            )
            return reply, used
        check(kind in (RAW, COMPRESSED) and not short, "analytical stream framing")
        data = read(integer(n, 1, width))
        if kind == COMPRESSED:
            z = zlib.decompressobj()
            try:
                data = z.decompress(data, width + 1)
            except zlib.error as error:
                raise ValueError("invalid analytical stream compression") from error
            check(z.eof and not z.unconsumed_tail and not z.unused_data
                  and n < len(data), "analytical compressed batch")
        decoded += len(data)
        check(
            0 < len(data) <= width and not len(data) % stride and decoded <= limit,
            "analytical stream record boundary",
        )
        short = len(data) < width
        sha.update(data)
        emit(data)
        frames += 1
