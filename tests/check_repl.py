"""Exercise the public SQL entry points against DuckDB on the same fixture."""
from hashlib import sha256
import os
from pathlib import Path
from shutil import copy2, copytree
import subprocess
import tempfile

import duckdb

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "examples/orders.parquet"
DIMENSION = ROOT / "examples/customer_segments.parquet"
JOIN = "SELECT d.segment_id, count(*), sum(f.amount) FROM t f JOIN d USING(customer_id) GROUP BY 1 ORDER BY 1"
SELF = "SELECT count(*), sum(f.amount) FROM t f JOIN t b ON f.customer_id=b.customer_id"
REMOTE = "SELECT count(*), sum(t.amount) FROM t JOIN d USING (customer_id)"
PREFIX = "SELECT COUNT(*), SUM(amount) FROM t WHERE "
SAMPLE = PREFIX + "customer_id >= 1000"
V47 = "28edb8cf1e3c066f330be43dc1406c947771fa963993c51f03be1386b039bf0e"
READERS = {
    "baseline": ("join-bounded", "8cd67b20ac38fdcf9e8f57ccb9611c93e155dc25eee928ce92425f2808a38921"),
    "buffered": ("zeroduck-joins", "b6b6f4f7a2abbc151942f8616f14164e37f998ee26e4cf3eb56487b6093ef9e6"),
    "decoder": ("zeroduck-decoder", "6ec822a8dc02c9e0d25372bb0cd9adddc7843d1c9f8d92327cfef570bce9af1b"),
    "shared": ("zeroduck-shared", "16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63"),
    "text": ("zeroduck-text", "50a899f2cd4547e80e772ba1a09252e87fcc7a542f97b655343fc5e73194d107"),
    "sparse": ("zeroduck-sparse", "8460d4c30c236026f0ac73054a0a710a4114b0c060e8211e0fd17a782e05433a"),
    "adaptive": ("zeroduck-adaptive", "fdac4e0234db9c62eb8eb0dc9c1b48379294d3432042ce4ed621029b25fe3a64"),
}
DEFAULT = "adaptive"


def run(*args, stdin="", expected=0):
    env = os.environ.copy()
    env.pop("ZEROLANG_READER", None)
    env.pop("ZERODUCK_SQL_READER", None)
    p = subprocess.run([ROOT / "zeroduck", *args], input=stdin, cwd=ROOT.parent,
                       capture_output=True, timeout=90, text=True, env=env)
    assert p.returncode == expected, p
    return p


def demo_package(shards, expected):
    # Assemble exactly the paths in the small archive. Do not depend on a
    # committed HEAD, files in the main build directory or GitHub access.
    recipe = (ROOT/"README.md").read_text().split("ZeroDuck-demo.tar.gz HEAD", 1)[1].split("```", 1)[0]
    paths = [Path(name) for name in recipe.split() if name != "\\"]
    with tempfile.TemporaryDirectory(dir=ROOT/".build") as name:
        root = Path(name)/"ZeroDuck"
        for path in paths:
            assert not path.is_absolute() and ".." not in path.parts
            (root/path).parent.mkdir(parents=True, exist_ok=True)
            if (ROOT/path).is_dir():
                copytree(ROOT/path, root/path)
            else:
                copy2(ROOT/path, root/path)
        assert (root/"LICENSE").read_bytes() == (ROOT/"LICENSE").read_bytes()
        (root/".tools").mkdir()
        copy2(ROOT/".tools/zero", root/".tools/zero")
        cache = root/".build/github"
        cache.mkdir(parents=True)
        for path in [SOURCE, *shards]:
            copy2(path, cache/(sha256(path.read_bytes()).hexdigest()+".parquet"))
        env = dict(os.environ, ZERODUCK_OFFLINE="1", ZEROLANG_READER="default", ZERODUCK_SQL_READER="default")
        def check(args, result, stdin=""):
            p = subprocess.run([root/"zeroduck", *args], cwd=root, capture_output=True, timeout=90,
                               env=env, text=True, input=stdin)
            assert p.returncode == 0 and p.stdout == result, p
        check(["--dimension", "examples/customer_segments.parquet", "-q", JOIN],
              "10,2,100\n20,2,219\n30,1,NULL\n")
        check(["--dimension", "github:orders", "-q", REMOTE, "github:orders-a", "github:orders-b"], expected)
        default = root/".build"/READERS[DEFAULT][0]
        assert default.read_bytes() == (ROOT/".build"/default.name).read_bytes()
        for choice, (binary, digest) in READERS.items():
            env["ZERODUCK_SQL_READER"] = choice
            check(["--dimension", "github:orders", "-q", REMOTE, "github:orders-a", "github:orders-b"], expected)
            check([], "3,100\n4,199\n", SAMPLE+";\n"+SELF+";\n.quit\n")
            assert sha256((root/".build"/binary).read_bytes()).hexdigest() == digest
        env.pop("ZERODUCK_SQL_READER")
        check(["-q", SAMPLE], "3,100\n")
        assert default.read_bytes() == (ROOT/".build"/default.name).read_bytes()
        env["ZERODUCK_SQL_READER"] = "bad"
        p = subprocess.run([root/"zeroduck", "-q", SAMPLE], cwd=root, capture_output=True, env=env, text=True)
        assert p.returncode == 2 and not p.stdout and "ZERODUCK_SQL_READER" in p.stderr
    print(f"The standalone demo rebuilt all {len(READERS)} readers and joined three pinned blobs offline.")


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    assert SAMPLE in run("--help").stdout
    assert run("--sql", "  " + SAMPLE + " ;  ").stdout == "3,100\n"
    base = bytes.fromhex(" ".join(line.partition(";")[0] for line in
                                 (ROOT / "engine/table.hex").read_text().splitlines()))
    assert sha256(base).hexdigest() == V47
    sql = (ROOT/".build"/READERS[DEFAULT][0]).read_bytes()
    source = subprocess.check_output(["bash", ROOT/"engine/sql/join/source.sh", "--"+DEFAULT], text=True)
    assert sql == bytes.fromhex(" ".join(line.partition(";")[0] for line in source.splitlines()))
    assert run("-q", SAMPLE, SOURCE, SOURCE).stdout == "6,200\n"
    assert run("-q", SAMPLE, "--scratch-mib", "0", "--max-replays", "0", SOURCE).stdout == "3,100\n"
    for wrong in [("--scratch-mib", "-1"), ("--max-replays", ""), ("--scratch-mib","2,3"),
                  ("--max-replays","1","--max-replays","2"), ("--groups-in-memory","5")]:
        assert not run("-q", SAMPLE, *wrong, expected=2).stdout
    assert not run("--sql", expected=2).stdout
    assert not run("--sql", "", expected=2).stdout
    assert not run("--sql", SAMPLE, "github:unknown-fixture", expected=2).stdout
    assert not run(SOURCE.parent / "no-such-input.parquet", expected=2).stdout
    assert run("-q", SELF).stdout == "4,199\n"
    assert run("--dimension", DIMENSION, "-q", SELF).stdout == "4,199\n"
    assert run("--dimension", DIMENSION, "-q", JOIN).stdout == "10,2,100\n20,2,219\n30,1,NULL\n"
    assert run("-q", JOIN, "--dimension", DIMENSION, "--", SOURCE, SOURCE).stdout == (
        "10,4,200\n20,4,438\n30,2,NULL\n")
    for args in [("--dimension",), ("--dimension", ""), ("-q", JOIN),
                 ("--dimension", DIMENSION, "--dimension", SOURCE, "-q", JOIN),
                 ("--dimension", SOURCE.parent/"missing.parquet", "-q", JOIN),
                 ("-q", SELF, SOURCE, SOURCE)]:
        assert not run(*args, expected=2).stdout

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
        db.read_parquet(str(SOURCE)).create_view("d")
        remote = answer(REMOTE)
        assert remote == "4,231\n"
    demo_package(shards, remote)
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
        path.write_bytes(DIMENSION.read_bytes())
        lines = (SAMPLE, JOIN, JOIN.replace("JOIN", "LEFT JOIN"), SELF, SAMPLE, ".quit")
        p = run("--dimension", path, SOURCE, stdin="\n".join(lines) + "\n", expected=2)
        assert p.stdout == "3,100\n10,2,100\n20,2,219\n30,1,NULL\n4,199\n3,100\n", p
        assert p.stderr.count("Query rejected") == 1, p
    assert run(stdin=".exit\n" + SAMPLE).stdout == ""
    print(f"{len(queries)} small and {len(sharded)} two-shard SQL answers matched DuckDB {duckdb.__version__}.")
    print(f"{len(extra)} extended statements and {len(invalid)} rejections passed, plus recovery,"
          " file binding, duplicates, EOF, v47 digest and SQL image bytes.")
    print("Self-join, separate dimension, repeated shards, argument errors and mixed prompt passed.")


if __name__ == "__main__":
    main()
