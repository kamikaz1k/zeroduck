"""Publisher only. Admit a complete Iceberg pin and its existing ZeroLang ZDI1
index. Transpose live bits on disk. The query process never opens this DB.
"""

import argparse
import hashlib
import sqlite3
import struct
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from ice_catalog import OneTable
from ice_index import first_page, sha
from ice_limits import DEFAULT, windowed
from ice_lists import Source
from ice_pages import check_bytes, file_id
from ice_parts import load_child, open_directory, root_id, scan_inventory
from ice_stage import Closed
from ice_store import connect, digest, dump
from live import write
from r2_pages import signed_mask


def require(value, msg):
    if not value:
        raise ValueError(msg)


def capture(w, area, seq, db):
    t = OneTable(w).load_table()
    (s,) = (s for s in t.metadata.snapshots if s.sequence_number == seq)
    inventory, ng = scan_inventory(t, s, skip_retired=False)
    root = open_directory(w, t, s, 32, packed=True)
    ident = root_id(t, s, 32)
    src = Source(w)
    db.executescript("""
        PRAGMA journal_mode=DELETE;
        PRAGMA cache_size=-4096;
        CREATE TABLE pieces (path TEXT, first INTEGER, count INTEGER, atbit INTEGER, id INTEGER, PRIMARY KEY(path,first));
        CREATE TABLE stripes (id INTEGER PRIMARY KEY, buf BLOB);
        CREATE TABLE files (id INTEGER PRIMARY KEY, sha TEXT UNIQUE, tag TEXT, size INTEGER, tail BLOB, ranges BLOB);
        CREATE TABLE posts (key INTEGER, id INTEGER, mask INTEGER, PRIMARY KEY(key,id)) WITHOUT ROWID;
        CREATE TABLE must (id INTEGER PRIMARY KEY, mask INTEGER);
        CREATE TABLE meta (pin TEXT);
    """)
    # Each source block has already passed the existing ordered, exact
    # slot-coverage checks. Reject partial or duplicate file inventories.
    seen = set()
    for name, entry in sorted(root["parts"].items()):
        _, files, child = load_child(src, t, s, 32, int(name), entry, DEFAULT)
        for path, f in files.items():
            require(
                path not in seen and path in inventory and file_id(f) == file_id(inventory[path]),
                "different file",
            )
            seen.add(path)
        for stripe in child["stripes"]:
            block = src.block(stripe, DEFAULT.manifest)
            slot = db.execute("INSERT INTO stripes(buf) VALUES(?)", (block,)).lastrowid
            db.executemany(
                "INSERT INTO pieces VALUES(?,?,?,?,?)",
                ((p, start, length, off, slot) for p, start, off, length in stripe["parts"]),
            )
        for p, start, length in child.get("scan", []):
            db.execute("INSERT INTO pieces VALUES(?,?,?,?,?)", (p, start, length, 0, None))
    require(seen == set(inventory), "incomplete live inventory")
    print("Verified remote pin and posting coverage", len(seen), ng, flush=True)
    # The continuous query path needs neither a catalog listing nor any
    # retained file handles. This one-off compatibility publisher has the
    # same bounded snapshot admission limits as the original index writer.
    rows = {}
    actual = 0
    with ThreadPoolExecutor(max_workers=6) as pool:
        paths = sorted(inventory)
        heads = windowed(pool, w.head, paths, 6)
        for i, (p, obj) in enumerate(zip(paths, heads, strict=True)):
            f = inventory[p]
            local = area / "closed" / sha(p)
            data = local.read_bytes()
            expected = Closed(p, data).descriptor(64)
            require(
                obj.size == len(data) == f.file_size_in_bytes
                and sha(p) == obj.sha
                and file_id(f) == file_id(expected),
                "inconsistent data identity",
            )
            require(w.key(p) == w.prefix + "data/" + obj.sha + ".parquet", "unexpected data location")
            pf = pq.ParquetFile(local)
            tail = data[-(8 + int.from_bytes(data[-8:-4], "little")) :]
            spans = bytearray()
            masks, coverage, mandatory = {}, 0, 0
            for start, n, at, block in db.execute(
                "SELECT first,count,atbit,buf FROM pieces LEFT JOIN stripes USING(id) WHERE path=? ORDER BY first",
                (p,),
            ):
                require(start == coverage and 0 < n <= 64 - start, "gap in stripe")
                coverage += n
                if block is None:
                    mandatory |= ((1 << n) - 1) << start
                    continue
                slots, width, keys = check_bytes(block, len(block))
                require(at + n <= slots, "bit outside stripe")
                for j, key in enumerate(keys):
                    pos = 16 + j * width + 4
                    bits = (int.from_bytes(block[pos : pos + width - 4], "little") >> at) & ((1 << n) - 1)
                    if bits:
                        masks[int(key)] = masks.get(int(key), 0) | bits << start
            require(coverage == pf.num_row_groups <= 64, "incomplete source mapping")
            # Full key-column decode is validation, never used to build the index.
            # Every actual key must be present. Unused dictionary keys are legal.
            for j in range(coverage):
                g = pf.metadata.row_group(j)
                cols = [g.column(k) for k in range(3)]
                lo = first_page(cols[0])
                stop = first_page(cols[2]) + cols[2].total_compressed_size
                require(
                    lo == f.split_offsets[j]
                    and all(
                        lo <= first_page(c) < first_page(c) + c.total_compressed_size <= stop for c in cols
                    )
                    and 4 <= lo < stop <= len(data) - len(tail)
                    and stop - lo <= 8 << 20,
                    "bad extent",
                )
                spans.extend(
                    struct.pack(
                        "<III32s", lo, stop, g.num_rows, hashlib.sha256(memoryview(data)[lo:stop]).digest()
                    )
                )
                arr = pf.read_row_group(j, columns=["feature_id"], use_threads=False).column(0)
                require(arr.null_count == 0 and len(arr) == g.num_rows, "unexpected fixture")
                a = arr.to_numpy()
                keys, counts = np.unique(a, return_counts=True)
                actual += len(keys)
                for key, count in zip(keys.tolist(), counts.tolist(), strict=True):
                    require(((masks.get(key, 0) | mandatory) >> j) & 1, "false negative in source index")
                    row = rows.setdefault(key, [0, 0, 0])
                    row[0] += count
                    row[1] += 1
                    row[2] += stop - lo
            if mandatory:
                db.execute("INSERT INTO must VALUES (?,?)", (i, signed_mask(mandatory)))
            db.executemany(
                "INSERT INTO posts VALUES (?,?,?)",
                ((k, i, signed_mask(m)) for k, m in sorted(masks.items())),
            )
            db.execute(
                "INSERT INTO files VALUES(?,?,?,?,?,?)", (i, obj.sha, obj.tag, len(data), tail, spans)
            )
            if (i + 1) % 5 == 0:
                print("Validated physical columns", i + 1, flush=True)
            del data
    require(sum(a[0] for a in rows.values()) == int(s.summary["total-records"]), "wrong total")
    pin = dict(
        identity=ident,
        source=digest(dump(root)),
        files=len(seen),
        groups=ng,
        rows=int(s.summary["total-records"]),
        size=int(s.summary["total-files-size"]),
    )
    db.execute("INSERT INTO meta VALUES (?)", (dump(pin),))
    db.commit()
    return pin, rows, actual


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--area", type=Path, required=True)
    p.add_argument("--sequence", type=int, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    a.out.mkdir(exist_ok=True, parents=True)
    path = a.out / "verified.sqlite"
    if path.exists():
        raise FileExistsError("use a fresh output directory")
    scratch = a.out / "capturing.sqlite"
    if scratch.exists():
        raise FileExistsError("an earlier attempt exists")
    start = time.monotonic()
    with connect((a.area / "run").read_text().strip()) as (w, _):
        with sqlite3.connect(scratch) as db:
            pin, counts, actual = capture(w, a.area, a.sequence, db)
        db.close()
        with scratch.open("rb") as f:
            audit = hashlib.file_digest(f, "sha256").hexdigest()
        write(a.out / "columns.json", counts)
        write(
            a.out / "capture.json",
            dict(
                pin={k: pin[k] for k in ("files", "groups", "size", "rows")},
                counts=len(counts),
                memberships=actual,
                requests=w.stats(),
                seconds=time.monotonic() - start,
                database_sha=audit,
            ),
        )
        scratch.rename(path)
        print("verified", len(counts), "distinct features", actual, "group memberships")
