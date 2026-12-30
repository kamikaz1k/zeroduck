"""Compact Thrift projection shared by the R2 studies. No dataset or engine dependencies."""

import io
import struct

if not __debug__:
    raise RuntimeError("footer checks require assertions")


def natural(n):
    assert n >= 0
    return bytes([(n & 127) | 128]) + natural(n >> 7) if n >= 128 else bytes([n])


class Groups:
    """Select whole row-group records from this pinned compact Thrift footer.

    Keep the original chunk offsets, types and metadata. Patch the total
    row count and the list of groups. All unprojected bytes are holes in
    a disposable sparse file. Use only with the studies’ verified physical layouts.
    """

    def __init__(self, footer, counts):
        self.counts = counts
        self.raw = raw = footer[:-8]
        assert footer[-4:] == b"PAR1" and len(raw) == int.from_bytes(footer[-8:-4], "little")
        stream = io.BytesIO(raw)

        def byte():
            return stream.read(1)[0]

        def number():
            n = 0
            for i in range(0, 70, 7):
                b = byte()
                n |= (b & 127) << i
                if b < 128:
                    return n
            raise ValueError("invalid integer")

        def skip(kind):
            if kind in (1, 2):
                return
            if kind == 3:
                byte()
            elif kind in (4, 5, 6):
                number()
            elif kind == 7:
                stream.seek(8, 1)
            elif kind == 8:
                stream.seek(number(), 1)
            elif kind in (9, 10):
                head = byte()
                n = head >> 4
                if n == 15:
                    n = number()
                for _ in range(n):
                    skip(head & 15)
            elif kind == 12:
                while code := byte():
                    if code < 16:
                        number()
                    skip(code & 15)
            else:
                raise ValueError("unsupported footer value")

        field = 0
        while code := byte():
            field = field + (code >> 4) if code > 15 else number() >> 1
            if field == 3:
                self.start = stream.tell()
                assert code & 15 == 6 and number() == 2 * sum(counts)
                self.stop = stream.tell()
            elif field == 4:
                assert code & 15 == 9
                self.lists = stream.tell()
                header = byte()
                assert header & 15 == 12
                n = header >> 4
                if n == 15:
                    n = number()
                assert n == len(counts)
                self.records = []
                for _ in counts:
                    at = stream.tell()
                    skip(12)
                    self.records.append(raw[at : stream.tell()])
                self.end = stream.tell()
            else:
                skip(code & 15)
        assert stream.tell() == len(raw)
        assert self.choose(range(len(counts))) == footer

    def choose(self, indices):
        n = len(indices)
        assert n and list(indices) == sorted(set(indices))
        tag = bytes([(min(n, 15) << 4) | 12]) + (natural(n) if n >= 15 else b"")
        rows = sum(self.counts[i] for i in indices)
        out = (
            self.raw[: self.start]
            + natural(rows * 2)
            + self.raw[self.stop : self.lists]
            + tag
            + b"".join(self.records[i] for i in indices)
            + self.raw[self.end :]
        )
        return out + struct.pack("<I", len(out)) + b"PAR1"
