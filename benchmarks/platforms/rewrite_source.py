"""S12 lab only. Immutable PyIceberg files, two independent row oracles and a read-only pin.

The local AWS emulator is populated OUTSIDE measured query traffic. This is
a fixture publisher, not a catalog or a production change-data feed.
"""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from urllib.parse import unquote, urlsplit

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from pyiceberg import __version__ as iceberg_version
from pyiceberg.catalog.sql import SqlCatalog
from pyiceberg.expressions import AlwaysTrue

from fixtures import SCHEMA
from oracle import reference
from r2_pages import (
    SPAN,
    build_tree,
    check,
    digest,
    encode,
    file_leaves,
    file_record,
    posting_leaves,
    seal,
)

from rewrite_model import CASE, SEED, expected, histories


def local_file(url):
    uri = urlsplit(url)
    check(uri.scheme == "file" and not uri.netloc, "local fixture only")
    return Path(unquote(uri.path))


def pin_files(pub, paths, identity):
    index = set()

    class Track:
        @staticmethod
        def put(raw):
            obj = pub.put(raw)
            index.add(obj.sha)
            return obj

    records, hits = [], defaultdict(int)
    total = slots = nrows = 0
    for i, path in enumerate(paths):
        raw = path.read_bytes()
        obj = pub.put(raw, "data")
        tail = raw[-8 - int.from_bytes(raw[-8:-4], "little") :]
        f = pq.ParquetFile(pa.BufferReader(raw))
        spans = bytearray()
        for j in range(f.num_row_groups):
            group = f.metadata.row_group(j)
            first, last = group.column(0), group.column(2)
            lo = first.dictionary_page_offset or first.data_page_offset
            hi = (last.dictionary_page_offset or last.data_page_offset) + last.total_compressed_size
            spans.extend(SPAN.pack(lo, hi, group.num_rows, sha256(raw[lo:hi]).digest()))
            for k in f.read_row_group(j, columns=["feature_id"]).column(0).unique().to_pylist():
                if k is not None:
                    hits[k, i] |= 1 << j
            slots += 1
            nrows += group.num_rows
        records.append(file_record(obj, tail, spans))
        total += len(raw)
    meta = dict(
        identity=identity,
        files=len(paths),
        groups=slots,
        rows=nrows,
        size=total,
        source=digest(b"".join(records)),
    )
    directory = build_tree(Track, "file", file_leaves(records, cap=4), fan=4)
    postings = build_tree(
        Track, "post", posting_leaves((k, i, m) for (k, i), m in sorted(hits.items()))
    )
    pin = seal(Track, meta, directory, postings)
    return dict(pin, mode=pub.mode, run=pub.run), meta, sorted(index)


class History:
    def __init__(self, root, pub, seed=SEED):
        self.pub, self.seed = pub, seed
        self.root = root.resolve()
        self.root.mkdir()
        self.catalog = SqlCatalog(
            "lab", uri="sqlite:///" + str(self.root / "meta.db"), warehouse=self.root.as_uri()
        )
        self.catalog.create_namespace("drill")
        self.table = self.catalog.create_table("drill.cells", schema=SCHEMA)
        self.rows = histories(seed)
        self.receipts = {}
        self.pins = {}
        self.files = {}

    def paths(self, snapshot_id):
        tasks = list(self.table.scan(snapshot_id=snapshot_id).plan_files())
        check(not any(q.delete_files for q in tasks), "unexpected delete sidecars")
        return sorted(local_file(q.file.file_path) for q in tasks)

    def advance(self, stage):
        check(list(self.rows)[len(self.receipts)] == stage, "invalid history")
        rows = self.rows[stage]
        chunk = 2048 if stage in ("initial", "append") else 6144
        extra = rows[len(self.rows["initial"]) :] if stage == "append" else rows
        new = []
        for pos in range(0, len(extra), chunk):
            path = self.root / f"{stage}-{pos:06d}.parquet"
            arr = pa.table(
                list(map(list, zip(*extra[pos : pos + chunk], strict=True))), schema=SCHEMA
            )
            pq.write_table(
                arr,
                path,
                row_group_size=1024,
                use_dictionary=bool(pos % (2 * chunk)),
                compression="snappy",
                data_page_version="1.0",
                store_schema=False,
            )
            new.append(path)
        # A reader observes the old or new metadata pointer. This uses
        # an actual catalog transaction and a full file rewrite, not
        # Iceberg position deletes or a native compaction service.
        with self.table.transaction() as tx:
            if stage not in ("initial", "append"):
                tx.delete(AlwaysTrue())
            tx.add_files([p.as_uri() for p in new])
        table = self.table.refresh()
        snap = table.current_snapshot()
        paths = self.paths(snap.snapshot_id)
        intended = sorted(new + (self.files["initial"] if stage == "append" else []))
        check(paths == intended, "catalog and independent inventory disagree")
        self.files[stage] = paths
        answer = expected(rows)
        with duckdb.connect(config={"threads": 1, "memory_limit": "128MB"}) as db:
            db.from_parquet(list(map(str, intended))).create_view("t")
            check(
                db.execute("select count(*), count(distinct cell_id) from t").fetchone()
                == (len(rows), len(rows)),
                "duplicate identity in source",
            )
            check(reference(db, CASE.sql) == answer, "row identities disagree with source")
        identity = dict(
            uuid=str(table.metadata.table_uuid),
            sequence=snap.sequence_number,
            snapshot=str(snap.snapshot_id),
            field=table.schema().find_field("feature_id").field_id,
            manifest=digest(local_file(snap.manifest_list).read_bytes()),
        )
        pin, meta, pages = pin_files(self.pub, paths, identity)
        self.pins[stage] = pin
        self.receipts[stage] = dict(
            stage=stage,
            pin=digest(encode(pin)),
            pages=pages,
            root=pin["root"][0],
            answer=answer,
            **meta,
        )
        return pin

    def retention(self):
        # Verify through the catalog as well as by resuming against the
        # immutable pin. Do not remove or expire any real snapshots.
        for stage, receipt in self.receipts.items():
            paths = self.paths(int(receipt["identity"]["snapshot"]))
            check(paths == self.files[stage] and all(p.exists() for p in paths), "pin retired")
        return dict(
            seed=self.seed,
            iceberg=iceberg_version,
            duckdb=duckdb.__version__,
            history=list(self.receipts.values()),
        )
