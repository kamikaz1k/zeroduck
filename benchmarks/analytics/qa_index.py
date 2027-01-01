"""Immutable analytical directory. Only the native selector tests key ranges
and unions masks. The driver multiplexes monotone page streams by file id.
"""

from __future__ import annotations

import base64
import heapq
import itertools
import json
import struct
import subprocess
from collections import OrderedDict
from pathlib import Path
from threading import Timer

from qa_native import remaining
from qa_wire import routing, schema
from r2_pages import MIB, Blob, Directory, check, check_node, digest, hexword, integer

FORMAT = "ZQA1"
LENGTH = struct.Struct("<I")
HEADER = struct.Struct("<IiII")
PAIR = struct.Struct("<ii")


class Catalog(Directory):
    """Use the same bounded page and posting traversal as the ZDR1 worker.

    The formats have separate roots. The original packaged worker validates
    a fixed field and can use templates. ZQA1 binds a schema and always
    requires physical files. Keep both root validators format-specific.
    """

    def __init__(self, wire, pin, *, byte_limit=256 * MIB, get_limit=16384, cache=8):
        check(pin["format"] == FORMAT, "wrong ticket")
        self.field = integer(pin["identity"]["field"], 1, 63)
        self.wire = wire
        self.left = integer(byte_limit, 1)
        self.calls = integer(get_limit, 1)
        self.cap = integer(cache, 0, 32)
        self.cache = OrderedDict()
        self.gets = self.size = self.high = self.peak = self.pending_peak = 0
        self.last = self.template = None
        self.alias = False
        self.root = root = json.loads(self.page(pin["root"]))
        check(
            root["format"] == FORMAT and pin["identity"] == root["meta"]["identity"],
            "unrelated pin",
        )
        self.meta = meta = root["meta"]
        self.count = integer(meta["files"], 1)
        integer(meta["groups"], self.count, self.count * 64)
        integer(meta["rows"], meta["groups"])
        integer(meta["size"], 1)
        hexword(meta["source"])
        check_node(root["inventory"], "file")
        check(root["inventory"][:3] == [0, self.count - 1, self.count], "incomplete file root")
        check(root["hits"] or root["scan"], "missing coverage")
        for name in ("hits", "scan"):
            if root[name] is not None:
                check_node(root[name], "post")
        if root["scan"]:
            check(root["scan"][:2] == [0, 0], "invalid mandatory stream")
        self.definition = self.meta["schema"]
        self.header = schema(*self.definition, self.field)
        check(
            root["templates"] is None
            and self.meta["source"] == pin["identity"]["manifest"]
            and digest(self.header) == pin["identity"]["schema"],
            "wrong analytical inventory",
        )
        check(
            (self.root["hits"][2] if self.root["hits"] else 0) == self.meta["postings"]
            and bool(self.root["scan"]) == bool(self.meta["mandatory"]),
            "coverage counters",
        )

    def leaf(self, r, raw, alias):
        check(not alias, "no templates in an analytical pin")
        records = []
        start = 0
        for _ in range(r[2]):
            (n,) = LENGTH.unpack_from(raw, start)
            start += LENGTH.size
            check(0 < n <= len(raw) - start, "truncated analytical layout")
            records.append(raw[start : start + n])
            start += n
        check(start == len(raw), "trailing analytical layout")
        return r[0], r[1], records

    def file(self, ordinal):
        ref, footer, groups = json.loads(self.locate(ordinal))
        obj = Blob(*ref)
        check(1 <= len(groups) <= 64 and len(footer) <= 87384, "inventory dimensions")
        return obj, footer, groups


class Selector:
    def __init__(self, root, deadline):
        self.root = Path(root).resolve()
        self.deadline = deadline

    def __enter__(self):
        seconds = remaining(self.deadline)
        self.p = subprocess.Popen(
            [self.root / "qa-route"], stdin=subprocess.PIPE, stdout=subprocess.PIPE
        )
        self.timer = Timer(seconds, self.p.kill)
        self.timer.daemon = True
        self.timer.start()
        return self

    def exchange(self, n, key, width, data):
        remaining(self.deadline)
        check(1 <= n <= 8192 and 0 <= width <= 17, "selector count")
        check(len(data) == n * (width + 1) * 8, "selector framing")
        self.p.stdin.write(HEADER.pack(n, key, width, 0))
        self.p.stdin.write(data)
        self.p.stdin.flush()
        length = n * (8 if width else 1)
        selected = self.p.stdout.read(length)
        check(len(selected) == length, "native selector rejected index data")
        return selected

    def bounds(self, key, values):
        data = b"".join(PAIR.pack(a, b) for a, b, *_ in values)
        flags = self.exchange(len(values), key, 0, data)
        check(max(flags) <= 1, "selector flag")
        return (v for v, hit in zip(values, flags, strict=True) if hit)

    def union(self, n, masks):
        payload = struct.pack(f"<{len(masks) + 1}Q", n, *masks)
        return int.from_bytes(self.exchange(1, 0, len(masks), payload), "little")

    def __exit__(self, typ, *_):
        try:
            if typ is None:
                self.p.stdin.write(bytes(16))
                self.p.stdin.close()
                check(
                    self.p.wait(timeout=remaining(self.deadline)) == 0
                    and not self.p.stdout.read(1),
                    "selector finalization",
                )
        finally:
            self.timer.cancel()
            if self.p.poll() is None:
                self.p.kill()
            self.p.wait()
            self.timer.join()
            try:
                self.p.stdin.close()
            except BrokenPipeError:
                pass
            self.p.stdout.close()


def candidates(directory, selector, keys, stats):
    if not keys:
        for i in range(directory.count):
            yield i, None
        return

    def stream(slot, rows):
        for i, mask in rows:
            yield i, slot, mask

    streams = [stream(0, directory.records("scan", iter))]
    for j, key in enumerate(keys, 1):
        choose = lambda values, k=key: selector.bounds(k, values)
        streams.append(stream(j, directory.records("hits", choose)))
    for i, matches in itertools.groupby(heapq.merge(*streams), key=lambda r: r[0]):
        masks = [0] * len(streams)
        for _, slot, mask in matches:
            check(not masks[slot], "duplicate posting")
            masks[slot] = mask
            stats["hit_groups" if slot else "forced_groups"] += mask.bit_count()
        yield i, masks


def tasks(directory, selector, plan, stats, *, no_index=False):
    ids, keys = routing(plan)
    yield from projected_tasks(directory, selector, ids, [] if no_index else keys, stats)


def projected_tasks(directory, selector, ids, keys, stats):
    """One file assignment at a time. Keep only selected page descriptors."""
    for ordinal, masks in candidates(directory, selector, keys, stats):
        obj, footer, groups = directory.file(ordinal)
        n = len(groups)
        bits = (1 << n) - 1 if masks is None else selector.union(n, masks)
        selected = []
        counts = []
        for j, (rows, cols) in enumerate(groups):
            counts.append(integer(rows, 1, 1 << 20))
            check(len(cols) == len(directory.definition[1]), "chunk count")
            if bits >> j & 1:
                selected.append([j, [cols[i - 1] for i in ids]])
        check(len(selected) == bits.bit_count() and selected, "selected groups")
        stats["files"] += 1
        stats["groups"] += len(selected)
        stats["rows"] += sum(counts[j] for j, _ in selected)
        # Large physical files can be split at row-group boundaries.
        # Keep fixed upper bounds on every byte and GET reservation.
        batch = []
        size = 0
        for j, cols in selected:
            need = sum(p[1] - p[0] for p in cols)
            if batch and (size + need > 12 * MIB or len(batch) >= 16):
                yield [ordinal, obj.ref(), footer, counts, batch]
                batch = []
                size = 0
            batch.append([j, cols])
            size += need
        yield [ordinal, obj.ref(), footer, counts, batch]


def spans(task, ids):
    """Check materialized page spans. Coalesce only gapless column chunks."""
    ordinal, ref, footer, counts, selected = task
    integer(ordinal)
    obj = Blob(*ref)
    check(1 <= len(selected) <= 16 and 1 <= len(counts) <= 64, "batch size")
    for count in counts:
        integer(count, 1, 1 << 20)
    check(len(footer) <= 87384, "footer cap")
    size = len(base64.b64decode(footer, validate=True))
    check(8 < size <= 65535, "footer bounds")
    end = obj.size - size
    result = []
    prev = -1
    last = 4
    for j, columns in selected:
        integer(j, prev + 1, len(counts) - 1)
        prev = j
        check(len(columns) == len(ids), "projection width")
        begin = None
        for lo, hi, sha, optional, codec, pages in columns:
            integer(lo, last, end - 1)
            integer(hi, lo + 1, end)
            hexword(sha)
            integer(optional, 0, 1)
            integer(codec, 0, 2)  # Raw, Snappy or Zstandard. Reject before issuing a range.
            check(1 <= len(pages) <= 16384, "page count")
            n = plain = amount = 0
            for header, coded, decoded, entries, kind in pages:
                integer(kind, 0, 2)
                integer(entries, 0 if kind == 1 else 1, 1 << 20)
                if kind != 1:
                    n += entries
                amount += integer(header, 1, 8 * MIB) + integer(coded, 0, 8 * MIB)
                plain += integer(decoded, 0, 64 * MIB)
            check(amount == hi - lo and n == counts[j] and plain <= 64 * MIB, "invalid page layout")
            if begin is None or last < lo:
                if begin is not None:
                    result.append((obj, begin, last))
                begin = lo
            last = hi
        if begin is not None:
            check(last - columns[0][0] <= 8 * MIB, "row group limit")
            result.append((obj, begin, last))
    check(sum(hi - lo for _, lo, hi in result) <= 12 * MIB, "scan reservation")
    return result
