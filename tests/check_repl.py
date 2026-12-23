"""Exercise the public SQL entry points against DuckDB on the same fixture."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import tempfile

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples/orders.parquet"
PREFIX = "SELECT COUNT(*), SUM(amount) FROM t WHERE "
SAMPLE = PREFIX + "customer_id >= 1000"
V47 = "28edb8cf1e3c066f330be43dc1406c947771fa963993c51f03be1386b039bf0e"


def run(*args, stdin="", expected=0):
    env = os.environ.copy()
    env.pop("ZEROLANG_READER", None)
    p = subprocess.run([ROOT / "zeroduck", *args], input=stdin, cwd=ROOT.parent,
                       capture_output=True, timeout=90, text=True, env=env)
    assert p.returncode == expected, p
    return p


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    assert SAMPLE in run("--help").stdout
    assert run("--sql", "  " + SAMPLE + " ;  ").stdout == "3,100\n"
    assert sha256((ROOT / ".build/table").read_bytes()).hexdigest() == V47
    assert run("-q", SAMPLE, SOURCE, SOURCE).stdout == "6,200\n"
    assert not run("--sql", expected=2).stdout
    assert not run("--sql", "", expected=2).stdout
    assert not run("--sql", SAMPLE, "github:unknown-fixture", expected=2).stdout
    assert not run(SOURCE.parent / "no-such-input.parquet", expected=2).stdout

    queries = [PREFIX + "customer_id " + op + " 1000"
               for op in ("=", "<>", "<", "<=", ">", ">=")]
    queries.extend(PREFIX + term for term in ["amount < -19", "customer_id = 1050",
                                              "customer_id > 1200", "amount >= -20"])
    queries += ["SELECT COUNT(*), SUM(customer_id) FROM t WHERE amount >= 80"]
    shards = [ROOT / f"examples/orders-{letter}.parquet" for letter in "ab"]
    # Same files and statement as the README GitHub demo, without a network
    # dependency. Hit missing IDs, NULL measures and both sides of the split.
    sharded = [PREFIX + "customer_id >= 49000",
               PREFIX + "customer_id = 49997", PREFIX + "customer_id = 50000",
               PREFIX + "customer_id = 99999", PREFIX + "customer_id > 99999",
               PREFIX + "amount < 0", PREFIX + "amount >= 0",
               "SELECT COUNT(*), SUM(customer_id) FROM t WHERE amount <> 0"]
    with duckdb.connect(config={"threads": 1}) as db:
        db.read_parquet(str(SOURCE)).create_view("t")
        def answer(q):
            [(n, total)] = db.execute(q).fetchall()
            return f"{n},{'NULL' if total is None else total}\n"
        expected = "".join(map(answer, queries))
        db.read_parquet(list(map(str, shards))).create_view("t", replace=True)
        combined = "".join(map(answer, sharded))
        assert combined.startswith("49756,-1285\n")
    assert run(*shards, stdin=";\n".join(sharded) + ";\n.quit\n").stdout == combined
    # Exercise CRLF, empty lines, both terminators and EOF without a newline.
    data = "\r\n".join(["", "  ", *(q + (";" if i % 2 else "") for i, q in enumerate(queries))])
    assert run(stdin=data).stdout == expected
    invalid = ["SELECT 1", "select count(*), sum(amount) from t where customer_id >= 1000",
               PREFIX + "missing >= 1", PREFIX + "customer_id == 1",
               PREFIX + "customer_id > 9223372036854775808",
               SAMPLE + "&lt1200", SAMPLE + " OR TRUE", SAMPLE + "; SELECT 1",
               SAMPLE + ";;", SAMPLE + " AND region = 'CA'", SAMPLE + " | cat",
               "$(echo unsafe)", "!", ".system echo bad"]
    with tempfile.TemporaryDirectory(dir=ROOT / ".build") as tmp:
        path = Path(tmp) / "a file with spaces.parquet"
        path.write_bytes(SOURCE.read_bytes())
        data = "\n".join([SAMPLE, *invalid, SAMPLE, ".quit", SAMPLE]) + "\n"
        p = run("--", path, stdin=data, expected=2)
        assert p.stdout == "3,100\n3,100\n", p
        assert p.stderr.count("Query rejected") == len(invalid), p
    assert run(stdin=".exit\n" + SAMPLE).stdout == ""
    print(f"{len(queries)} small and {len(sharded)} two-shard SQL answers matched DuckDB {duckdb.__version__}.")
    print(f"{len(invalid)} bad lines rejected. Recovery, file binding, duplicates, EOF and v47 digest passed.")


if __name__ == "__main__":
    main()
