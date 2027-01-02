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
from hashlib import sha256
from pathlib import Path
from threading import Timer

from qa_native import discover, remaining
from qa_wire import ACTIVE_FIELDS, NAME_BYTES, identity, pooled_bytes, routing, schema, single_size, unavailable
from r2_pages import DATA_CAP, MIB, Blob, Directory, check, check_node, digest, encode, hexword, integer

FORMAT = "ZQA1"
LENGTH = struct.Struct("<I")
HEADER = struct.Struct("<IiII")
PAIR = struct.Struct("<ii")
FIELD_PAGE = 8 * 63


class Catalog(Directory):
    """Use the same bounded page and posting traversal as the ZDR1 worker.

    The formats have separate roots. The original packaged worker validates
    a fixed field and can use templates. ZQA1 binds a schema and always
    requires physical files. Keep both root validators format-specific.
    """

    def __init__(self, wire, pin, *, byte_limit=256 * MIB, get_limit=16384, cache=8):
        check(pin["format"] == FORMAT, "wrong ticket")
        self.field = integer(pin["identity"]["field"], 1)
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
        self.files = integer(meta["files"], 1)
        empty = integer(meta.get("storage", {}).get("empty_files", 0), 0, self.files)
        self.count = integer(meta.get("masks", self.files), self.files - empty)
        integer(meta["groups"], self.count, self.count * 64)
        integer(meta["rows"], meta["groups"])
        integer(meta["size"], 1)
        hexword(meta["source"])
        self.scan_all = "scan_all" in meta
        if self.scan_all:
            check(self.count and meta["scan_all"] == "publisher scratch exhausted"
                  and root["hits"] is root["scan"] is None
                  and meta["postings"] == 0 and meta["mandatory"] == meta["groups"],
                  "invalid full-scan inventory")
        if self.count:
            check(empty < self.files, "nonempty inventory for empty files")
            check_node(root["inventory"], "file")
            check(root["inventory"][:3] == [0, self.count - 1, self.count], "incomplete file root")
            check(self.scan_all or root["hits"] or root["scan"], "missing coverage")
        else:
            check(root["inventory"] is root["hits"] is root["scan"] is None
                  and meta["rows"] == meta["groups"] == meta["postings"] == meta["mandatory"] == 0,
                  "invalid empty inventory")
        for name in ("hits", "scan"):
            if root[name] is not None:
                check_node(root[name], "post")
        if root["scan"]:
            check(root["scan"][:2] == [0, 0], "invalid mandatory stream")
        self.definition = self.meta["schema"]
        columns = self.definition[1]
        self.width = integer(columns["count"], 1) if isinstance(columns, dict) else len(columns)
        self.mapping = range(1, self.width + 1)
        physical = None if isinstance(columns, dict) else identity(*self.definition, self.field)
        if physical is None:
            self.validate_pages(columns)
        direct = physical is not None and self.width <= 63 and not any(unavailable(k) for _, k in columns)
        self.header = schema(*self.definition, self.field) if direct else None
        check(
            root["templates"] is None
            and self.meta["source"] == pin["identity"]["manifest"]
            and self.field <= self.width
            and (physical is None or digest(physical) == pin["identity"]["schema"]),
            "wrong analytical inventory",
        )
        check(
            (self.root["hits"][2] if self.root["hits"] else 0) == self.meta["postings"]
            and (self.scan_all or bool(self.root["scan"])) == bool(self.meta["mandatory"]),
            "coverage counters",
        )

    def project(self, root, sql, deadline, *, compact=False):
        if (self.header is not None and not compact
                and self.width <= ACTIVE_FIELDS and pooled_bytes(self.header) <= NAME_BYTES):
            return
        table, fields = self.definition
        if isinstance(fields, dict):
            # Verify the very same identity as a flat ZQAW schema, using
            # one page of names at a time. Retain only the matched columns.
            stamp = sha256(b"ZQAW\0[" + encode(table) + b",[")
            ids, selected = [], []
            for page in range(len(fields["pages"])):
                batch = self.field_page(fields, page)
                if page:
                    stamp.update(b",")
                stamp.update(encode(batch)[1:-1])
                start = page * fields.get("step", FIELD_PAGE)
                local = self.field - start
                keep = discover(root, table, batch, local if 0 < local <= len(batch) else None,
                                sql, deadline)
                ids.extend(start + i for i in keep)
                check(len(ids) <= ACTIVE_FIELDS,
                      f"analytical plan needs more than {ACTIVE_FIELDS} fields including the index")
                selected.extend(batch[i - 1] for i in keep)
            stamp.update(b"]," + encode(self.field) + b"]")
            check(stamp.hexdigest() == self.meta["identity"]["schema"], "wrong physical schema pages")
        else:
            ids = discover(root, table, fields, self.field, sql, deadline)
            selected = [fields[i - 1] for i in ids]
        self.mapping = ids
        self.field = ids.index(self.field) + 1
        self.definition = [table, selected]
        self.header = schema(*self.definition, self.field)

    def validate_pages(self, descriptor):
        step = integer(descriptor.get("step", FIELD_PAGE), 1, FIELD_PAGE)
        check(set(descriptor) in ({"count", "pages"}, {"count", "pages", "step"}) and descriptor["count"] == self.width
              and isinstance(descriptor["pages"], list)
              and len(descriptor["pages"]) == (self.width + step - 1) // step,
              "incomplete column directory")

    def field_page(self, descriptor, page):
        batch = json.loads(self.page(descriptor["pages"][page]))
        step = descriptor.get("step", FIELD_PAGE)
        check(isinstance(batch, list) and len(batch) == min(step, self.width - page * step),
              "wrong physical column page length")
        return batch

    def columns(self, chunks, ids):
        if isinstance(chunks, list):
            check(len(chunks) == self.width, "chunk count")
            return [chunks[self.mapping[i - 1] - 1] for i in ids]
        self.validate_pages(chunks)
        selected = []
        last = None
        for i in ids:
            page, offset = divmod(self.mapping[i - 1] - 1, chunks.get("step", FIELD_PAGE))
            if page != last:
                batch = self.field_page(chunks, page)
                last = page
            selected.append(batch[offset])
        return selected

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
        check(1 <= len(groups) <= 64, "inventory dimensions")
        if isinstance(footer, list):
            footer_size(footer, obj, len(groups))
            integer(footer[1], 0, self.files - 1)
            source = self.meta.get("storage", {}).get("source_groups", self.meta["groups"])
            check(footer[3] <= source, "invalid slice count")
        else:
            check(isinstance(footer, str) and len(footer) <= 87384, "inventory footer")
        return obj, footer, groups


def footer_size(footer, obj, n):
    if isinstance(footer, list):
        check(len(footer) in (4, 6), "invalid slice descriptor")
        size, physical, first, count = footer[:4]
        integer(physical)
        integer(count, n)
        integer(first, 0, count - n)
        if len(footer) == 6:
            # A segment consists solely of complete original column chunks.
            # Its offsets are relative to the start of this immutable object.
            source, offset = footer[4:]
            integer(source, obj.size + 13)
            integer(size, 9, source - 4)
            integer(offset, 4, source - size - obj.size)
            return 0
        return integer(size, 9, obj.size - 4)
    check(isinstance(footer, str) and len(footer) <= 87384, "footer cap")
    size = len(base64.b64decode(footer, validate=True))
    check(8 < size <= min(65535, obj.size - 4), "footer bounds")
    return size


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
    if not keys or directory.scan_all:
        if keys:
            stats["forced_groups"] += directory.meta["groups"]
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
    previous = None
    for ordinal, masks in candidates(directory, selector, keys, stats):
        obj, footer, groups = directory.file(ordinal)
        n = len(groups)
        bits = (1 << n) - 1 if masks is None else selector.union(n, masks)
        selected = []
        counts = []
        for j, (rows, cols) in enumerate(groups):
            counts.append(integer(rows, 1, 1 << 20))
            if bits >> j & 1:
                selected.append([j, directory.columns(cols, ids)])
        check(len(selected) == bits.bit_count() and selected, "selected groups")
        physical = footer[1] if isinstance(footer, list) else ordinal
        if physical != previous:
            stats["files"] += 1
            previous = physical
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


def stream_single(task):
    """An indivisible large row gets the whole task and one column per stream."""
    _, _, _, counts, groups = task
    if len(groups) != 1:
        return False
    j, columns = groups[0]
    integer(j, 0, len(counts) - 1)
    return counts[j] == 1 and (any(isinstance(c[2], list) for c in columns)
                               or sum(c[1] - c[0] for c in columns) > 12 * MIB)


def spans(task, ids, fields=None):
    """Check materialized page spans. Coalesce only gapless column chunks."""
    ordinal, ref, footer, counts, selected = task
    integer(ordinal)
    obj = Blob(*ref)
    check(1 <= len(selected) <= 16 and 1 <= len(counts) <= 64, "batch size")
    for count in counts:
        integer(count, 1, 1 << 20)
    size = footer_size(footer, obj, len(counts))
    streaming = stream_single(task)
    end = obj.size - size
    result = []
    prev = -1
    last = 4 if size else 0

    def span(start, stop):
        # Provider grants stay at most 8 MiB even for a large value.
        while start < stop:
            end = min(stop, start + 8 * MIB)
            result.append((obj, start, end))
            start = end

    for j, columns in selected:
        integer(j, prev + 1, len(counts) - 1)
        prev = j
        cap = DATA_CAP if streaming else (12 if counts[j] == 1 else 8) * MIB
        check(len(columns) == len(ids), "projection width")
        begin = first = None
        for field, part in zip(ids, columns, strict=True):
            check(len(part) in (6, 7), "column descriptor width")
            lo, hi, sha, optional, codec, pages = part[:6]
            kind = fields[field - 1][1] if fields is not None else ""
            presence = len(part) == 7
            if presence:
                check(kind.startswith("valid:nested:") or (kind == "binary" and counts[j] == 1),
                      "presence not allowed for value column")
                aux = Blob(*part[6])
                integer(lo, 0, 0)
                integer(hi, 1, 256 + (counts[j] + 1) // 2)
                check(hi == aux.size and sha == aux.sha and optional == 1 and codec == 0,
                      "invalid presence descriptor")
            else:
                check(not kind.startswith("valid:nested:"), "missing presence chunk")
                integer(lo, last, end - 1)
                integer(hi, lo + 1, end)
                if first is None:
                    first = lo
            check(hi - lo <= cap, "selected column exceeds the analytical scan budget")
            if isinstance(sha, list):
                check(not presence and counts[j] == 1 and hi - lo > 8 * MIB
                      and len(sha) == 2 + (hi - lo - 1) // (8 * MIB), "range digest count")
                for stamp in sha:
                    hexword(stamp)
            else:
                hexword(sha)
                check(not streaming or hi - lo <= 8 * MIB, "missing range hashes, republish the pin")
            integer(optional, 0, 1)
            integer(codec, 0, 2)  # Raw, Snappy or Zstandard. Reject before issuing a range.
            # Every data page has at least one row and at most one
            # dictionary can precede it. No independent page-count cap.
            if pages is None:
                check(hi - lo <= cap, "oversize deferred column")
            else:
                check(1 <= len(pages) <= counts[j] + 1, "page count")
            n = plain = amount = 0
            for header, coded, decoded, entries, page_type in pages or ():
                integer(page_type, 0, 2)
                integer(entries, 0 if page_type == 1 else 1, 1 << 20)
                if page_type != 1:
                    n += entries
                amount += integer(header, 1, cap) + integer(coded, 0, cap)
                plain += integer(decoded, 0, 64 * MIB)
            if pages is not None:
                check(amount == hi - lo and n == counts[j] and plain <= 64 * MIB, "invalid page layout")
            if presence:
                if begin is not None:
                    span(begin, last)
                    begin = None
                result.append((aux, 0, hi))
                continue
            if begin is None or last < lo or streaming:
                if begin is not None:
                    span(begin, last)
                begin = lo
            last = hi
        if begin is not None:
            span(begin, last)
        check(first is None or counts[j] == 1 or last - first <= cap, "row group limit")
        if counts[j] == 1 and (streaming or all(c[5] is not None for c in columns)):
            check(single_size(columns)[1] <= 73 << 20,
                  "one row exceeds the shared 73 MiB input and vector arena")
    check(streaming or sum(hi - lo for _, lo, hi in result) <= 12 * MIB,
          "selected columns exceed the 12 MiB scan reservation")
    return result
