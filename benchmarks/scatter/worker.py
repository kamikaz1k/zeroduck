"""One self-contained task. Delivery and object storage are injected by the runtime.

No host paths, storage credentials, mutable snapshot name or worker identity
cross the wire. A retry changes the attempt number, never the task document.
"""

import base64
import json
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from native import LostWorker
from project_footer import Groups
from r2_pages import (
    DATA_CAP,
    GROUP_CAP,
    MIB,
    SPAN,
    check,
    decode_files,
    digest,
    encode,
    file_record,
    hexword,
    integer,
)
from runtime import sql_text
from scatter_limits import MAX_ATTEMPTS, MAX_BODY, MAX_FILES, VERSION

BLOCK = 65536


@dataclass(frozen=True)
class Task:
    number: int
    key: str
    payload: bytes
    files: int
    gets: int
    size: int


def task(job, number, batch):
    """Serialize only the verified projection and its ordered occurrence IDs."""
    integer(number, 1)
    integer(len(batch), 1, MAX_FILES)
    items = []
    size = gets = 0
    for ordinal, obj, tail, spans, selection, blocks in batch:
        source = file_record(obj, tail, b"".join(SPAN.pack(*s) for s in spans))
        items.append([ordinal, base64.b64encode(source).decode("ascii"), selection, blocks])
        size += sum(b - a for a, b in blocks)
        gets += len(blocks)
    payload = encode(dict(job, version=VERSION, number=number, inputs=items))
    check(len(payload) <= MAX_BODY, "task descriptor budget")
    return Task(number, digest(payload), payload, len(items), gets, size)


def decode(payload, expected, image):
    check(
        type(payload) is bytes and len(payload) <= MAX_BODY and digest(payload) == hexword(expected),
        "task digest",
    )
    spec = json.loads(payload)
    fields = {
        "version",
        "number",
        "inputs",
        "snapshot",
        "query",
        "sql",
        "image",
        "groups",
        "scratch",
        "partial_limit",
        "stage_limit",
    }
    check(set(spec) == fields and encode(spec) == payload, "task schema")
    check(spec["version"] == VERSION and spec["image"] == image, "worker version")
    hexword(spec["snapshot"])
    hexword(spec["query"])
    integer(spec["number"], 1)
    sql_text(spec["sql"])
    integer(spec["groups"], 1, 131072)
    integer(spec["scratch"], 0, (1 << 43) - 1)
    integer(spec["partial_limit"], 1, 4096 * MIB)
    integer(spec["stage_limit"], 1)
    integer(len(spec["inputs"]), 1, MAX_FILES)
    prev = -1
    items = []
    stage = 0
    for ordinal, raw, selected, ranges in spec["inputs"]:
        prev = integer(ordinal, prev + 1)
        [(obj, tail, spans)] = decode_files(base64.b64decode(raw, validate=True), 1)
        stage += obj.size
        check(stage <= spec["stage_limit"], "task staging budget")
        integer(len(selected), 1, len(spans))
        last = -1
        for slot in selected:
            last = integer(slot, last + 1, len(spans) - 1)
        # Each selected group must be inside exactly one range. A coalesced
        # range may bridge a gap, but cannot add a group to the projection.
        integer(len(ranges), 1, len(selected))
        pos = 0
        end = 4
        blocks = []
        for a, b in ranges:
            integer(a, end)
            end = integer(b, a + 1, min(a + GROUP_CAP, obj.size - len(tail)))
            start = pos
            while pos < len(selected) and spans[selected[pos]][1] <= b:
                pos += 1
            check(
                start < pos and spans[selected[start]][0] == a and spans[selected[pos - 1]][1] == b,
                "range boundaries",
            )
            blocks.append((a, b, [spans[j] for j in selected[start:pos]]))
        check(pos == len(selected), "incomplete ranges")
        items.append((obj, tail, spans, selected, blocks))
    return spec, items, stage


def stage_file(store, path, item):
    obj, tail, spans, selected, blocks = item
    footer = Groups(tail, [s[2] for s in spans]).choose(selected)
    check(len(footer) <= len(tail) and obj.size <= DATA_CAP, "oversized projection")
    with path.open("xb") as out:
        check(out.write(b"PAR1") == 4, "short magic write")
        for a, b, groups in blocks:
            raw = store.span(obj, a, b, "data")
            check(len(raw) == b - a, "truncated range")
            for lo, hi, _, expected in groups:
                check(
                    sha256(memoryview(raw)[lo - a : hi - a]).digest() == expected,
                    "group content mismatch",
                )
            out.seek(a)
            check(out.write(raw) == len(raw), "short group write")
            del raw
        out.seek(obj.size - len(tail))
        check(out.write(footer) == len(footer), "short footer write")


def execute(engine, store, payload, key, attempt, destination):
    """Native partial stdout is opaque. Success requires EOF, status, stats and close.

    Local delivery supplies a unique destination for each attempt. Object
    storage can replace that directory with immutable per-attempt objects.
    """
    integer(attempt, 1, MAX_ATTEMPTS)
    spec, items, stage = decode(payload, key, engine.image)
    groups, scratch = spec["groups"], spec["scratch"]
    n = 0
    h = sha256()
    with TemporaryDirectory(prefix="zd-worker-", dir=destination.parent) as tmp:
        work = Path(tmp)
        paths = []
        for i, item in enumerate(items):
            paths.append(work / f"{i}.parquet")
            stage_file(store, paths[-1], item)
        proc, manifest = engine.partial(spec["sql"], paths, groups, scratch, work)
        with proc, destination.open("xb") as out:
            try:
                proc.send(manifest)
                proc.end()
            except BrokenPipeError as exc:
                raise LostWorker("worker closed input") from exc
            while block := proc.read(BLOCK):
                n += len(block)
                check(n <= spec["partial_limit"], "partial result budget")
                h.update(block)
                check(out.write(block) == len(block), "short partial write")
            lines = proc.complete("worker refused input or exhausted spill")
            stats = engine.stats(lines, len(items), groups, scratch)
    return encode(
        {
            "version": VERSION,
            "key": key,
            "number": spec["number"],
            "attempt": attempt,
            "size": n,
            "sha": h.hexdigest(),
            "stats": stats,
            "usage": proc.usage,
            "stage": stage,
        }
    )
