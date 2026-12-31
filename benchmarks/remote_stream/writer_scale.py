"""S01 and S02 local physical inventories. Each scale runs in a fresh process."""

import argparse
import sqlite3
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from time import monotonic_ns

from ice_guest import guest
from ice_writer import Writer, export
from query import rss
from r2_pages import (
    MIB,
    POST,
    SPAN,
    Directory,
    check,
    decode_files,
    encode,
    file_record,
)
from writer_data import Lake
from writer_fixture import TABLE, catalog

RAM = 384 * 1024


def step_id(root, n):
    with closing(
        sqlite3.connect((root / "expected.sqlite").as_uri() + "?mode=ro", uri=True)
    ) as ref:
        return ref.execute("SELECT snap FROM steps WHERE n=?", (n,)).fetchone()[0]


def walk(d, r, kind):
    if r[3]:
        for item in d.children(r, kind):
            yield from walk(d, item, kind)
    else:
        yield r, d.page(r[4])


def audit(root, output, lake, ticket, n):
    """Verify all physical descriptors and both directions against the precommit ledger."""
    start = monotonic_ns()
    d = Directory(lake, ticket, byte_limit=1024 * MIB, get_limit=1000000)
    check(
        d.count == n
        and d.meta["groups"] == n
        and d.meta["rows"] == 2 * n
        and not d.alias
        and d.root["scan"] is None,
        "wrong physical inventory",
    )
    with closing(
        sqlite3.connect((output / "state.sqlite").as_uri() + "?mode=ro", uri=True)
    ) as db:
        db.execute("PRAGMA cache_size=-4096")
        db.execute(
            "ATTACH DATABASE ? AS oracle",
            ((root / "expected.sqlite").as_uri() + "?mode=ro",),
        )
        db.execute("PRAGMA oracle.cache_size=-4096")
        x = db.execute(
            """SELECT count(*),sum(f.size) FROM files f JOIN oracle.source r
            ON r.h=f.sha AND r.i<=? AND f.size=r.size""",
            (n,),
        ).fetchone()
        check(x == (n, d.meta["size"]), "different physical identities")
        check(
            db.execute("SELECT count(*),sum(n) FROM keys").fetchone() == (n + 1, 2 * n),
            "key counts",
        )
        check(
            db.execute("SELECT n FROM keys WHERE k=7").fetchone() == (n,),
            "wrong hot partition",
        )
        ordered = db.execute("SELECT id,sha,record FROM files ORDER BY id")
        h = sha256()
        files = 0
        for r, raw in walk(d, d.root["inventory"], "file"):
            for obj, tail, spans in decode_files(raw, r[2]):
                entry = next(ordered)
                check(
                    entry
                    == (
                        files,
                        obj.sha,
                        file_record(obj, tail, b"".join(SPAN.pack(*s) for s in spans)),
                    ),
                    "file record differs",
                )
                h.update(bytes.fromhex(obj.sha))
                files += 1
        check(files == n and next(ordered, None) is None, "ordinal gap")
        # The oracle assigns i before table registration, independently
        # of manifest order or publisher decision about ordinal numbers.
        rare = db.execute(
            """SELECT -s.i,f.id FROM oracle.source s JOIN files f ON f.sha=s.h
                   WHERE s.i<=? ORDER BY s.i DESC""",
            (n,),
        )
        rare_count = common = 0
        for r, raw in walk(d, d.root["hits"], "post"):
            check(len(raw) == r[2] * POST.size, "bad posting count")
            for k, i, bits in POST.iter_unpack(raw):
                check(bits == 1, "unexpected group bit")
                if k == 7:
                    check(i == common and rare_count == n, "common key skipped a file")
                    common += 1
                else:
                    check((k, i) == next(rare), "wrong point location")
                    rare_count += 1
        check(
            common == rare_count == n and next(rare, None) is None, "posting coverage"
        )
    return dict(
        files=files,
        hot=common,
        unique=rare_count,
        sha=h.hexdigest(),
        ns=monotonic_ns() - start,
        reads=d.gets,
        read_bytes=d.size,
    )


def experiment(root, output, n, *, advance=True):
    output.mkdir(parents=True, exist_ok=False)
    table = catalog(root).load_table(TABLE)
    lake = Lake(output / "pages", root / "data")
    before = rss()

    def track(stage, c):
        if stage == "inventory" or (stage == "files" and c["opened"] % 32768 == 0):
            print(n, stage, c.get("opened", 0), "files", rss(), "KiB", flush=True)
        check(rss() <= RAM, "writer RSS gate")

    measurements = {}
    with guest("build") as builder, guest("post") as folder:
        writer = Writer(output / "state.sqlite", lake, builder, folder, hook=track)
        for count in (n, n + 1) if advance else (n,):
            snap = step_id(root, count)
            start = monotonic_ns()
            table.refresh()
            ticket, c = writer.publish(table, snap)
            export(output / f"pin-{count}", ticket)
            c["visible_ns"] = monotonic_ns() - start
            check(
                c["files"] == count and c["opened"] == (count if count == n else 1),
                "wrong input delta",
            )
            c["peak_kib"] = rss()
            check(c["peak_kib"] <= RAM, "peak RSS")
            print("Published", count, c["ns"] / 1e9, c["peak_kib"], flush=True)
            same, again = writer.publish(table, snap)
            check(
                again["noop"] == 1 and same == ticket and not again.get("data_bytes"),
                "repeated event changed state",
            )
            measurements[str(count)] = dict(
                publish=c,
                noop_ns=again["ns"],
                audit=audit(root, output, lake, ticket, count),
            )
    report = dict(n=n, initial_kib=before, gate_kib=RAM, steps=measurements)
    (output / "scale.json").write_bytes(encode(report))
    print("Checked", n, "and append" if advance else "", flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("n", type=int)
    a = p.parse_args()
    experiment(a.root.resolve(), a.out.resolve(), a.n)
