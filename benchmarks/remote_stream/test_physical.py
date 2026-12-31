"""Differential on real distinct Parquet objects with sparse and unknown coverage."""

import os
import random
import unittest
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from oracle import reference
from query import Options, run
from r2_pages import (
    SPAN,
    Directory,
    Local,
    build_tree,
    digest,
    file_leaves,
    file_record,
    posting_leaves,
    seal,
)

KEYS = [-(1 << 31), -173, 0, 19, 104, 2**31 - 1]


def experiment(store, seed):
    import pyarrow as pa
    import pyarrow.parquet as pq

    rng = random.Random(seed)
    schema = pa.schema(
        [
            pa.field(name, pa.int32(), metadata={"PARQUET:field_id": str(i)})
            for i, name in enumerate(("cell_id", "feature_id", "value_count"), 1)
        ]
    )
    paths = []
    records = []
    hits = []
    must = []
    count = groups = size = 0
    for i in range(73):
        n = 64 if not i else rng.choice([1, 2, 3, 4, 9])
        output = pa.BufferOutputStream()
        masks = defaultdict(int)
        unknown = 0
        with pq.ParquetWriter(
            output,
            schema,
            compression="snappy",
            use_dictionary=bool(i % 2),
            store_schema=False,
            data_page_version="1.0",
        ) as f:
            for j in range(n):
                # Include an exact, otherwise unindexed high-bit match in file zero.
                rows = [(5000 + i, KEYS[-1] if j == 63 else KEYS[2], -500)]
                for _ in range(5):
                    rows.append(
                        (
                            rng.choice([None, -2, 3, 6, 100, 301, -1]),
                            rng.choice(KEYS[:-1] + [None]),
                            rng.choice([None, 1, 0, -12, 234]),
                        )
                    )
                if i and (i + j) % 11 == 0:
                    unknown |= 1 << j
                else:
                    for _, k, _ in rows:
                        if k is not None:
                            masks[k] |= 1 << j
                count += len(rows)
                f.write_table(pa.table(list(map(list, zip(*rows))), schema=schema))
        if unknown:
            must.append((0, i, unknown))
        hits.extend((k, i, mask) for k, mask in masks.items())
        data = output.getvalue().to_pybytes()
        blob = store.put(data, "data")
        paths.append(str(store.folder / blob.sha))
        size += len(data)
        groups += n
        pf = pq.ParquetFile(pa.BufferReader(data))
        tail = data[-(8 + int.from_bytes(data[-8:-4], "little")) :]
        spans = bytearray()
        for j in range(n):
            group = pf.metadata.row_group(j)
            cols = [group.column(k) for k in range(3)]
            at = [c.dictionary_page_offset or c.data_page_offset for c in cols]
            low = at[0]
            high = at[2] + cols[2].total_compressed_size
            spans.extend(SPAN.pack(low, high, group.num_rows, sha256(data[low:high]).digest()))
        records.append(file_record(blob, tail, spans))
    identity = dict(
        uuid="1f5139b2-7775-4672-9492-71cf4d9c3496",
        field=2,
        sequence=1,
        snapshot="12",
        manifest=digest(b"fixture"),
    )
    meta = dict(
        identity=identity, files=len(paths), groups=groups, rows=count, size=size, source=digest(b"test")
    )
    files = build_tree(store, "file", file_leaves(records, 3), 3)
    index = build_tree(store, "post", posting_leaves(sorted(hits), 11), 4)
    scan = build_tree(store, "post", posting_leaves(must, 3), 4)
    return dict(seal(store, meta, files, index, scan), mode="disk"), paths


class Physical(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = TemporaryDirectory()
        cls.store = Local(Path(cls.temp.name))
        cls.ticket, cls.paths = experiment(cls.store, 1292173)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_last_slot(self):
        d = Directory(self.store, self.ticket)
        self.assertFalse(d.alias)
        self.assertEqual(len(set(self.paths)), 73)

        def choose(rows):
            return (r for r in rows if r[0] <= KEYS[-1] <= r[1])

        self.assertEqual(list(d.records("hits", choose)), [(0, 1 << 63)])

    @unittest.skipUnless(os.environ.get("ZD_GUEST_TEST") == "1", "requires the offline ARM64 guest")
    def test_sql_forms(self):
        import duckdb

        with duckdb.connect(config={"threads": 1}) as db:
            db.from_parquet(self.paths).create_view("t")
            for stmt in (
                "SELECT COUNT(*) FROM t WHERE feature_id=-173;",
                "SELECT SUM(value_count) FROM t WHERE feature_id=19;",
                "SELECT feature_id,COUNT(*) n FROM t WHERE feature_id=104 GROUP BY 1 ORDER BY n DESC,1",
                "SELECT value_count,COUNT(*) n FROM t WHERE feature_id=0 GROUP BY 1 ORDER BY n DESC,1 LIMIT 3",
                "SELECT SUM(value_count) FROM t WHERE feature_id=13",
                "SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=-2147483648 GROUP BY 1 ORDER BY n DESC,1 LIMIT 1",
            ):
                with self.subTest(sql=stmt):
                    want = reference(db, stmt)
                    trial = run(self.store, self.ticket, stmt, Options(groups=1))
                    self.assertEqual(trial["answer"], want)

    @unittest.skipUnless(os.environ.get("ZD_GUEST_TEST") == "1", "requires the offline ARM64 guest")
    def test_full_duckdb_differential(self):
        import duckdb

        with duckdb.connect(config={"threads": 1}) as db:
            db.from_parquet(self.paths).create_view("t")
            checks = 0
            for k in KEYS + [13]:
                for select, group in [
                    ("count(*),sum(value_count)", ""),
                    ("cell_id,count(*)", " group by 1 order by 2 desc,1"),
                ]:
                    sql = f"select {select} from t where feature_id={k}" + group
                    answer = reference(db, sql)
                    for scan in (False, True):
                        with self.subTest(key=k, projection=select, scan=scan):
                            row = run(
                                self.store,
                                self.ticket,
                                sql,
                                Options(
                                    groups=2,
                                    frame=17,
                                    index_window=6,
                                    scan=scan,
                                    data_cache_mib=int(scan),
                                    prefetch_files=not scan,
                                ),
                            )
                            self.assertEqual(row["answer"], answer)
                            self.assertLessEqual(row["peak_slots"], 2)
                            self.assertLessEqual(row["peak_index_pending"], 6)
                            self.assertLessEqual(row["stats"]["peak_keys"], 2)
                            if scan:
                                self.assertEqual(row["cache_objects"], 64)
                                self.assertEqual(row["stats"]["consumed"], 73)
                            if k == 13:
                                self.assertGreater(row["files"], 0)
                                self.assertEqual(answer["preview"], "0,NULL\n" if not group else "")
                            checks += 1
            self.assertEqual(checks, 28)


def setUpModule():
    if os.environ.get("ZD_TEST_CHANNELS") == "1":
        from guest_channels import runtime_transport

        unittest.enterModuleContext(runtime_transport())


if __name__ == "__main__":
    unittest.main()
