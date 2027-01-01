"""Boundaries of the immutable page format and the guest/host protocol."""

import json
import os
import random
import subprocess
import sys
import threading
import unittest
import zlib
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from copy import deepcopy
from io import BytesIO, StringIO
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory, TemporaryFile
from types import SimpleNamespace
from unittest.mock import patch

from model import CASES, flags_at, generate, inventory
from publish import masks, verify_source
from query import SHARED, Options, Slots, run
from r2_pages import (
    DATA_CAP,
    DEPTH,
    FAN,
    GROUP_CAP,
    MIB,
    RAW,
    SPAN,
    Blob,
    Directory,
    Local,
    build_tree,
    decode_files,
    decode_page,
    digest,
    encode,
    file_record,
    posting_leaves,
    read_ticket,
    signed_mask,
    store_page,
)
from r2_stream_store import IndexOnly, Remote
from runtime import Planner, Reader, Result, merged, sql_text


def has(key):
    # Independent Python reference used only to test signed page boundaries.
    return lambda items: (r for r in items if r[0] <= key <= r[1])


class Transport(unittest.TestCase):
    def test_original_file_envelope(self):
        # Actual ZDR1 descriptor encoder/decoder, no payload downloads.
        self.assertEqual((DATA_CAP, GROUP_CAP), (98000000, 8 << 20))

        def record(*, size=DATA_CAP, groups=1, footer=9, width=1, rows=1):
            ref = Blob("a" * 64, size, '"' + "b" * 32 + '"')
            tail = bytes(footer - 8) + pack("<I", footer - 8) + b"PAR1"
            ranges = b"".join(SPAN.pack(4+i*width, 4+(i+1)*width, rows, bytes(32))
                              for i in range(groups))
            decoded, = decode_files(file_record(ref, tail, ranges), 1)
            self.assertEqual(decoded[:2], (ref, tail))
            self.assertEqual(len(decoded[2]), groups)

        for field, limit in (("size", DATA_CAP), ("width", GROUP_CAP), ("groups", 64),
                             ("footer", 65535), ("rows", 1 << 24)):
            with self.subTest(field=field):
                record(**{field: limit - 1})
                record(**{field: limit})
                with self.assertRaises(ValueError):
                    record(**{field: limit + 1})

    def test_reader_options(self):
        opts = Options()
        self.assertEqual((opts.frame, opts.cache_pages, opts.reads, opts.index_gets,
                          opts.data_mib, opts.index_mib, opts.result_mib),
                         (8, 8, 65536, 16384, 8192, 256, 256))
        for name, ceiling in (("frame", 64), ("cache_pages", 32), ("index_window", 16),
                              ("workers", 16), ("groups", 131072)):
            for n in (ceiling - 1, ceiling):
                self.assertEqual(getattr(Options(**{name: n}), name), n)
            with self.assertRaises(ValueError):
                Options(**{name: ceiling + 1})
        for n in (8191, 8192):
            self.assertEqual(len(sql_text("x" * n)), n)
        with self.assertRaisesRegex(ValueError, "SQL frame"):
            sql_text("x" * 8193)

    def test_broad_plan_cannot_download_data(self):
        remote = IndexOnly(self.r.w)
        with patch("r2_stream_store.HTTPConnection") as conn:
            with self.assertRaisesRegex(ValueError, "attempted to download Parquet"):
                remote.span(self.obj, 2, 6, "data")
            conn.assert_not_called()
        self.assertEqual(dict(remote.metrics), {})

    def test_concurrent_publication_order_and_rejection(self):
        # Build more than two batches with the first leaf deliberately late.
        # Every parent and the final root must equal the serial publication.
        def leaves():
            return posting_leaves(((1, i, 1) for i in range(43)), cap=2)

        with TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=4) as pool:
            store = Local(Path(tmp))
            want = build_tree(store, "post", leaves(), fan=3)
            first = threading.Event()
            first_body = zlib.compress(next(leaves())[-1], 1)

            def late(raw):
                if raw == first_body:
                    self.assertTrue(first.wait(timeout=4))
                else:
                    first.set()
                return store.put(raw)

            result = build_tree(SimpleNamespace(put=late), "post", leaves(), fan=3, pool=pool)
            self.assertTrue(first.is_set())
            self.assertEqual(want, result)

            def fail(raw):
                if raw == first_body:
                    raise OSError("leaf upload failed")
                return store.put(raw)

            with self.assertRaisesRegex(OSError, "leaf upload failed"):
                build_tree(SimpleNamespace(put=fail), "post", leaves(), fan=3, pool=pool)

    def setUp(self):
        self.body = b"0123456789"
        self.obj = Blob(digest(self.body), len(self.body), '"' + "e" * 32 + '"')
        ep = SimpleNamespace(port=12345, headers={}, mode="R2")
        self.r = Remote(SimpleNamespace(ep=ep, prefix="t/"))
        self.headers = {
            "X-Size": "10",
            "X-Source": self.obj.sha,
            "X-Storage": "R2",
            "ETag": self.obj.tag,
            "Content-Range": "bytes 2-5/10",
            "Content-Length": "4",
        }

    def response(self, *, status=206, body=b"2345", **changed):
        values = self.headers | changed
        return SimpleNamespace(status=status, getheader=values.get, read=lambda n: body[:n])

    def test_response_identity_and_boundaries(self):
        for key in self.headers:
            with self.subTest(key=key), patch("r2_stream_store.HTTPConnection") as conn:
                conn.return_value.getresponse.return_value = self.response(**{key: "other"})
                with self.assertRaises(ValueError):
                    self.r.span(self.obj, 2, 6, "data")
                conn.return_value.close.assert_called_once()
        for reply in [
            self.response(status=200),
            self.response(status=404),
            self.response(status=412),
            self.response(body=b"23"),
            self.response(body=b"23456", **{"Content-Length": None}),
        ]:
            with patch("r2_stream_store.HTTPConnection") as conn:
                conn.return_value.getresponse.return_value = reply
                with self.assertRaises(ValueError):
                    self.r.span(self.obj, 2, 6, "data")
                conn.assert_called_once()
        with patch("r2_stream_store.HTTPConnection") as conn:
            for a, b in [(0, 0), (-1, 2), (0, 11), (7, 6)]:
                with self.assertRaises(ValueError):
                    self.r.span(self.obj, a, b, "data")
            conn.assert_not_called()

    def test_retry_is_same_object_and_range(self):
        with patch("r2_stream_store.time.sleep"), patch("r2_stream_store.HTTPConnection") as conn:
            conn.return_value.getresponse.side_effect = [
                self.response(status=503),
                OSError(),
                self.response(),
            ]
            self.assertEqual(self.r.span(self.obj, 2, 6, "data"), b"2345")
            self.assertEqual(self.r.metrics, {"data_gets": 3, "retries": 2, "data_bytes": 4})
            for req in conn.return_value.request.call_args_list:
                self.assertEqual(req.kwargs["headers"], {"If-Match": self.obj.tag, "Range": "bytes=2-5"})
            conn.return_value.getresponse.side_effect = [self.response(status=429)] * 4
            with self.assertRaises(RuntimeError):
                self.r.span(self.obj, 2, 6, "data")
            self.assertEqual(self.r.metrics["data_gets"], 7)

    def test_one_queue_for_all_data(self):
        # Two files, with the first response deliberately arriving last.
        # The following frame must wait even when it fits in the queue.
        finished = threading.Event()
        order = []
        bodies = (b"abc", b"de", b"fghi")

        def span(obj, a, b, kind):
            if obj == 0:
                self.assertTrue(finished.wait(timeout=3))
            order.append(obj)
            if obj == 1:
                finished.set()
            return bodies[obj][a:b]

        records = [(i, i, None, None, None, [(0, len(b))]) for i, b in enumerate(bodies)]
        opts = Options(prefetch_files=True, workers=3, frame=2)
        with ThreadPoolExecutor(max_workers=3) as pool:
            s = Slots(SimpleNamespace(span=span), Path("unused"), opts, pool)
            for i, obj, _, _, _, ranges in s.windows(records):
                raw = bodies[i]
                with TemporaryFile() as file:
                    s.fetch(file.fileno(), obj, ranges, [(0, len(raw), 1, bytes.fromhex(digest(raw)))])
                    self.assertEqual(file.read(), raw)
                if i == 1:
                    self.assertEqual(order, [1, 0])
            self.assertEqual((s.gets, s.peak_pending, s.peak_reserved, s.reserved), (3, 2, 5, 0))
            self.assertEqual(order, [1, 0, 2])
        with self.assertRaises(ValueError):
            Options(prefetch_files=True, data_cache_mib=1)

    def test_result_and_ack_protocol(self):
        for parts, limit in [([b"123", b""], 8), ([b"1,2\n", b"3,4\n", b""], 7)]:
            with self.assertRaises(ValueError):
                Result(limit=limit).receive(SimpleNamespace(read=lambda n: parts.pop(0)))
        rdr = Reader.__new__(Reader)
        rdr.ack = rdr.files = 0
        rdr.send = lambda buf: None
        rdr.cap = rdr.scratch = 1
        rdr.exact = lambda n, *_: pack("<QQ", 1, 1)
        with self.assertRaisesRegex(ValueError, "release"):
            rdr.immutable(["/inputs/remote/a", "/inputs/remote/b"])
        self.assertEqual((rdr.ack, rdr.files), (0, 0))
        rdr.exact = lambda n, *_: pack("<Q", 2)
        with self.assertRaisesRegex(ValueError, "bad slot acknowledgement"):
            rdr.release()
        self.assertEqual(rdr.ack, 0)

    def test_audit_receipt(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "source"
            path.write_bytes(self.body)
            receipt = {"database_sha": self.obj.sha}
            verify_source(path, receipt)
            path.write_bytes(self.body[:-1])
            with self.assertRaisesRegex(ValueError, "changed"):
                verify_source(path, receipt)

    def test_signed_database_preserves_every_bit(self):
        import sqlite3

        db = sqlite3.connect(":memory:")
        try:
            db.execute("create table m (k INTEGER, ordinal INTEGER, bits INTEGER)")
            values = [(7, i, b) for i, b in enumerate([*(1 << j for j in range(64)), 2**64 - 1])]
            db.executemany("insert into m values (?,?,?)", ((k, i, signed_mask(b)) for k, i, b in values))
            self.assertEqual(list(masks(db, "select * from m order by ordinal")), values)
            for b in (-1, 0, 1 << 64):
                with self.assertRaises(ValueError):
                    signed_mask(b)
        finally:
            db.close()


class Fixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        cls.folder = Path(cls.temp.name)
        cls.store = Local(cls.folder / "objects")
        with redirect_stdout(StringIO()):
            generate(cls.store, cls.folder, 128, 64, 4)
        cls.ticket = read_ticket(cls.folder / "pin")
        cls.ref = json.loads((cls.folder / "reference.json").read_text())["cases"]

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def directory(self, **kwargs):
        return Directory(self.store, self.ticket, **kwargs)

    def alternate(self, root):
        return dict(self.ticket, root=store_page(self.store, encode(root)))


class Pages(Fixture):
    def test_bounded_page_window(self):
        ids = [0, 3, 63, 64, 65, 127]
        ref = self.directory(cache=0)
        expect = [ref.locate(i) for i in ids]
        with ThreadPoolExecutor(max_workers=3) as pool:
            d = self.directory(cache=0)
            first = d.route(0)[4][0]
            last = d.route(64)[4][0]
            received = threading.Event()
            order = []
            span = self.store.span

            def slower(blob, *args):
                raw = span(blob, *args)
                if blob.sha == first:
                    self.assertTrue(received.wait(timeout=3))
                order.append(blob.sha)
                if blob.sha == last:
                    received.set()
                return raw

            with patch.object(self.store, "span", slower):
                self.assertEqual(list(d.window(ids, pool, 2)), expect)
            self.assertLess(order.index(last), order.index(first))
            self.assertEqual(d.pending_peak, 2)
            with self.assertRaises(ValueError):
                list(d.window(ids[::-1], pool, 2))
            with self.assertRaises(ValueError):
                list(d.window(list(range(65)), pool, 2))
            with self.assertRaises(ValueError):
                list(d.window(ids, pool, 17))
            capped = self.directory(cache=0, get_limit=4)
            with self.assertRaisesRegex(ValueError, "budget"):
                list(capped.window(ids, pool, 2))
            self.assertEqual(capped.gets, 4)

    def test_batched_failure_before_release(self):
        with ThreadPoolExecutor(max_workers=2) as pool:
            d = self.directory(cache=0)
            last = d.route(127)[4][0]
            span = self.store.span

            def broken(blob, *args):
                data = span(blob, *args)
                return data[:-1] if blob.sha == last else data

            with patch.object(self.store, "span", broken), self.assertRaisesRegex(ValueError, "wrong page"):
                list(d.window([0, 64, 127], pool, 2))

    def test_lookahead_keeps_the_directory_hot(self):
        # 64 leaves, several levels. Each frame is much larger than the
        # LRU. Retaining already consumed leaves displaces the next parent.
        n = 128
        tags = {name: i for i, name in enumerate(sorted(set(flags_at(n))))}
        root = self.directory().root
        root["inventory"] = build_tree(self.store, "alias", inventory(flags_at(n), tags, 2), fan=4)
        pin = self.alternate(root)

        def count(width):
            d = Directory(self.store, pin)
            with ThreadPoolExecutor(max_workers=6) as pool:
                got = [
                    v
                    for start in range(0, n, 32)
                    for v in d.window(list(range(start, start + 32, 2)), pool, width)
                ]
            return d.gets, d.size, got

        self.assertEqual(count(6), count(1))

    def test_cross_page_keys(self):
        rng = random.Random(915233)
        keys = [-(2**31), -5, -1, 0, 1, 2**31 - 1]
        records = [
            (k, i, rng.randrange(1, 1 << 64)) for k in keys for i in range(121) if rng.random() < 0.77
        ]
        for cap in (1, 2, 3, 7, 17, 64, 127, 8192):
            with self.subTest(page=cap):
                d = self.directory(cache=0)
                d.root["hits"] = build_tree(self.store, "post", posting_leaves(records, cap), fan=3)
                for key in keys + [-9, -3, 5]:
                    self.assertEqual(
                        list(d.records("hits", has(key))), [(i, m) for k, i, m in records if k == key]
                    )
                self.assertEqual(d.peak, 0)

    def test_mandatory_and_indexed_in_same_files(self):
        d = self.directory()
        d.root["hits"] = build_tree(self.store, "post", posting_leaves([(11, 2, 4), (11, 7, 8)], 1))
        d.root["scan"] = build_tree(
            self.store, "post", posting_leaves([(0, 0, 1), (0, 2, 2), (0, 9, 4)], 1)
        )

        class Z:
            bounds = staticmethod(has(11))

        self.assertEqual(list(merged(d, Z, False)), [(0, 0, 1), (2, 4, 2), (7, 8, 0), (9, 0, 4)])
        d.root["scan"] = build_tree(self.store, "post", posting_leaves([(0, 2, 4)]))
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            list(merged(d, Z, False))

    def test_duplicate_and_missing_root(self):
        for seq in ([(1, 2, 4), (1, 2, 1)], [(1, 2, 4), (1, 1, 1)], [(1, 2, 0)]):
            with self.assertRaises(ValueError):
                list(posting_leaves(seq, 1))
        d = self.directory()
        with self.assertRaises(ValueError):
            Directory(self.store, self.alternate(dict(d.root, hits=None)))
        bad = deepcopy(self.ticket)
        bad["identity"]["sequence"] += 1
        with self.assertRaisesRegex(ValueError, "unrelated"):
            Directory(self.store, bad)

    def test_directory_page_and_tree_boundaries(self):
        self.assertEqual((RAW, FAN, DEPTH), (256 << 10, 128, 10))
        for length in (RAW - 1, RAW):
            obj = Blob(*store_page(self.store, bytes(length)))
            raw = self.store.span(obj, 0, obj.size, "index")
            self.assertEqual(decode_page(raw, obj), bytes(length))
        with self.assertRaisesRegex(ValueError, "oversized decoded"):
            store_page(self.store, bytes(RAW + 1))
        for fan in (FAN - 1, FAN):
            self.assertIsNone(build_tree(self.store, "file", [], fan=fan))
        with self.assertRaisesRegex(ValueError, "integer"):
            build_tree(self.store, "file", [], fan=FAN + 1)
        # With binary branching a complete height-ten directory needs
        # 1,024 tiny leaves. Test the actual builder and overflow path.
        def tree(n):
            return build_tree(self.store, "file", ((i, i, 1, b"leaf") for i in range(n)), fan=2)
        for n in (1023, 1024):
            self.assertEqual(tree(n)[:4], [0, n-1, n, DEPTH])
        with self.assertRaisesRegex(ValueError, "tree too deep"):
            tree(1025)

    def test_size_order_and_cache(self):
        d = self.directory(cache=1)
        for i in range(d.count):
            blob, tail, spans = d.locate(i)
            self.assertEqual(len(spans), 4)
            self.assertLessEqual(d.peak, RAW)
        with self.assertRaises(ValueError):
            d.locate(-1)
        with self.assertRaises(ValueError):
            d.locate(d.count)
        with self.assertRaisesRegex(ValueError, "budget"):
            self.directory(byte_limit=1)
        with self.assertRaisesRegex(ValueError, "budget"):
            self.directory(get_limit=1).locate(0)
        with self.assertRaises(ValueError):
            self.directory(cache=33)
        with self.assertRaises(ValueError):
            Options(workers=17)

    def test_page_integrity(self):
        b = zlib.compress(b"hello")
        o = Blob(digest(b), len(b), '"' + "a" * 32 + '"')
        for body in [b[:-1], b + b, b"not a page"]:
            with self.assertRaises(ValueError):
                decode_page(body, o)
        for body in [b[:-1], b + b, zlib.compress(b"X" * (RAW + 1))]:
            with self.assertRaises(ValueError):
                decode_page(body, Blob(digest(body), len(body), o.tag))

    def test_bad_tree(self):
        d = self.directory()
        kids = d.children(d.root["inventory"], "alias")
        for mutated in (kids[::-1], kids[:-1], kids * 2):
            r = deepcopy(d.root)
            r["inventory"][4] = store_page(self.store, encode(mutated))
            bad = Directory(self.store, self.alternate(r))
            with self.assertRaises(ValueError):
                bad.locate(0)
        r = deepcopy(d.root)
        r["inventory"][3] = 11
        with self.assertRaises(ValueError):
            Directory(self.store, self.alternate(r))

    def test_immutable_publication(self):
        d = self.directory()
        t = deepcopy(self.ticket)
        old = d.locate(0)
        # Pin a changed catalog independently of the old reader.
        root = deepcopy(d.root)
        root["meta"]["identity"]["sequence"] += 1
        receipt = self.alternate(root)
        t["root"] = receipt["root"]
        with self.assertRaises(ValueError):
            Directory(self.store, t)
        self.assertEqual(d.locate(0), old)


@unittest.skipUnless(os.environ.get("ZD_GUEST_TEST") == "1", "needs offline ARM64 benchmark VM")
class Native(Fixture):
    def statement(self, name, **opts):
        return run(self.store, self.ticket, CASES[name].sql, Options(**opts))

    def test_preview_without_access_to_parquet(self):
        cli = [
            sys.executable,
            "-B",
            "-S",
            str(Path(__file__).with_name("cli.py")),
            "--pin",
            str(self.folder / "pin"),
            "--plan-only",
            "--prefetch-files",
            "--data",
            str(self.folder / "no-data"),
        ]
        for name in ("missing", "one", "dense"):
            proc = subprocess.run(
                [*cli, "-q", CASES[name].sql], capture_output=True, check=True, timeout=60
            )
            self.assertEqual(proc.stderr, b"")
            plan = json.loads(proc.stdout)
            actual = self.statement(name, prefetch_files=True)
            self.assertEqual(
                (plan["mode"], plan["fetched_data_gets"], plan["fetched_data_bytes"]), ("plan", 0, 0)
            )
            for key in ("files", "index_gets", "index_bytes"):
                self.assertEqual(plan[key], actual[key])
            self.assertEqual(plan["row_groups"], actual["groups"])
            self.assertEqual(plan["planned_data_gets"], actual["data_gets"])
            self.assertEqual(plan["planned_data_bytes"], actual["data_bytes"])
        # A missing feature prunes everything in the normal plan. Estimate
        # the all-range alternative with data access still disabled.
        proc = subprocess.run(
            [*cli, "--scan", "-q", CASES["missing"].sql], capture_output=True, check=True, timeout=60
        )
        preview = json.loads(proc.stdout)
        self.assertEqual(preview["files"], self.directory().count)
        self.assertGreater(preview["planned_data_gets"], 0)
        self.assertGreater(preview["planned_data_bytes"], 0)
        self.assertEqual((preview["fetched_data_gets"], preview["fetched_data_bytes"]), (0, 0))
        limited = subprocess.run(
            [*cli, "--reads", "9", "-q", CASES["dense"].sql], capture_output=True, timeout=60
        )
        self.assertEqual(limited.returncode, 2)
        self.assertFalse(limited.stdout)
        self.assertIn(b"Range planning stopped", limited.stderr)

    def test_both_engines_and_spill(self):
        for name in ("one", "last", "local2048", "missing", "dense"):
            for engine in ("zero", "duckdb", "duckbatch"):
                for scan in (True, False):
                    with self.subTest(name=name, engine=engine, scan=scan):
                        m = self.statement(
                            name, engine=engine, scan=scan, frame=7, groups=2, data_cache_mib=1
                        )
                        self.assertEqual(m["answer"], self.ref[name]["answer"])
                        self.assertLessEqual(m["cache_bytes"], MIB)
                        if engine == "zero":
                            self.assertLessEqual(m["peak_slots"], 2)
                            if name == "local2048":
                                self.assertGreater(m["stats"]["runs"], 1)

    def test_no_data_on_true_miss(self):
        empty = self.statement("missing")
        self.assertEqual((empty["files"], empty["groups"], empty["data_gets"]), (0, 0, 0))
        self.assertEqual(empty["answer"]["preview"], "0,NULL\n")
        sql = "SELECT cell_id,COUNT(*) FROM t WHERE feature_id=0 GROUP BY 1"
        self.assertEqual(run(self.store, self.ticket, sql)["answer"]["bytes"], 0)

    def test_window_and_spill(self):
        for name in ["dense-groups", "scatter512", "one", "missing"]:
            base = self.statement(name, groups=1, frame=9, cache_pages=0, index_window=1)
            for width in (2, 6, 16):
                row = self.statement(name, groups=1, frame=9, index_window=width, workers=2, cache_pages=0)
                self.assertEqual(row["answer"], self.ref[name]["answer"])
                self.assertLessEqual(row["peak_index_pending"], 2)
                for k in (
                    "index_gets",
                    "index_bytes",
                    "planned_bytes",
                    "data_gets",
                    "plan_sha",
                    "answer",
                    "stats",
                ):
                    self.assertEqual(row[k], base[k])

    def test_prefetch_files(self):
        baseline = self.statement("dense-groups", groups=1)
        for engine in ("zero", "duckdb", "duckbatch"):
            for frame, workers in ((1, 6), (9, 3), (64, 16)):
                with self.subTest(engine=engine, frame=frame, workers=workers):
                    r = self.statement(
                        "dense-groups",
                        groups=1,
                        frame=frame,
                        workers=workers,
                        engine=engine,
                        prefetch_files=True,
                    )
                    self.assertEqual(r["answer"], self.ref["dense-groups"]["answer"])
                    self.assertEqual(r["peak_pending"], min(workers, frame))
                    self.assertEqual(r["data_gets"], 128)
                    self.assertLessEqual(r["peak_range_bytes"], workers * (8 << 20))
                    for key in ("index_gets", "index_bytes", "plan_sha", "data_bytes"):
                        self.assertEqual(r[key], baseline[key])
                    if engine != "duckdb":
                        self.assertLessEqual(r["peak_slots"], 2)

    def test_prefetch_corruption_and_budget(self):
        last = self.directory().locate(127)[0]
        span = self.store.span
        reads = []

        def broken(obj, a, b, kind):
            raw = span(obj, a, b, kind)
            if kind == "data":
                reads.append(obj)
                if obj == last:
                    return raw[:-1] + bytes([raw[-1] ^ 1])
            return raw

        with patch.object(self.store, "span", broken):
            for budget in (7, 128):
                out = BytesIO()
                with self.assertRaises((ValueError, BrokenPipeError)):
                    run(
                        self.store,
                        self.ticket,
                        CASES["dense"].sql,
                        Options(reads=budget, frame=8, prefetch_files=True),
                        out,
                    )
                self.assertEqual(out.getvalue(), b"")
                self.assertEqual(len(reads), 0 if budget == 7 else 128)

    def test_uncovered_is_never_a_miss(self):
        d = self.directory()
        mandatory = build_tree(self.store, "post", posting_leaves(((0, i, 15) for i in range(128)), 7), 4)
        ticket = self.alternate(dict(d.root, hits=None, scan=mandatory))
        for name in ("last", "missing", "local2048"):
            result = run(self.store, ticket, CASES[name].sql, Options(groups=1, frame=4))
            self.assertEqual(result["answer"], self.ref[name]["answer"])
            self.assertEqual(result["files"], 128)

    def test_quota_and_partial_answer(self):
        for opts in [
            Options(reads=127, frame=1),
            Options(index_gets=2),
            Options(groups=1, scratch_mib=0),
            Options(reads=1, frame=1),
        ]:
            out = BytesIO()
            with self.assertRaises((ValueError, BrokenPipeError)):
                run(self.store, self.ticket, CASES["local2048"].sql, opts, out)
            self.assertEqual(out.getvalue(), b"")

    def test_unhandled_predicates(self):
        for q in [
            "select count(*) from t",
            "select count(*) from t where cell_id=7",
            "select count(*) from t where feature_id<>7",
            "select count(*) from t where feature_id=2147483648",
            "select count(*) from t where feature_id in (1,2)",
            "select count(*) from t where feature_id=7 or feature_id=3",
            "select count(*) from t where feature_id=7 and value_count=1",
            "select count(distinct cell_id) from t where feature_id=7",
            "select cell_id,sum(value_count) from t where feature_id=7 group by 1",
            "select cell_id,count(*) from t where feature_id>2 group by 1",
            "select count(*) from read_parquet('other') where feature_id=1",
        ]:
            with self.subTest(sql=q), self.assertRaises((ValueError, BrokenPipeError)):
                run(self.store, self.ticket, q)

    def test_late_corruption(self):
        for what, after in [("data", 127), ("index", 5)]:
            for mode in ("missing", "short", "corrupt"):
                got = 0
                store = self.store

                class Broken:
                    mode = "disk"

                    def span(self, blob, lo, hi, kind):
                        nonlocal got
                        raw = store.span(blob, lo, hi, kind)
                        if kind == what:
                            got += 1
                            if got == after:
                                if mode == "missing":
                                    raise FileNotFoundError()
                                if mode == "short":
                                    return raw[:-1]
                                return bytes([raw[0] ^ 1]) + raw[1:]
                        return raw

                out = BytesIO()
                before = set(SHARED.glob("scan-*"))
                with (
                    self.subTest(which=what, mode=mode),
                    self.assertRaises((ValueError, FileNotFoundError)),
                ):
                    run(
                        Broken(),
                        self.ticket,
                        CASES["dense"].sql,
                        Options(groups=1, cache_pages=0, frame=1),
                        out,
                    )
                self.assertEqual(got, after)
                self.assertEqual(out.getvalue(), b"")
                self.assertFalse(set(SHARED.glob("scan-*")) - before)

    def test_wide_file_ids_across_frames(self):
        meta = self.directory().meta
        for i in (4096, 65536, 7812500, 2**32 + 1, 2**45):
            with Planner(CASES["one"].sql) as z:
                z.bind(self.ticket["identity"], meta, 30, 2)
                self.assertEqual(z.range_frame([(i, 0, 64, 4, 24)]), [(i, 4, 24)])
                self.assertEqual(list(z.bounds([(-(2**31), -(2**31))])), [(-(2**31), -(2**31))])
                self.assertEqual(z.range_frame([(i + 1, 0, 64, 12, 22)]), [(i + 1, 12, 22)])
                z.finish()
        for i in (12, 13, 2**63):
            with self.assertRaises(ValueError), Planner(CASES["one"].sql) as z:
                z.bind(self.ticket["identity"], meta, 48, 2)
                z.range_frame([(13, 0, 64, 4, 24)])
                list(z.bounds([(-(2**31), -(2**31))]))
                z.range_frame([(i, 0, 64, 4, 24)])
                z.finish()


def setUpModule():
    if os.environ.get("ZD_TEST_CHANNELS") == "1":
        from guest_channels import runtime_transport

        unittest.enterModuleContext(runtime_transport())


if __name__ == "__main__":
    unittest.main()
