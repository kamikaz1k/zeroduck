"""Controlled SQL probes on the original files. Generate answers with host DuckDB."""
from hashlib import sha256
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
REAL = ROOT/".build/real"
# Each build is fixed. All predicates are on the fact side.
# Limits below include both endpoints of the selectivity sweep.
FILTERS = (
    ("lineitem", "promos", "quantity", "dk", "cents", "attr", (2, 13, 25, 38, 50)),
    ("sf1", "supplier1", "l_suppkey", "s_suppkey", "price_cents", "s_nationkey",
     (201, 2501, 5001, 7501, 9801)),
    ("random131072", "d131072", "fk", "dk", "amount", "attr",
     (2621, 32768, 65536, 98304, 128451)),
    ("taxi", "zones", "PULocationID", "dk", "cents", "attr", (20, 100, 151, 213, 265)),
)


def panel(which):
    if which == "layout":
        cases = (Path(__file__).parents[1]/"cases.tsv").read_text().splitlines()
        for start in ("supplier1", "small"):
            row, = [row.split("\t") for row in cases if row.startswith(start+"\t")]
            name, kind, build, sql = row
            for n in (1, 3, 5, 7, 8, 9, 10, 12, 15, 16, 17, 20, 24, 32, 48, 64):
                yield f"{name}-{n}", f"{kind}@{n}", build, sql
        return
    assert which in ("filtered", "scalar","skew")
    tests = FILTERS
    if which=="skew":
        # Same multiset sorted by key plus a second distribution with
        # roughly half its keys missing from the build.
        tests = [(kind,"d131072","fk","dk","amount","attr",
                  (16384,32768,49152,65536,81920,98304,114688,131072))
                 for kind in ("ordered131072","miss131072")]
    for kind, build, key, dk, measure, attr, cutoffs in tests:
        amount = "t."+measure
        fields = f"count(*), sum({amount}), count({amount}), min({amount}), max({amount})"
        if which != "scalar":
            fields = f"d.{attr}, " + fields
        query = f"SELECT {fields} FROM t JOIN d ON t.{key}=d.{dk} WHERE t.{key} < "
        tail = f" GROUP BY d.{attr} ORDER BY 1" if which != "scalar" else ""
        for k in cutoffs:
            yield f"{kind}-{k}", kind, build, query+str(k)+tail+";"


def paths(folder, kind):
    base, _, n = kind.partition("@")
    if base in ("lineitem", "taxi"):
        directory = REAL/("sf10/balanced" if base == "lineitem" else "yellow_narrow")
        files = sorted(directory.glob("*.parquet"))
        assert len(files) == 12
    else:
        files = sorted(folder.glob(base+"-*.parquet"))
        assert len(files) == (10 if base == "sf1" else 8)
    return [str(files[i%len(files)]) for i in range(int(n or len(files)))]


def prepare(folder, which):
    import duckdb
    if not __debug__ or duckdb.__version__ != "2.0.1":
        raise RuntimeError("Use DuckDB 2.0.1 with assertions enabled")
    db = duckdb.connect(config={"threads": 4})
    with (folder/"profile.tsv").open("w") as tsv, (folder/"profile-answers.txt").open("w") as ans:
        print("case,files,groups,total,selected")
        for name, kind, build, sql in panel(which):
            fact = paths(folder, kind)
            print(name, kind, build, sql, sep="\t", file=tsv)
            db.read_parquet(fact).create_view("t", replace=True)
            db.read_parquet(str(folder/(build+".parquet"))).create_view("d", replace=True)
            rows = db.execute(sql).fetchall()
            rendered = "".join(",".join("NULL" if x is None else str(x) for x in row)+"\n" for row in rows)
            print(name, sha256(rendered.encode()).hexdigest(), file=ans)
            total, groups = db.execute(
                "SELECT sum(num_rows),sum(num_row_groups) FROM parquet_file_metadata(?)", [fact]
            ).fetchall()[0]
            matches = sum(row[int(which in ("filtered","skew"))] for row in rows)
            assert 0 < matches <= total
            if which == "layout":
                assert matches == total
            print(f"{name},{len(fact)},{groups},{total},{matches}")


if __name__ == "__main__":
    prepare(Path(sys.argv[1]),sys.argv[2])
