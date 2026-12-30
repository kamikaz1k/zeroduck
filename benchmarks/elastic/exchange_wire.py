"""One bounded half-duplex RPC at a time between a guest and the Mac."""

import json
import os
import select
import struct
from time import monotonic

from r2_pages import MIB, check, encode, integer

HEADER = struct.Struct("<II")
MAX = 8 * MIB + 37
DUCK_SHA = "d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627"


class Link:
    def __init__(self, source, sink):
        self.source = source
        self.sink = sink

    @staticmethod
    def timeout(deadline):
        if deadline is None:
            return None
        t = deadline - monotonic()
        if t <= 0:
            raise TimeoutError("delivery deadline")
        return t

    def send(self, meta, raw=b"", deadline=None):
        head = encode(meta)
        integer(len(head), 1, 4096)
        integer(len(raw), 0, MAX)
        for buf in (HEADER.pack(len(head), len(raw)) + head, raw):
            part = memoryview(buf)
            while part:
                if not select.select([], [self.sink], [], self.timeout(deadline))[1]:
                    raise TimeoutError("worker input blocked")
                try:
                    n = os.write(self.sink, part[:65536])
                except BlockingIOError:
                    continue
                if n <= 0:
                    raise BrokenPipeError()
                part = part[n:]

    def read(self, n, deadline):
        buf = bytearray()
        while len(buf) < n:
            if not select.select([self.source], [], [], self.timeout(deadline))[0]:
                raise TimeoutError("worker reply blocked")
            block = os.read(self.source, min(n - len(buf), 65536))
            if not block:
                raise EOFError("worker pipe closed")
            buf.extend(block)
        return bytes(buf)

    def receive(self, deadline=None):
        m, n = HEADER.unpack(self.read(HEADER.size, deadline))
        integer(m, 1, 4096)
        integer(n, 0, MAX)
        raw = self.read(m, deadline)
        meta = json.loads(raw)
        check(encode(meta) == raw and type(meta) is dict, "invalid delivery frame")
        return meta, self.read(n, deadline)
