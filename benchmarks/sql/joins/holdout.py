"""Generate an independent dense vs one missing key control on unchanged files."""
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT/".build/join-tests"
MISSING = 6173


def variants():
    for panel, fact, dimension, fk, dk, amount, attr in (
        ("random", "random131072", "d131072", "fk", "dk", "amount", "attr"),
        ("supplier", "sf10", "supplier10", "l_suppkey", "s_suppkey", "price_cents", "s_nationkey"),
    ):
        measures = f"count(*), sum(t.{amount}), count(t.{amount}), min(t.{amount}), max(t.{amount})"
        for group, column in (("total", None), ("attribute", attr), ("key", dk)):
            fields = (f"d.{column}, " if column else "")+measures
            order = f" GROUP BY d.{column} ORDER BY 1" if column else ""
            for shape in ("dense","gap"):
                clause = f" WHERE d.{dk} <> {MISSING}" if shape=="gap" else ""
                sql = f"SELECT {fields} FROM t JOIN d ON t.{fk}=d.{dk}{clause}{order};"
                yield f"{panel}-{group}-{shape}", fact, dimension, sql


def manifest():
    return "".join("\t".join(row)+"\n" for row in variants())


def answers():
    # Both keys are unique, consecutive and cover the entire fact input.
    # Compute the independent answers by aggregating the fact keys directly.
    # Only the attribute queries require a lookup. Check the overall count
    # and amount against the unjoined relation even for those.
    import duckdb
    if not __debug__ or duckdb.__version__ != "2.0.1":
        raise RuntimeError("Use DuckDB 2.0.1 with assertions enabled")
    with duckdb.connect(config={"threads": 4}) as db:
        for case, fact, dimension, sql in variants():
            panel, group, shape = case.split("-")
            if panel=="random":
                folder, keys, total = DATA/"scale", 131072, 4194304
                fk, dk, amount = "fk", "dk", "amount"
            else:
                folder, keys, total = DATA/"tpch", 100000, 59986052
                fk, dk, amount = "l_suppkey", "s_suppkey", "price_cents"
            if group=="total" and shape=="dense":
                files = sorted(folder.glob(fact+"-*.parquet"))
                assert len(files) == (8 if panel=="random" else 10)
                db.read_parquet(list(map(str,files))).create_view("t",replace=True)
                db.read_parquet(str(folder/(dimension+".parquet"))).create_view("d",replace=True)
                start = int(panel=="supplier")
                dimension_stats, = db.execute(
                    f"SELECT count(*),count(DISTINCT {dk}),min({dk}),max({dk}) FROM d").fetchall()
                assert dimension_stats == (keys,keys,start,start+keys-1)
                domain, = db.execute(
                    f"SELECT count(DISTINCT {fk}),count({fk}),min({fk}),max({fk}) FROM t").fetchall()
                assert domain == (keys,total,start,start+keys-1)
            direct = sql.replace(f" JOIN d ON t.{fk}=d.{dk}", "").replace("d."+dk, "t."+fk)
            rows = db.execute(sql).fetchall()
            if group=="attribute":
                assert len(rows)==(98 if panel=="random" else 25)
            else:
                assert rows == db.execute(direct).fetchall()
            if group=="total":
                assert len(rows)==1 and (rows[0][0]==total if shape=="dense" else 0<rows[0][0]<total)
            else:
                if group=="key":
                    assert len(rows)==keys-(shape=="gap")
                where = "" if shape=="dense" else f" WHERE {fk}<>{MISSING}"
                totals, = db.execute(f"SELECT count(*), sum({amount}), count({amount}) FROM t"+where).fetchall()
                assert tuple(sum(r[i] or 0 for r in rows) for i in (1,2,3)) == totals
            raw = "".join(",".join("NULL" if v is None else str(v) for v in row)+"\n" for row in rows)
            yield case,sha256(raw.encode()).hexdigest()


if __name__ == "__main__":
    if sys.argv[1:]==["--manifest"]:
        print(manifest(), end="")
    else:
        for case, digest in answers():
            print(case, digest, flush=True)
