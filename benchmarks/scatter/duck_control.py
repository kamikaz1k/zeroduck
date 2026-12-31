"""Benchmark only. DuckDB owns both partial aggregation and final SQL.

The control accepts only the predeclared Case statements. Also run the
original SQL unchanged over every source file in one DuckDB process.
"""

from pathlib import Path

from native import Native, image_sha
from r2_pages import check, integer
from runtime import Result


def literal(x):
    return "'" + str(x).replace("'", "''") + "'"


def db_args(db, sql, threads=1, *, scratch=None, work=None):
    setup = (
        f"SET threads={threads}; SET memory_limit='256MiB'; "
        "SET enable_progress_bar=false; SET preserve_insertion_order=false; "
    )
    # The original-file oracle runs separately. Both distributed SQL stages
    # must respect the job's spill limit, including an explicit zero.
    if scratch is not None:
        integer(scratch, 0, (1 << 43) - 1)
        temp = (Path(work) if work is not None else Path(".")) / "duck.tmp"
        setup += (
            f"SET temp_directory={literal(temp)}; "
            f"SET max_temp_directory_size='{scratch}MiB'; "
        )
    return [
        db,
        "-batch",
        "-bail",
        "-noheader",
        "-csv",
        "-nullvalue",
        "NULL",
        ":memory:",
        "-c",
        setup + sql,
    ]


def relation(paths):
    check(paths, "missing control inventory")
    return "read_parquet([" + ",".join(map(literal, paths)) + "])"


class Duck:
    name = "duckdb"

    def __init__(self, binaries, db, case):
        self.binaries = Path(binaries)
        self.db = db
        self.image = image_sha(Path(db))
        self.case = case

    def partial(self, sql, paths, groups, scratch, work):
        check(sql == self.case.sql, "unknown control SQL")
        columns = "cell_id,count(*)" if self.case.group else "count(*),sum(value_count)"
        by = " GROUP BY 1" if self.case.group else ""
        sub = f"SELECT {columns} FROM {relation(paths)} WHERE feature_id={self.case.key}{by}"
        return Native(db_args(self.db, sub, scratch=scratch, work=work)), b""

    def gather(self, sql, groups, scratch, work):
        return Native(self.gather_args(sql, scratch, work)), b""

    def gather_args(self, sql, scratch, work=None):
        check(sql == self.case.sql, "unknown control SQL")
        if self.case.group:
            fields = "{'cell_id':'INTEGER','n':'BIGINT'}"
            columns, by = "cell_id,sum(n)", " GROUP BY 1 ORDER BY 2 DESC,1"
            if self.case.limit:
                by += f" LIMIT {self.case.limit}"
        else:
            fields = "{'n':'BIGINT','total':'HUGEINT'}"
            columns, by = "coalesce(sum(n),0),sum(total)", ""
        table = (
            "read_csv('/dev/stdin',header=false,auto_detect=false,parallel=false,"
            f"delim=',',nullstr='NULL',columns={fields})"
        )
        return db_args(self.db, f"SELECT {columns} FROM {table}{by}", scratch=scratch, work=work)

    @staticmethod
    def stats(lines, files, groups, scratch):
        check(not lines, "DuckDB diagnostic")
        return {"consumed": files}  # No spill counters in the CLI.

    @staticmethod
    def header(sequence, size):
        return b""

    @staticmethod
    def close(tasks):
        return b""


def direct(db, files, sql, threads):
    """Independent inventory. No shared planner, directory or ranged projection."""
    view = "CREATE TEMP VIEW t AS SELECT * FROM " + relation(files) + "; "
    result = Result()
    with Native(db_args(db, view + sql, threads)) as proc:
        proc.end()
        result.receive(proc)
        check(not proc.complete("direct DuckDB scan failed"), "unexpected DuckDB diagnostic")
        return dict(threads=threads, answer=result.summary(), **proc.usage)
