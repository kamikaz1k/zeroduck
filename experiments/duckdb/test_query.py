from pathlib import Path
import tempfile
import unittest

import duckdb
from query import count_ge


class QueryTest(unittest.TestCase):
    def test_counts(self):
        with tempfile.TemporaryDirectory() as directory, duckdb.connect() as db:
            path = Path(directory) / "test.parquet"
            db.sql("""select i as n from range(-520, 521) t(i)
                      union all select null
                      union all select '-9223372036854775808'::bigint
                      union all select 9223372036854775807""").write_parquet(str(path))
            for cutoff in [-2**63, -1, 0, 520, 2**63 - 1]:
                expected = db.execute("select count(*) from read_parquet(?) where n >= ?",
                                      [str(path), cutoff]).fetchone()[0]
                self.assertEqual(count_ge(path, "n", cutoff), expected)

    def test_empty_and_null(self):
        with tempfile.TemporaryDirectory() as directory:
            for size in (0, 10):
                path = Path(directory) / f"{size}.parquet"
                duckdb.sql(f"select null::integer as n from range({size})").write_parquet(str(path))
                self.assertEqual(count_ge(path, "n", 0), 0)
