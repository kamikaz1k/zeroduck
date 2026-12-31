"""Immutable, bounded query pages over a publisher-verified snapshot.

Only the publisher transposes ZDI1. Readers keep one descent path per tree.
Directory keys are inclusive, so a key spanning a page boundary visits both.
File IDs are dense ordinals within *this root*, never addresses across pins.
"""

import json
import os
import re
import tempfile
import zlib
from collections import OrderedDict
from dataclasses import dataclass
from hashlib import sha256
from itertools import islice
from pathlib import Path
from struct import Struct

RAW = 256 << 10
PACKED = RAW + 1024
FAN = 128
DEPTH = 10
POST_N = 8192
FILE_N = 64
LIMIT = (1 << 63) - 1
S32 = 1 << 31
MIB = 1 << 20
DATA_CAP = 98_000_000
GROUP_CAP = 8 << 20
POST = Struct("<iQQ")
FILE = Struct("<32s16sIHH")
SPAN = Struct("<III32s")
MAGIC = "ZDR1"


def signed_mask(mask):
    # SQLite INTEGER is signed. Preserve group 63 without using floating point.
    integer(mask, 1, (1 << 64) - 1)
    return mask - (1 << 64) if mask >> 63 else mask


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def integer(x, a=0, b=LIMIT):
    check(type(x) is int and a <= x <= b, "integer outside domain")
    return x


def hexword(s, length=64):
    check(type(s) is str and len(s) == length and re.fullmatch("[0-9a-f]+", s), "bad digest")
    return s


def digest(body):
    return sha256(body).hexdigest()


def encode(obj):
    return json.dumps(obj, separators=(",", ":"), allow_nan=False, sort_keys=True).encode()


def chunks(rows, cap):
    it = iter(rows)
    while batch := list(islice(it, cap)):
        yield batch
        # Release this batch before materializing any of the next one.
        del batch


@dataclass(frozen=True)
class Blob:
    sha: str
    size: int
    tag: str

    def __post_init__(self):
        hexword(self.sha)
        integer(self.size, 1, DATA_CAP)
        check(type(self.tag) is str and re.fullmatch('"[a-f0-9]{32}"', self.tag), "bad ETag")

    def ref(self):
        return [self.sha, self.size, self.tag]


class Local:
    """Local control with the same immutable references and byte ranges."""

    def __init__(self, folder, data=None):
        self.folder = Path(folder)
        self.folder.mkdir(exist_ok=True, parents=True)
        self.data = Path(data) if data else self.folder
        self.mode = "disk"

    def put(self, raw, kind="index"):
        sha = digest(raw)
        obj = Blob(sha, len(raw), '"' + sha[:32] + '"')
        path = (self.folder if kind == "index" else self.data) / sha
        if path.exists():
            check(path.read_bytes() == raw, "object collision")
        else:
            with path.open("xb") as f:
                check(f.write(raw) == len(raw), "short object write")
        return obj

    def span(self, obj, lo, hi, kind):
        check(0 <= lo < hi <= obj.size, "local range")
        path = (self.folder if kind == "index" else self.data) / obj.sha
        with path.open("rb") as f:
            check(os.fstat(f.fileno()).st_size == obj.size, "local size")
            f.seek(lo)
            raw = f.read(hi - lo)
            check(len(raw) == hi - lo, "short local read")
            return raw


def store_page(sink, buf):
    check(0 < len(buf) <= RAW, "oversized decoded page")
    raw = zlib.compress(buf, 1)
    check(len(raw) <= PACKED, "oversized compressed page")
    ref = sink.put(raw)
    check(ref.sha == digest(raw) and ref.size == len(raw), "wrong page acknowledgement")
    return ref.ref()


def decode_page(raw, blob):
    check(len(raw) == blob.size <= PACKED and digest(raw) == blob.sha, "wrong page")
    d = zlib.decompressobj()
    buf = d.decompress(raw, RAW + 1)
    check(0 < len(buf) <= RAW and d.eof and not d.unused_data and not d.unconsumed_tail, "page length")
    return buf


def check_node(r, kind, level=None):
    check(isinstance(r, list) and len(r) == 5, "malformed link")
    lo, hi, count, depth, obj = r
    integer(count, 1)
    integer(depth, 0, DEPTH)
    if level is not None:
        check(level == depth, "wrong depth")
    if kind == "post":
        integer(lo, -S32, S32 - 1)
        integer(hi, lo, S32 - 1)
    else:
        integer(lo)
        integer(hi, lo)
        check(hi - lo + 1 == count, "sparse inventory")
    if depth == 0:
        integer(count, 1, POST_N if kind in ("post", "alias") else FILE_N)
    check(Blob(*obj).size <= PACKED, "oversized page reference")


def build_tree(sink, kind, leaves, fan=FAN, *, pool=None):
    """Carry at most FAN child references per level. Publish parents in order."""
    integer(fan, 2, FAN)
    stack = [[] for _ in range(DEPTH + 1)]

    def push(r):
        check_node(r, kind)
        d = r[3]
        if stack[d]:
            prev = stack[d][-1][1]
            check(prev <= r[0] if kind == "post" else prev + 1 == r[0], "disordered children")
        stack[d].append(r)
        if len(stack[d]) == fan:
            flush(d)

    def flush(d):
        kids = stack[d]
        stack[d] = []
        check(d < DEPTH, "tree too deep")
        push([kids[0][0], kids[-1][1], sum(r[2] for r in kids), d + 1, store_page(sink, encode(kids))])

    def save(leaf):
        lo, hi, n, body = leaf
        return lo, hi, n, store_page(sink, body)

    def written():
        if pool is None:
            yield from map(save, leaves)
            return
        # Executor.map can eagerly consume its input. Submit at most six
        # complete leaves, and only push verified links in source order.
        for window in chunks(leaves, 6):
            yield from pool.map(save, window)

    last = None
    for lo, hi, n, link in written():
        if last is not None:
            check(lo >= last if kind == "post" else lo == last + 1, "disordered pages")
        push([lo, hi, n, 0, link])
        last = hi
    for d, refs in enumerate(stack):
        if not refs:
            continue
        if len(refs) == 1 and not any(stack[d + 1 :]):
            return refs[0]
        flush(d)
    return None


def posting_leaves(rows, cap=POST_N):
    integer(cap, 1, POST_N)
    last = None
    for batch in chunks(rows, cap):
        body = bytearray()
        for k, i, mask in batch:
            integer(k, -S32, S32 - 1)
            integer(i)
            integer(mask, 1, (1 << 64) - 1)
            check(last is None or (k, i) > last, "duplicate or unordered posting")
            body.extend(POST.pack(k, i, mask))
            last = (k, i)
        yield batch[0][0], batch[-1][0], len(batch), body


def file_record(blob, tail, extents):
    n, rem = divmod(len(extents), SPAN.size)
    check(not rem and 1 <= n <= 64 and 8 < len(tail) <= 65535, "file dimensions")
    body = FILE.pack(bytes.fromhex(blob.sha), bytes.fromhex(blob.tag[1:-1]), blob.size, len(tail), n)
    return body + tail + extents


def file_leaves(records, cap=FILE_N):
    integer(cap, 1, FILE_N)
    start = n = 0
    buf = bytearray()
    for record in records:
        check(0 < len(record) <= RAW, "descriptor too large")
        if len(buf) + len(record) > RAW or n >= cap:
            yield start, start + n - 1, n, buf
            start += n
            n = 0
            buf = bytearray()
        buf.extend(record)
        n += 1
    if n:
        yield start, start + n - 1, n, buf


def decode_files(buf, n):
    pos = 0
    result = []
    for _ in range(n):
        sha, tag, size, foot, ng = FILE.unpack_from(buf, pos)
        pos += FILE.size
        check(1 <= ng <= 64 and 8 < foot < size - 4, "file dimension")
        blob = Blob(sha.hex(), size, '"' + tag.hex() + '"')
        tail = buf[pos : pos + foot]
        check(
            tail[-4:] == b"PAR1" and int.from_bytes(tail[-8:-4], "little") + 8 == foot, "bad Parquet footer"
        )
        pos += foot
        spans = []
        prev = 4
        for _ in range(ng):
            a, b, rows, h = SPAN.unpack_from(buf, pos)
            check(
                prev <= a < b <= size - foot and b - a <= GROUP_CAP and 0 < rows <= 1 << 24,
                "invalid group extent",
            )
            spans.append((a, b, rows, h))
            prev = b
            pos += SPAN.size
        result.append((blob, tail, spans))
    check(pos == len(buf), "trailing descriptor bytes")
    return result


def seal(sink, meta, files, postings, mandatory=None, *, aliases=None):
    """The receipt is the only admission capability. Publish it last."""
    kind = "alias" if aliases else "file"
    check_node(files, kind)
    check(files[:3] == [0, meta["files"] - 1, meta["files"]], "incomplete inventory")
    check(postings or mandatory, "uncovered inventory")
    if postings:
        check_node(postings, "post")
    if mandatory:
        check_node(mandatory, "post")
    if aliases:
        check_node(aliases, "file")
    root = dict(format=MAGIC, meta=meta, inventory=files, hits=postings, scan=mandatory, templates=aliases)
    return dict(format=MAGIC, identity=meta["identity"], root=store_page(sink, encode(root)))


def write_ticket(path, ticket):
    path = Path(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    check(not path.exists(), "choose a fresh pin file")
    with tempfile.NamedTemporaryFile("wb", dir=path.parent, delete=False) as f:
        f.write(encode(ticket))
        f.flush()
        os.fsync(f.fileno())
    try:
        os.link(f.name, path)
    finally:
        Path(f.name).unlink()


def read_ticket(path):
    with open(path, "rb") as f:
        data = f.read(8193)
    check(len(data) <= 8192, "pin too large")
    return json.loads(data)


class Directory:
    """Read-only, fixed-size page cache. Files are resolved by ordinal on demand."""

    # Subclasses with a different inventory layout must also distinguish
    # both the outer ticket and its content-addressed root.
    magic = MAGIC
    field = 2

    def __init__(self, wire, ticket, *, byte_limit=256 * MIB, get_limit=16384, cache=8):
        self.wire = wire
        self.left = integer(byte_limit, 1)
        self.calls = integer(get_limit, 1)
        self.cap = integer(cache, 0, 32)
        self.cache = OrderedDict()
        self.gets = self.size = self.high = self.peak = 0
        self.pending_peak = 0
        self.last = None
        self.template = None
        check(ticket["format"] == self.magic, "wrong ticket")
        self.root = root = json.loads(self.page(ticket["root"]))
        check(root["format"] == self.magic and ticket["identity"] == root["meta"]["identity"], "unrelated pin")
        self.meta = m = root["meta"]
        self.count = integer(m["files"], 1)
        integer(m["groups"], self.count, self.count * 64)
        integer(m["rows"], m["groups"])
        integer(m["size"], 1)
        check(m["identity"]["field"] == self.field, "bad field")
        hexword(m["source"])
        self.alias = root["templates"] is not None
        check_node(root["inventory"], "alias" if self.alias else "file")
        check(root["inventory"][:3] == [0, self.count - 1, self.count], "incomplete file root")
        check(root["hits"] or root["scan"], "missing coverage")
        if root["scan"]:
            check(root["scan"][:2] == [0, 0], "invalid mandatory stream")
        for name in ("hits", "scan"):
            if root[name] is not None:
                check_node(root[name], "post")
        if self.alias:
            check_node(root["templates"], "file")

    def request(self, ref, pool=None):
        # All budget and cache decisions belong to the caller. A worker
        # may only fetch an already selected, already charged page.
        obj = Blob(*ref)
        check(obj.size <= PACKED, "page byte cap")
        if obj in self.cache:
            self.cache.move_to_end(obj)
            return None, self.cache[obj]
        check(
            self.calls >= 1 and obj.size <= self.left,
            f"Index transfer budget exhausted after {self.gets} pages and {self.size} bytes.",
        )
        self.calls -= 1
        self.left -= obj.size
        self.size += obj.size
        self.gets += 1
        if pool is None:
            return obj, self.wire.span(obj, 0, obj.size, "index")
        return obj, pool.submit(self.wire.span, obj, 0, obj.size, "index")

    def accept(self, job, *, retain=True):
        obj, raw = job
        if obj is None:
            return raw
        buf = decode_page(raw if isinstance(raw, bytes) else raw.result(), obj)
        self.high = max(self.high, len(buf))
        if self.cap and retain:
            if obj not in self.cache and len(self.cache) == self.cap:
                self.cache.popitem(last=False)
            self.cache[obj] = buf
            self.peak = max(self.peak, sum(len(b) for b in self.cache.values()))
        return buf

    def page(self, ref):
        return self.accept(self.request(ref))

    def children(self, r, kind):
        payload = self.page(r[4])
        v = json.loads(payload)
        check(isinstance(v, list) and 1 <= len(v) <= FAN, "directory fanout")
        n = 0
        prior = None
        for item in v:
            check_node(item, kind, r[3] - 1)
            if prior is not None:
                check(
                    prior <= item[0] if kind == "post" else prior + 1 == item[0], "out of order directory"
                )
            prior = item[1]
            n += item[2]
        check((v[0][0], v[-1][1], n) == tuple(r[:3]), "incomplete child set")
        return v

    def records(self, name, select):
        """select sends signed bounds, including exact keys, to the ZeroLang binder."""
        root = self.root[name]
        if root is None:
            return

        def visit(nodes):
            for r in select(nodes):
                if r[3]:
                    yield from visit(self.children(r, "post"))
                    continue
                body = self.page(r[4])
                check(len(body) == r[2] * POST.size, "truncated posting")
                values = []
                prev = None
                for key, i, mask in POST.iter_unpack(body):
                    check(
                        i < self.count and mask != 0 and (prev is None or prev < (key, i)),
                        "disordered posting",
                    )
                    values.append((key, key, i, mask))
                    prev = (key, i)
                check(values[0][0] == r[0] and values[-1][0] == r[1], "posting edge mismatch")
                for _, _, i, mask in select(values):
                    yield i, mask

        prev = -1
        for i, mask in visit([root]):
            check(i > prev, "duplicate file in posting chain")
            prev = i
            yield i, mask

    def route(self, i, template=False):
        r = self.root["templates" if template else "inventory"]
        check(r[0] <= i <= r[1], "unmapped file")
        alias = not template and self.alias
        while r[3]:
            r = next(c for c in self.children(r, "alias" if alias else "file") if c[0] <= i <= c[1])
        return r

    def leaf(self, r, raw, alias):
        if alias:
            check(len(raw) == r[2] * ALIAS.size, "bad virtual inventory")
            items = raw
        else:
            items = decode_files(raw, r[2])
        return (r[0], r[1], items)

    def window(self, ids, pool, width):
        # Inventory leaves have disjoint bounds. Deduplicate within a
        # frame and consume in file order, regardless of completion order.
        # No prefetch past the native frame, including during a full scan.
        integer(width, 1, 16)
        check(1 <= len(ids) <= 64 and all(a < b for a, b in zip(ids, ids[1:])), "file window")
        if pool is None or width == 1 or len(ids) == 1:
            for i in ids:
                yield self.locate(i)
            return
        leaves = []
        for i in ids:
            if self.last and self.last[0] <= i <= self.last[1]:
                check(not leaves, "nonmonotone inventory")
                yield self.locate(i)
            else:
                if not leaves or i > leaves[-1][0][1]:
                    leaves.append((self.route(i), []))
                leaves[-1][1].append(i)
        for batch in chunks(leaves, width):
            jobs = [self.request(r[4], pool) for r, _ in batch]
            self.pending_peak = max(self.pending_peak, sum(job[0] is not None for job in jobs))
            for (r, ordinals), job in zip(batch, jobs, strict=True):
                # This monotone cursor needs just the last leaf. A second
                # copy in the LRU would evict the next directory ancestors.
                self.last = self.leaf(r, self.accept(job, retain=False), self.alias)
                for i in ordinals:
                    yield self.locate(i)
            del jobs, job

    def locate(self, i, *, template=False):
        slot = self.template if template else self.last
        alias = not template and self.alias
        if not slot or not slot[0] <= i <= slot[1]:
            r = self.route(i, template)
            slot = self.leaf(r, self.page(r[4]), alias)
            if template:
                self.template = slot
            else:
                self.last = slot
        j = i - slot[0]
        if alias:
            ordinal, obj, token = ALIAS.unpack_from(slot[2], j * ALIAS.size)
            check(ordinal == i and token == alias_token(ordinal, obj), "wrong virtual file")
            return self.locate(obj, template=True)
        return slot[2][j]


# Explicitly model logical files over a small, complete physical sample.
# No virtual row is silently dropped. The sample may be reused by many ordinals.
ALIAS = Struct("<QH16s")


def alias_token(i, obj):
    return sha256(ALIAS_KEY.pack(i, obj)).digest()[:16]


ALIAS_KEY = Struct("<QH")
