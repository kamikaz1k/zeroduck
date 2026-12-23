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
    base = bytes.fromhex(" ".join(line.partition(";")[0] for line in
                                 (ROOT / "engine/table.hex").read_text().splitlines()))
    assert sha256(base).hexdigest() == V47
    sql = (ROOT / ".build/zeroduck-sql").read_bytes()
    assert sql == bytes.fromhex(" ".join(line.partition(";")[0] for f in ("reader", "frontend")
                               for line in (ROOT / f"engine/sql/{f}.hex").read_text().splitlines()))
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
    assert run("--sql", "select Count(*)\nfrom t WHERE region IN ('CA', 'US')").stdout == "5\n"
    assert run("--sql", "SELECT count(*), sum(amount) FROM t\n"
               "  WHERE customer_id >= 1000 AND region IN ('CA', 'US')").stdout == "3,100\n"
    assert run("--sql", "SELECT '0x' || hex(region), n\nFROM (\n  SELECT region, count(*) n\n"
               "  FROM t\n  WHERE region <> ''\n  GROUP BY 1\n  ORDER BY n DESC LIMIT 2\n)"
               "\nORDER BY n DESC;").stdout == "0x4341,3\n0x5553,2\n"
    assert run("-q", "select count(distinct region) FROM t;").stdout == "2\n"
    extra = [
        (SAMPLE.lower(), "3,100"),
        (SAMPLE + " AND region = 'CA'", "2,120"),
        ("SELECT region, count(*) n FROM t GROUP BY region ORDER BY n DESC", '"CA",3\n"US",2'),
        ("SELECT '0x' || hex(region), count(*) n FROM t WHERE region <> '' GROUP BY 1 ORDER BY n DESC LIMIT 1", "0x4341,3"),
        ("SELECT sum(amount)::VARCHAR||'/'||count(amount)::VARCHAR FROM t", "279/4"),
        ("SELECT count(*) FROM t WHERE region = ';&|:'", "0"),
        ("select region, count(*) n from t group by 1 order by n desc limit 2", '"CA",3\n"US",2'),
        ("SELECT count(DISTINCT customer_id) FROM t WHERE customer_id BETWEEN 999 AND 1050","3"),
        ("SELECT count(DISTINCT customer_id) FROM t WHERE customer_id IN (999, 1200, 999)","2"),
        ("SELECT count(*) FROM t WHERE region LIKE '%'", "5"),
        ("SELECT SUM(amount), min(amount), max(amount) FROM t WHERE starts_with(region, 'C')", "200,80,120")
    ]
    assert run(stdin="".join(q+";\n" for q,_ in extra)).stdout == "".join(v+'\n' for _,v in extra)
    invalid = ["SELECT 1", "SELECT SUM(amount), SUM(customer_id) FROM t",
               PREFIX + "missing >= 1", PREFIX + "customer_id == 1",
               PREFIX + "customer_id > 9223372036854775808",
               SAMPLE + "&lt1200", SAMPLE + " OR TRUE", SAMPLE + "; SELECT 1",
               SAMPLE + ";;", SAMPLE + " AND region = 'CA' AND", SAMPLE + " | cat",
               SAMPLE + " OR customer_id IS NULL AND amount > 0",
               "SELECT count(*) FROM read_parquet('/outside.parquet')",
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
    print(f"{len(extra)} extended statements and {len(invalid)} rejections passed, plus recovery,"
          " file binding, duplicates, EOF, v47 digest and SQL image bytes.")


if __name__ == "__main__":
    main()
