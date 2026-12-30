"""One-off compatibility writer, using disk-sorted postings from capture.py."""

import argparse
import hashlib
import json
import sqlite3
import time
from pathlib import Path

from r2_pages import (
    Blob,
    Directory,
    Local,
    build_tree,
    check,
    file_leaves,
    file_record,
    posting_leaves,
    seal,
    write_ticket,
)
from r2_stream_store import binding


def verify_source(path, receipt):
    # Trusted local audit receipt, separate from the scratch database.
    # A changed intermediate must never authorize a negative answer.
    with path.open("rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    check(actual == receipt["database_sha"], "audited database changed")


def masks(db, sql):
    for key, i, m in db.execute(sql):
        check(type(m) is int and m != 0, "invalid stored mask")
        yield key, i, m & ((1 << 64) - 1)


def publish(sink, db):
    pin = json.loads(db.execute("SELECT pin FROM meta").fetchone()[0])

    def inventory():
        for j, (i, h, tag, size, tail, spans) in enumerate(db.execute("SELECT * FROM files ORDER BY id")):
            check(j == i, "noncontiguous file")
            yield file_record(Blob(h, size, tag), tail, spans)

    files = build_tree(sink, "file", file_leaves(inventory(), cap=8))
    posts = build_tree(sink, "post", posting_leaves(masks(db, "SELECT * FROM posts ORDER BY key,id")))
    mandatory = build_tree(
        sink, "post", posting_leaves(masks(db, "SELECT 0,id,mask FROM must ORDER BY id"))
    )
    check(posts or mandatory, "missing source coverage")
    return seal(sink, pin, files, posts, mandatory)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--area", type=Path, required=True)
    p.add_argument("--ticket", type=Path, required=True)
    p.add_argument("--r2", action="store_true")
    a = p.parse_args()
    check(not a.ticket.exists(), "pin already exists")
    source = (a.source / "verified.sqlite").resolve()
    receipt = json.loads((a.source / "capture.json").read_text())
    verify_source(source, receipt)
    db = sqlite3.connect(source.as_uri() + "?mode=ro&immutable=1", uri=True)
    # Read back every leaf against the independent publisher input before
    # making the new receipt visible. The reader need only follow its path.
    start = time.monotonic()

    def run(sink):
        ticket = publish(sink, db)
        ticket["mode"] = sink.mode
        d = Directory(sink, ticket)
        check(d.meta["files"] == db.execute("SELECT count(*) FROM files").fetchone()[0], "inventory count")
        from itertools import zip_longest

        from r2_pages import POST

        def walk(r):
            if r[3]:
                for child in d.children(r, "post"):
                    yield from walk(child)
            else:
                yield from POST.iter_unpack(d.page(r[4]))

        for name, sql in [
            ("hits", "SELECT * FROM posts ORDER BY key,id"),
            ("scan", "SELECT 0,id,mask FROM must ORDER BY id"),
        ]:
            root = d.root[name]
            for got, ref in zip_longest(walk(root) if root else (), masks(db, sql)):
                check(got == ref, "posting readback mismatch")
        for i, h, tag, size, tail, spans in db.execute("SELECT * FROM files ORDER BY id"):
            blob, b, groups = d.locate(i)
            from r2_pages import SPAN

            check(
                blob == Blob(h, size, tag) and b == tail and list(SPAN.iter_unpack(spans)) == groups,
                "descriptor readback mismatch",
            )
        verify_source(source, receipt)
        if a.r2:
            ticket["run"] = sink.w.run
            print("R2 publishing", sink.w.stats())
        print("published", d.count, "files in", round(time.monotonic() - start, 3), "seconds")
        write_ticket(a.ticket, ticket)

    if a.r2:
        with binding((a.area / "run").read_text().strip(), publish=True) as remote:
            run(remote)
    else:
        run(Local(a.ticket.parent / "objects", a.area / "closed"))
    db.close()


if __name__ == "__main__":
    main()
