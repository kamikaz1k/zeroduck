"""Copy-on-write ZDR1 pages. Same reader for bootstrap and incremental roots.

Sort edits on disk. Consume each edit exactly once, while visiting only
its old leaf and ancestors. New links carry the same public five fields
as build_tree. For equal posting keys only the writer needs the last file
ordinal of each subtree. It persists that value next to the live catalog.
"""

import json
from itertools import chain, islice

from r2_pages import (
    DEPTH,
    FAN,
    FILE,
    FILE_N,
    POST,
    POST_N,
    RAW,
    SPAN,
    Blob,
    check,
    check_node,
    chunks,
    decode_files,
    decode_page,
    digest,
    encode,
    integer,
    store_page,
)

MASK = (1 << 64) - 1


def split(rows, cap, *, leaf=False):
    """Leave room on both sides of an overflowing node.

    Repacking a full node from the left on every edit would create one
    single-entry sibling per insertion at the low end of the key space.
    """
    buf = []
    size = 0
    for item in rows:
        n = len(item[1]) if leaf else 0
        check(n <= RAW, "oversized leaf record")
        while len(buf) >= cap or size + n > RAW:
            mid = max(1, (len(buf) + 1) // 2)
            yield buf[:mid]
            buf = buf[mid:]
            size = sum(len(r[1]) for r in buf) if leaf else 0
        buf.append(item)
        size += n
    if buf:
        yield buf


def record(kind, key, value):
    if kind == "file":
        check(type(value) is bytes and 0 < len(value) <= RAW, "missing file record")
        return value
    return POST.pack(*key, value & MASK)


def unpack_leaf(kind, link, raw):
    if kind == "file":
        decode_files(raw, link[2])
        pos = 0
        for i in range(link[0], link[1] + 1):
            *_, tail, n = FILE.unpack_from(raw, pos)
            end = pos + FILE.size + tail + n * SPAN.size
            yield (i, 0), raw[pos:end]
            pos = end
        check(pos == len(raw), "incomplete file page")
    else:
        check(len(raw) == link[2] * POST.size, "invalid postings page")
        prev = None
        for k, i, bits in POST.iter_unpack(raw):
            check(bits and (prev is None or prev < (k, i)), "unordered postings")
            if prev is None:
                check(link[0] == k, "posting start")
            prev = (k, i)
            yield prev, POST.pack(k, i, bits)
        check(prev[0] == link[1], "posting end")


class Edits:
    """One-record lookahead on a disk-sorted change stream."""

    def __init__(self, rows, kind):
        self.rows = iter(rows)
        self.kind = kind
        self.key = None
        self.step()

    def step(self):
        row = next(self.rows, None)
        if row is None:
            self.key = None
            return
        k, i, old, new = row
        check(self.key is None or self.key < (k, i), "unordered page edit")
        self.key = (k, i)
        self.old = None if old is None else record(self.kind, self.key, old)
        self.new = None if new is None else record(self.kind, self.key, new)
        check(self.old != self.new, "unchanged edit")

    def touches(self, limit):
        return self.key is not None and (limit is None or self.key <= limit)

    def apply(self, old, limit):
        rows = iter(old)
        row = next(rows, None)
        while self.touches(limit):
            while row is not None and row[0] < self.key:
                yield row
                row = next(rows, None)
            found = row is not None and row[0] == self.key
            check(
                self.old == (row[1] if found else None),
                "old page differs from inventory",
            )
            if self.new is not None:
                yield self.key, self.new
            self.step()
            if found:
                row = next(rows, None)
        if row is not None:
            yield row
            yield from rows


class Pages:
    def __init__(self, lake, counters):
        self.lake, self.c = lake, counters

    def span(self, obj, a, b, kind):
        check(
            kind == "index" and a == 0 and b == obj.size, "expected complete index page"
        )
        raw = self.lake.span(obj, a, b, kind)
        self.c["index_read_bytes"] += len(raw)
        self.c["index_reads"] += 1
        return raw

    def put(self, raw, kind="index"):
        check(kind == "index", "index only")
        obj = self.lake.put(raw)
        check(
            obj.sha == digest(raw) and obj.size == len(raw), "incorrect write receipt"
        )
        self.c["index_write_bytes"] += len(raw)
        self.c["index_writes"] += 1
        return obj

    def read(self, ref):
        obj = Blob(*ref)
        return decode_page(self.span(obj, 0, obj.size, "index"), obj)


class Tree:
    def __init__(self, pages, db, kind, *, fan=64, cap=None):
        check(kind in ("post", "file"), "unknown tree")
        self.pages, self.db, self.kind = pages, db, kind
        self.fan = integer(fan, 2, FAN)
        self.cap = integer(
            cap if cap is not None else (16 if kind == "file" else 2048),
            1,
            FILE_N if kind == "file" else POST_N,
        )

    def high(self, node):
        if self.kind == "file":
            return node[1], 0
        end = self.db.execute(
            "SELECT ordinal FROM ends WHERE sha=?", (node[4][0],)
        ).fetchone()
        check(end is not None, "missing posting fence")
        return node[1], integer(end[0])

    def link(self, lo, high, count, depth, data):
        check(depth <= DEPTH, "too many directory levels")
        ref = store_page(self.pages, data)
        node = [lo, high[0], count, depth, ref]
        check_node(node, self.kind)
        if self.kind == "post":
            self.db.execute(
                """INSERT INTO ends VALUES(?,?,1)
                ON CONFLICT(sha) DO UPDATE SET refs=refs+1""",
                (ref[0], high[1]),
            )
            check(self.high(node) == high, "inconsistent posting fence")
        return node

    def leaves(self, rows):
        n = lo = 0
        raw = bytearray()
        prior = None
        for key, value in rows:
            check(prior is None or prior < key, "unordered inventory")
            check(len(value) <= RAW, "oversized leaf record")
            if n and (n == self.cap or len(raw) + len(value) > RAW):
                yield self.link(lo, prior, n, 0, raw)
                n = 0
                raw.clear()
            if not n:
                lo = key[0]
            raw.extend(value)
            prior = key
            n += 1
        if n:
            yield self.link(lo, prior, n, 0, raw)

    def parents(self, nodes, *, patch=False):
        for v in split(nodes, self.fan) if patch else chunks(nodes, self.fan):
            depth = v[0][3]
            last = None
            count = 0
            for item in v:
                check_node(item, self.kind, depth)
                if last is not None:
                    check(
                        last + 1 == item[0] if self.kind == "file" else last <= item[0],
                        "unordered branch",
                    )
                last = item[1]
                count += item[2]
            yield self.link(v[0][0], self.high(v[-1]), count, depth + 1, encode(v))

    def root(self, nodes):
        it = iter(nodes)
        while True:
            pair = list(islice(it, 2))
            if not pair:
                return None
            if len(pair) == 1:
                return pair[0]
            it = self.parents(chain(pair, it))

    def create(self, rows):
        return self.root(
            self.leaves((key, record(self.kind, key, x)) for key, x in rows)
        )

    def release(self, node):
        if self.kind == "post":
            self.high(node)
            self.db.execute("UPDATE ends SET refs=refs-1 WHERE sha=?", (node[4][0],))
            self.db.execute("DELETE FROM ends WHERE sha=? AND refs=0", (node[4][0],))

    def visit(self, node, limit, edits):
        if not edits.touches(limit):
            yield node
            return
        check_node(node, self.kind)
        raw = self.pages.read(node[4])
        self.release(node)
        if node[3] == 0:
            values = edits.apply(unpack_leaf(self.kind, node, raw), limit)
            for part in split(values, self.cap, leaf=True):
                yield from self.leaves(part)
            return
        children = json.loads(raw)
        check(
            1 <= len(children) <= FAN
            and children[0][0] == node[0]
            and children[-1][1] == node[1]
            and sum(n[2] for n in children) == node[2],
            "broken branch",
        )

        def visit_children():
            for j, child in enumerate(children):
                check_node(child, self.kind, node[3] - 1)
                high = self.high(child) if j + 1 < len(children) else limit
                yield from self.visit(child, high, edits)

        yield from self.parents(visit_children(), patch=True)

    def patch(self, old, rows):
        edits = Edits(rows, self.kind)
        if edits.key is None:
            return old
        if old is None:
            nodes = self.leaves(edits.apply((), None))
        else:
            nodes = self.visit(old, None, edits)
        root = self.root(nodes)
        check(edits.key is None, "missed page edit")
        while root and root[3]:
            children = json.loads(self.pages.read(root[4]))
            if len(children) != 1:
                break
            check_node(children[0], self.kind, root[3] - 1)
            check(root[:3] == children[0][:3], "inconsistent singleton")
            self.release(root)
            root = children[0]
        return root
