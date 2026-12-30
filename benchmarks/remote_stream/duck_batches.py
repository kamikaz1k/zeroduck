"""Additional benchmark control. DuckDB scans the same bounded file batches
and combines its own partials in SQL. Only the benchmark's fixed statements
are eligible. The direct, unmodified DuckDB SQL control is separate.
"""

from cases import CASES
from r2_pages import check
from runtime import DB, GUEST, MAX_FILES, Process


class Batches(Process):
    def __init__(self, sql):
        from model import CASES as probes

        (case,) = {c for c in (*CASES.values(), *probes.values()) if c.sql == sql}
        self.case = case
        self.pending = None
        self.files = self.batches = 0
        columns = "cell_id INTEGER,n BIGINT" if case.group else "n BIGINT,total HUGEINT"
        self.init = (
            "SET threads=1; SET memory_limit='128MiB'; SET preserve_insertion_order=false; "
            "SET enable_progress_bar=false; CREATE TEMP TABLE partials(" + columns + "); "
        )
        super().__init__([DB, "-batch", "-bail", "-noheader", "-csv", "-nullvalue", "NULL", ":memory:"])

    def submit(self, path):
        self.batch([path])

    def batch(self, paths):
        check(self.pending is None and 0 < len(paths) <= MAX_FILES, "DuckDB batch size")
        check(
            all(p.startswith(GUEST + "/") and len(p) < 256 and not set(p) & set("'\r\n") for p in paths),
            "bad DuckDB path",
        )
        values = ",".join("'" + p + "'" for p in paths)
        select = "cell_id,count(*)" if self.case.group else "count(*),sum(value_count)"
        by = " GROUP BY 1" if self.case.group else ""
        self.files += len(paths)
        self.batches += 1
        # No local LIMIT, and no reduction in the controller. The CLI
        # acknowledges only after its INSERT statement has completed.
        statement = (
            self.init + f"INSERT INTO partials SELECT {select} FROM read_parquet([{values}]) "
            f"WHERE feature_id={self.case.key}{by}; SELECT {self.files};\n"
        )
        self.init = ""
        self.pending = f"{self.files}\n".encode()
        self.send(statement.encode())

    def release(self):
        check(self.pending and self.exact(len(self.pending)) == self.pending, "bad DuckDB release")
        self.pending = None

    def immutable(self, paths):
        self.batch(paths)
        self.release()

    def finish(self, result):
        check(self.pending is None and self.files > 0, "unfinished DuckDB handoff")
        if self.case.group:
            query = "SELECT cell_id,sum(n) FROM partials GROUP BY 1 ORDER BY 2 DESC,1"
            if self.case.limit:
                query += f" LIMIT {self.case.limit}"
        else:
            query = "SELECT sum(n),sum(total) FROM partials"
        self.send((query + ";\n").encode())
        self.end()
        result.receive(self)
        check(not self.complete(), "DuckDB batch diagnostic")
        return dict(consumed=self.files, batches=self.batches)
