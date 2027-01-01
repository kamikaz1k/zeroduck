"""Actual Iceberg v2 histories, native indexing, digest and SQL failure paths."""

import os
import sqlite3
import unittest
import zlib
from collections import Counter
from contextlib import ExitStack, closing
from io import BytesIO
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import pyarrow as pa
import pyarrow.parquet as pq
from advance import ObjectLake
from cases import Case
from ice_catalog import OneTable, replace
from ice_guest import guest
from ice_store import connect
from ice_writer import Writer, connect as writer_db, export, history
from pyiceberg.manifest import ManifestContent
from query import Options, run
from r2_pages import Directory, digest, read_ticket
from stream_ice import avro, descriptors
from writer_limits import AVRO_BLOCK, DEFAULT_DISK, MAX_PARENTS, MAX_RECORDS
from writer_data import Lake
from writer_fixture import SCHEMA, TABLE, catalog, path_for, physical


def rows(*args, groups=None, dictionary=True):
    f = pa.BufferOutputStream()
    table = pa.Table.from_pylist(
        [dict(zip(SCHEMA.names, r, strict=True)) for r in args], schema=SCHEMA
    )
    pq.write_table(
        table,
        f,
        row_group_size=groups,
        compression="snappy",
        use_dictionary=dictionary,
        data_page_version="1.0",
        store_schema=False,
    )
    return f.getvalue().to_pybytes()


class WriterBounds(unittest.TestCase):
    def test_physical_ancestry_boundary(self):
        self.assertEqual(MAX_PARENTS, 4096)
        nodes = [SimpleNamespace(snapshot_id=i, sequence_number=i, parent_snapshot_id=i-1)
                 for i in range(MAX_PARENTS + 2)]
        table = SimpleNamespace(snapshot_by_id=nodes.__getitem__)
        for n in (MAX_PARENTS - 1, MAX_PARENTS):
            self.assertEqual(list(history(table, 0, nodes[n])), nodes[1:n + 1])
        with self.assertRaisesRegex(ValueError, "history gap"):
            history(table, 0, nodes[-1])

    def test_main_and_temp_storage_limits(self):
        self.assertEqual(DEFAULT_DISK, 8192)
        with TemporaryDirectory() as folder, closing(writer_db(Path(folder) / "state")) as db:
            # Query the actual SQLite limits without allocating 16 GiB.
            for name in ("main", "temp"):
                size = db.execute(f"PRAGMA {name}.page_size").fetchone()[0]
                pages = db.execute(f"PRAGMA {name}.max_page_count").fetchone()[0]
                self.assertEqual(size * pages, DEFAULT_DISK << 20)
        with TemporaryDirectory() as folder, closing(writer_db(Path(folder) / "state", 1)) as db:
            db.execute("CREATE TABLE payload (body BLOB)")
            db.execute("INSERT INTO payload VALUES (zeroblob(16))")
            with self.assertRaisesRegex(sqlite3.OperationalError, "full"):
                db.execute("INSERT INTO payload VALUES (zeroblob(1048576))")
            self.assertEqual(db.execute("SELECT length(body) FROM payload").fetchall(), [(16,)])

    def test_avro_blocks(self):
        # Isolate the block framing and decompression from Iceberg schemas.
        # Use genuine positive Avro longs, sync markers and raw DEFLATE.
        self.assertEqual((MAX_RECORDS, AVRO_BLOCK), (65536, 16 << 20))

        def number(value):
            value *= 2
            buf = bytearray()
            while value >= 128:
                buf.append(128 | (value & 127))
                value >>= 7
            return buf + bytes([value])

        def read(count, length):
            packed = zlib.compress(bytes(length), 1, wbits=-15)
            marker = bytes(range(16))
            block = number(count) + number(len(packed)) + packed + marker
            source = type("Input", (), {"__len__": lambda _: len(block), "open": lambda _: BytesIO(block)})()
            table = SimpleNamespace(io=SimpleNamespace(new_input=lambda _: source))
            header = SimpleNamespace(magic=b"Obj\x01", meta={"avro.codec": "deflate"},
                                     get_schema=lambda: None, sync=marker)
            record = SimpleNamespace(read=lambda obj: len(obj.read(length // count)))
            with (patch("stream_ice.AvroFile") as reader,
                  patch("stream_ice.resolve_reader", return_value=record)):
                reader.return_value._read_header.return_value = header
                return sum(avro(table, "local", Counter()))

        for n in (MAX_RECORDS - 1, MAX_RECORDS):
            self.assertEqual(read(n, n), n)
        with self.assertRaisesRegex(ValueError, "integer"):
            read(MAX_RECORDS + 1, MAX_RECORDS + 1)
        for n in (AVRO_BLOCK - 1, AVRO_BLOCK):
            self.assertEqual(read(1, n), n)
        with self.assertRaisesRegex(ValueError, "block overflow"):
            read(1, AVRO_BLOCK + 1)


class Publication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        stack = ExitStack()
        cls.addClassCleanup(stack.close)
        cls.engine = stack.enter_context(guest("build"))
        cls.post = stack.enter_context(guest("post"))

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        c = catalog(self.root)
        c.create_namespace("stream")
        self.table = c.create_table(
            TABLE, schema=SCHEMA, properties={"format-version": "2"}
        )
        self.lake = Lake(self.root / "pages", self.root / "data")
        self.writer = Writer(self.root / "state", self.lake, self.engine, self.post)

    def put(self, raw):
        p = path_for(self.root, digest(raw))
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("xb") as f:
            f.write(raw)
        return p

    def add(self, *data):
        files = [self.put(b) for b in data]
        self.table.add_files([p.as_uri() for p in files])
        return files

    def compact(self, inputs, data):
        paths = {p.as_uri() for p in inputs}
        orig = [
            task.file
            for task in self.table.scan().plan_files()
            if task.file.file_path in paths
        ]
        replacement = self.put(data)
        replace(self.table, orig, [replacement.as_uri()])
        return replacement

    def lookup(self, pin, key):
        d = Directory(self.lake, pin)
        return {
            d.locate(i)[0].sha: bits
            for i, bits in d.records(
                "hits", lambda v: [r for r in v if r[0] <= key <= r[1]]
            )
        }

    def test_crash_replay_fencing_and_unchanged_inputs(self):
        original = self.add(*(physical(i) for i in range(1, 38)))
        old, c = self.writer.publish(self.table)
        self.assertEqual(c["opened"], 37)
        old_snap = self.table.current_snapshot().snapshot_id
        more = self.add(physical(38))
        self.add(physical(39))
        # No notification for 38. The dropped files are exactly at
        # the start, middle and tail of the original manifest.
        compacted = rows(
            *[
                (a, b, v)
                for i in (1, 17, 37, 38)
                for a, b, v in ((i, 7, 1), (-i, -i, i))
            ],
            groups=2,
        )
        new_path = self.compact(
            [original[0], original[16], original[-1], *more], compacted
        )
        seen = []

        def crash(stage, pin):
            if stage == "sealed":
                seen.append(pin)
                raise RuntimeError("stopped before commit")

        self.writer.hook = crash
        with self.assertRaisesRegex(RuntimeError, "stopped before commit"):
            self.writer.publish(self.table, previous=old)
        self.assertEqual(self.lookup(old, -1), {original[0].stem: 1})
        self.writer.hook = lambda *args: None
        prior, stats = self.writer.publish(self.table, old_snap)
        self.assertEqual((prior, stats["noop"]), (old, 1))
        new, c = self.writer.publish(self.table, previous=old)
        self.assertEqual(seen, [new])
        self.assertEqual(
            (c["snapshots"], c["events"], c["retired"], c["opened"]), (3, 7, 3, 2)
        )
        self.assertEqual(c["data_bytes"], len(compacted) + len(physical(39)))
        self.assertEqual(c["files"], 36)
        self.assertEqual(len(self.lookup(old, 7)), 37)
        self.assertEqual(len(self.lookup(new, 7)), 36)
        self.assertEqual(self.lookup(old, -38), {})
        self.assertEqual(self.lookup(new, -38), {new_path.stem: 8})
        for i in range(1, 40):
            result = self.lookup(new, -i)
            self.assertEqual(len(result), 1)
            if i not in (1, 17, 37, 38):
                self.assertEqual(result, {digest(physical(i)): 1})
        with self.assertRaisesRegex(ValueError, "stale writer"):
            self.writer.publish(self.table, previous=old)
        with self.assertRaisesRegex(ValueError, "expired or on another branch"):
            self.writer.publish(self.table, old_snap)
        # A missed pin delivery may be repaired, never overwritten.
        path = self.root / "pin"
        export(path, new)
        export(path, new)
        with self.assertRaisesRegex(ValueError, "different ticket"):
            export(path, old)
        self.assertEqual(read_ticket(path), new)
        with closing(sqlite3.connect(self.root / "state")) as db:
            self.assertEqual(
                db.execute("SELECT sum(n),count(*) FROM keys").fetchone(), (75, 40)
            )

    def test_whole_rewrite_and_mandatory_coverage(self):
        mixed = rows(
            *[(i, 0 if i < 63 else -(1 << 31), 1) for i in range(64)], groups=1
        )
        redundant = rows((None, 8, 10), (23, None, 10), dictionary=False)
        files = self.add(mixed, redundant)
        old, s = self.writer.publish(self.table)
        self.assertEqual((s["dictionary_groups"], s["fallback"]), (64, 1))
        self.assertEqual(self.lookup(old, -(1 << 31)), {digest(mixed): 1 << 63})
        d = Directory(self.lake, old)
        fallback = list(d.records("scan", lambda v: v))
        self.assertEqual(len(fallback), 1)
        self.assertEqual(d.locate(fallback[0][0])[0].sha, digest(redundant))
        self.assertEqual(fallback[0][1], 1)
        together = rows(
            *[(i, 0 if i < 63 else -(1 << 31), 1) for i in range(64)],
            (None, 8, 10),
            (23, None, 10),
        )
        self.compact(files, together)
        new, c = self.writer.publish(self.table)
        self.assertTrue(c["replaced_all"])
        self.assertEqual(c["retired"], 2)
        self.assertIsNone(Directory(self.lake, new).root["scan"])
        self.assertEqual(self.lookup(new, -(1 << 31)), {digest(together): 1})
        for pin in (old, new):
            for engine in ("zero", "duckdb"):
                for k, expected in (
                    (8, "1,10\n"),
                    (-(1 << 31), "1,1\n"),
                    (9, "0,NULL\n"),
                ):
                    actual = run(
                        self.lake, pin, Case(k, False).sql, Options(engine=engine)
                    )
                    self.assertEqual(actual["answer"]["preview"], expected)

    def test_bad_file_and_manifest_keep_prior_pin(self):
        self.add(physical(1))
        pin, _ = self.writer.publish(self.table)
        data = physical(2)
        path = self.add(data)[0]
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            self.writer.publish(self.table)
        for raw in (data[:-1], data[:6] + b"\xff" + data[7:]):
            path.write_bytes(raw)
            with self.assertRaises((ValueError, OSError)):
                self.writer.publish(self.table)
        path.write_bytes(data)
        snap = self.table.current_snapshot()
        items = list(descriptors(self.table, snap, Counter(), changes=True))
        for bad in ([], items + items, [(True, items[0][1])]):
            with (
                patch("ice_writer.descriptors", return_value=iter(bad)),
                self.assertRaises(ValueError),
            ):
                self.writer.publish(self.table)
        with (
            patch(
                "stream_ice.avro",
                return_value=[SimpleNamespace(content=ManifestContent.DELETES)],
            ),
            self.assertRaisesRegex(ValueError, "delete files"),
        ):
            self.writer.publish(self.table)
        self.assertEqual(self.lookup(pin, -1), {digest(physical(1)): 1})
        new, c = self.writer.publish(self.table, previous=pin)
        self.assertEqual(c["opened"], 1)
        (self.root / "pages" / new["root"][0]).unlink()
        with self.assertRaises(FileNotFoundError):
            self.writer.publish(self.table)

    def test_missing_and_duplicate_at_bootstrap(self):
        self.add(physical(1), physical(2))
        snap = self.table.current_snapshot()
        items = list(descriptors(self.table, snap, Counter()))
        with (
            patch("ice_writer.descriptors", return_value=[items[0], items[0]]),
            self.assertRaisesRegex(ValueError, "duplicate"),
        ):
            self.writer.publish(self.table)
        with (
            patch("ice_writer.descriptors", return_value=items[:1]),
            self.assertRaisesRegex(ValueError, "incomplete"),
        ):
            self.writer.publish(self.table)
        self.writer.reserve_mib = 1 << 44
        with self.assertRaisesRegex(ValueError, "reserve"):
            self.writer.publish(self.table)
        self.writer.reserve_mib = 1
        ref = snap.manifest_list
        actual = next(
            (self.root / "stream" / "cells" / "metadata").glob(ref.split("/")[-1])
        )
        body = actual.read_bytes()
        actual.write_bytes(body[:-1] + bytes([body[-1] ^ 1]))
        with self.assertRaisesRegex(ValueError, "broken Avro"):
            self.writer.publish(self.table)
        actual.write_bytes(body)
        self.assertEqual(self.writer.publish(self.table)[1]["files"], 2)

    def test_limits_and_ancestry(self):
        self.add(rows(*[(1, j, 3) for j in range(65)], groups=1))
        with self.assertRaises(ValueError):
            self.writer.publish(self.table)
        t = SimpleNamespace(snapshot_by_id=lambda x: None)
        with self.assertRaisesRegex(ValueError, "expired or on another branch"):
            history(t, 841, self.table.current_snapshot())
        with self.assertRaisesRegex(ValueError, "unknown target"):
            self.writer.publish(self.table, 42)

    @unittest.skipUnless(
        os.environ.get("ML_TEST_LOCAL_BINDING") == "1", "local Wrangler binding"
    )
    def test_local_object_store(self):
        with connect(token_hex(8), local=True) as (wire, _):
            objects = ObjectLake(wire)

            def send(i):
                b = physical(i)
                p = wire.root + "/data/" + digest(b) + ".parquet"
                wire.put(p, b, "setup")
                return p

            t = OneTable(wire).register([send(1), send(2)])
            writer = Writer(self.root / "bound", objects, self.engine, self.post)
            pin, _ = writer.publish(t)
            t.add_files([send(3)])
            pin2, c = writer.publish(OneTable(wire).load_table())
            self.assertEqual(c["data_bytes"], len(physical(3)))
            self.assertEqual(c["opened"], 1)
            before = wire.stats()
            for p, expected in ((pin, "0,NULL\n"), (pin2, "1,3\n")):
                result = run(objects, p, Case(-3, False).sql)
                self.assertEqual(result["answer"]["preview"], expected)
            self.assertEqual(
                wire.stats(), before, "read unexpectedly modified the publisher state"
            )


def setUpModule():
    if os.environ.get("ZD_TEST_CHANNELS") == "1":
        from guest_channels import runtime_transport

        unittest.enterModuleContext(runtime_transport())


if __name__ == "__main__":
    unittest.main()
