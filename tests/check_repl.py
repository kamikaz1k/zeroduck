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
    assert __debug__
    assert SAMPLE in run("--help").stdout
    assert run("--sql", "  " + SAMPLE + " ;  ").stdout == "3,100\n"
    assert sha256((ROOT / ".build/table").read_bytes()).hexdigest() == V47
    assert run("-q", SAMPLE, SOURCE, SOURCE).stdout == "6,200\n"
    assert not run("--sql", expected=2).stdout
    assert not run("--sql", "", expected=2).stdout
    assert not run(SOURCE.parent / "no-such-input.parquet", expected=2).stdout

    queries = [PREFIX + "customer_id " + op + " 1000"
               for op in ("=", "<>", "<", "<=", ">", ">=")]
    queries.extend(PREFIX + term for term in ["amount < -19", "customer_id = 1050",
                                              "customer_id > 1200", "amount >= -20"])
    queries += ["SELECT COUNT(*), SUM(customer_id) FROM t WHERE amount >= 80"]
    with duckdb.connect(config={"threads": 1}) as db:
        db.read_parquet(str(SOURCE)).create_view("t")
        def answer(q):
            n, total = db.execute(q).fetchone()
            return f"{n},{'NULL' if total is None else total}\n"
        expected = "".join(map(answer, queries))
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
    print(f"{len(queries)} SQL answers matched DuckDB {duckdb.__version__}.")
    print(f"{len(invalid)} bad lines rejected. Recovery, file binding, duplicates, EOF and v47 digest passed.")


if __name__ == "__main__":
    main()
