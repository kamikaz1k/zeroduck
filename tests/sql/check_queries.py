"""Check the real SQL executable on new Parquet files, without benchmark data."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import platform
import random
import re
import shutil
import subprocess
import sys
import tempfile

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from publication.replay import answers, sql_queries


def workload():
    # Prevent future changes to either set of examples quietly weakening this gate.
    cases = [s.split("\t") for s in (ROOT / "benchmarks/sql/cases.tsv").read_text().splitlines()]
    expected = answers()
    assert len(cases) == 18
    for (key, digest, q), (original, ref) in zip(cases, sql_queries(), strict=True):
        assert key == original and expected[key] == digest
        assert q == re.sub(r" FROM [A-Za-z_]+", " FROM t", ref) + ";"
        yield key, q


def make_fixture(root):
    """Same physical families, independent values, useful ties, NULLs and endpoints."""
    sets = ["events", "renamed", "groups"]
    for folder in sets:
        (root / folder).mkdir()
    keys = ("CA", 'A"B', "a,b", "line\nend", "", "O'Neil", "σ", None)
    schema = [("PULocationID", pa.int32()), ("cents", pa.int64()),
              ("RegionID", pa.int32()), ("width_px", pa.int32()),
              ("quantity", pa.int32()), ("AdvEngineID", pa.int32()),
              ("UserID", pa.int64()), ("SearchPhrase", pa.binary()),
              ("SearchEngineID", pa.int32()), ("URL", pa.binary()), ("Title", pa.binary()),
              ("CounterID", pa.int32()), ("EventDate", pa.int32()),
              ("DontCountHits", pa.int32()), ("IsRefresh", pa.int32()),
              ("MobilePhoneModel", pa.binary()), ("state", pa.string()),
              ("group", pa.int32())]
    names = {n: f"field_{i}" for i, (n, _) in enumerate(schema)}
    names["cents"] = "bill total"
    names["URL"] = "From"
    names["AdvEngineID"] = 'customer"key'
    names["SearchPhrase"] = "Term"
    byte_key = lambda x: None if x is None else x.encode()
    for shard in range(9):
        def row(i):
            k = i % len(keys)
            return (None if i % 17 == 0 else i % 128, None if i % 23 == 0 else
                    [-(2**63), 2**63-1, 2**62, -1000, 73][i % 5],
                    None if i % 19 == 0 else i % 6 - 3,
                    None if i % 5 == 1 else i*11 - 7,
                    i % 51, [0, 3, -1, 7, 7, 3, -1, None][k],
                    None if k == 2 or i % 29 == 0 else 2**55 + i % 67,
                    byte_key(keys[k]), [-1, 4, 2, 1, 0, None, None, -3][k],
                    byte_key(["", "google", "Google", "𐀀", "xygoogle", None][i % 6]),
                    byte_key(["a", "", "google\0news", "Q", None][i % 5]),
                    62 + int(i % 5 == 0), [15886, 15887, 15917, 15918][(i // 7) % 4],
                    int(i % 31 == 0), int(i % 13 == 0), byte_key(keys[(i // 5) % 8]),
                    keys[k], i % 3)
        rows = [row(i) for i in range(601*shard, 601*(shard+1))]
        cols = {name: pa.array(vals, typ) for (name, typ), vals in zip(schema, zip(*rows), strict=True)}
        def put(folder, data):
            pq.write_table(pa.table(data), root / folder / f"p{shard}.parquet",
                           compression="snappy" if shard % 3 else "none",
                           data_page_version="2.0" if shard % 2 else "1.0",
                           use_dictionary=shard % 4 < 2, row_group_size=183)
        put("events", cols)
        put("renamed", {names[n]: cols[n] for n in reversed(cols)})
        # A single file contains both all-defined and nullable pages. The
        # null key has rows even when every corresponding measure is NULL.
        n = 1024
        key = [(i % 17 - 8 if i < n//2 or i % 3 else None) for i in range(n)]
        put("groups", {"k": pa.array(key, pa.int32()),
                       "m": pa.array([None if x is None else i % 13 for i, x in enumerate(key)], pa.int64())})
    return names


def statements(names, seed):
    for key, q in workload():
        ranked = "ORDER BY n DESC LIMIT" in q
        yield "events", q, ranked
        def rename(m):
            return '"' + names[m[0]].replace('"', '""') + '"'
        changed = re.sub(r"\b(?:" + "|".join(n for n in names if n != "group") + r")\b", rename, q)
        yield "renamed", changed.replace("SELECT ", "seLECT    ").replace(" FROM t", "  FrOm T"), ranked
    for q in [
        "SELECT COUNT(*) FROM t",
        "SELECT SUM(cents), count(cents), max(cents), min(cents), count(*) FROM t",
        "SELECT count(*),count(cents), min(cents), max(cents), SUM(cents) FROM t WHERE state='CA'",
        "SELECT sum(cents)::VARCHAR||'/'||count(cents)::VARCHAR,concat(sum(cents),'/',count(cents)) FROM t WHERE cents IS NULL",
        "SELECT SUM(cents), COUNT(*), COUNT(cents), MIN(cents), MAX(cents) FROM t WHERE quantity < -1",
        "SELECT max(cents),sum(cents),min(cents) FROM t WHERE cents IN (-9223372036854775808,9223372036854775807)",
        "select count(distinct RegionID) from T where REGIONid >= -1",
        "SELECT count(distinct RegionID) FROM t WHERE RegionID IS NULL",
        "SELECT count(distinct RegionID) FROM t WHERE RegionID BETWEEN -2 AND 2",
        "SELECT count(distinct RegionID) FROM t WHERE RegionID IN (0, 2, -1, -1)",
        "SELECT count(distinct quantity) FROM t WHERE quantity IN ("+",".join(map(str,range(16)))+")",
        "SELECT count(distinct cents) FROM t WHERE cents IN (-9223372036854775808,0,9223372036854775807)",
        "SELECT count(distinct cents) FROM t WHERE cents >= -1000 AND cents < 74",
        "SELECT count(distinct cents) FROM t WHERE cents BETWEEN 100 AND -10",
        "SELECT count(distinct quantity) FROM t WHERE quantity BETWEEN 2 AND 41 AND quantity != 5",
        "SELECT count(distinct state) FROM t WHERE state IS NOT NULL",
        "SELECT count(distinct state) FROM t WHERE state IN ('', 'σ', 'CA', 'CA')",
        "SELECT count(distinct state) FROM t WHERE state <> ''",
        "SELECT count(*) FROM t WHERE state IN ('CA','O''Neil','','σ')",
        "select count(*) from t where starts_with(state,'O''') or contains(state,'a,')",
        "SELECT count(*) FROM t WHERE contains(state,';:|&')",
        "SELECT count(*) FROM t WHERE state LIKE '%ei%' OR state LIKE 'A%'",
        'SELECT count(*) FROM t WHERE "GROUP" in (1,2)',
        "SELECT count(*) FROM t WHERE octet_length(URL) = 0",
        "SELECT count(*) FROM t WHERE octet_length(Title) != 0",
        "SELECT count(*) FROM t WHERE Title IS NOT NULL",
        "SELECT count(*) FROM t WHERE state LIKE '%'",
        "SELECT count(*) FROM t WHERE state LIKE ''",
        "SELECT count(*) FROM t WHERE state LIKE 'O''Neil'",
        "SELECT count(*) FROM t WHERE starts_with(state,'') AND state <= 'σ'",
        "SELECT count(*) FROM t WHERE contains(decode(Title),'news')",
        "SELECT count(*) FROM t WHERE quantity BETWEEN 13 AND 8",
        "SELECT count(*) FROM t WHERE state <> '' AND quantity = 1 OR state IS NOT NULL",
        "SELECT "+",".join(["SUM(cents)"]*32)+" FROM t",
        "SELECT count(cents),sum(cents),concat(sum(cents),'/',count(cents)) FROM t WHERE cents IS NULL",
        "SELECT count(cents),sum(cents),sum(cents)::varchar||'/'||count(cents)::varchar FROM t WHERE cents IS NULL",
        "select count(*) from t where cents >= -1000 and cents < 74 and quantity != 0",
        "select count(*) from t where cents is null or quantity < 3",
        "select count(*) from t where cents is null and quantity < 3 or cents < 0",
        "SELECT count(*) FROM t WHERE " + " AND ".join(["quantity >= -1"] * 40),
        "SELECT RegionID,count(*) n FROM t WHERE state = 'CA' GROUP BY 1 ORDER BY count(*) DESC, 1 ASC",
        "SELECT AdvEngineID, count(*) n FROM t GROUP BY 1 ORDER BY 2 DESC, AdvEngineID LIMIT 3",
        "SELECT RegionID,count(DISTINCT UserID) n FROM t GROUP BY RegionID ORDER BY count(DISTINCT UserID) DESC,1",
        "SELECT RegionID, count(*) n FROM t WHERE RegionID IS NULL GROUP BY RegionID ORDER BY n DESC",
        "SELECT RegionID, count(*) n FROM t WHERE RegionID < -9 GROUP BY 1 ORDER BY n DESC LIMIT 10",
        "SELECT RegionID, count(*) n FROM t WHERE quantity BETWEEN 1 AND 5 AND state = 'CA' GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 4",
        "SELECT RegionID, count(*) n FROM t WHERE quantity IN (0,12,15,19) GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 3",
        "SELECT RegionID, count(DISTINCT UserID) n FROM t WHERE quantity IN (0,12,15,19) GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 5",
    ]:
        yield "events", q, False
    for q in [
        "SELECT state,count(*) n FROM t GROUP BY state ORDER BY n DESC",
        "SELECT '0x'||hex(SearchPhrase),count(*) n FROM t GROUP BY SearchPhrase ORDER BY n DESC",
        "SELECT '0x'||hex(Title),count(*) n FROM t GROUP BY Title ORDER BY n DESC",
        "SELECT state,count(DISTINCT UserID) n FROM t GROUP BY state ORDER BY n DESC",
        "SELECT '0x'||hex(Title),count(DISTINCT UserID) n FROM t WHERE quantity IN (9,17) GROUP BY Title ORDER BY n DESC",
        "SELECT state,count(*) n FROM t WHERE quantity BETWEEN 1 AND 10 AND state <> '' GROUP BY 1 ORDER BY n DESC LIMIT 8",
        "SELECT SearchEngineID,state,count(*) n FROM t WHERE state <> '' GROUP BY 1,2 ORDER BY n DESC LIMIT 8",
        "SELECT state,count(*) n FROM t WHERE state <> '' GROUP BY 1 ORDER BY 2 DESC",
        "SELECT '0x'||hex(SearchPhrase),n FROM (SELECT SearchPhrase,count(*) n FROM t WHERE octet_length(SearchPhrase)>0 GROUP BY 1 ORDER BY n DESC LIMIT 10) ORDER BY n DESC",
        "SELECT SearchEngineID,'0x'||hex(SearchPhrase),n FROM (SELECT SearchEngineID,SearchPhrase,count(*) n FROM t WHERE octet_length(SearchPhrase)>0 GROUP BY 1,2 ORDER BY n DESC LIMIT 10) ORDER BY n DESC",
    ]:
        yield "events", q, True
    for where in ("", " WHERE k IS NOT NULL", " WHERE k IS NULL", " WHERE k < -1",
                  " WHERE k >= -3 AND k <= 2", " WHERE k BETWEEN -2 AND 0 AND k != -1",
                  " WHERE k>=-5 AND k IS NOT NULL", " WHERE k < -1 OR k IS NULL",
                  " WHERE k IN (-3, 2)", " WHERE k IN ("+",".join(map(str,range(-8,8)))+")"):
        for measure in ("*", "DISTINCT m"):
            yield "groups", f"SELECT k, count({measure}) n FROM t{where} GROUP BY k ORDER BY n DESC, k", False
    rng = random.Random(seed)
    # Probe both the signed comparison fold and duplicate elimination.
    for _ in range(32):
        col=rng.choice(("RegionID","cents","quantity","UserID"))
        if rng.randrange(2):
            values=rng.choices([-2**63,-1000,-1,0,1,2,2**55,2**62,2**63-1],
                               k=rng.randint(2,16))
            expr=col+" IN ("+",".join(map(str,values))+")"
        else:
            expr=f"{col} BETWEEN {rng.randint(-2000,5)} AND {rng.randint(-8,2000)}"
        yield "events",f"SELECT COUNT(DISTINCT {col}) FROM t WHERE "+expr,False
    rng = random.Random(seed)
    for _ in range(72):
        def term():
            col = rng.choice(["quantity", "RegionID", "AdvEngineID", "PULocationID"])
            op = rng.choice(["=", "<", ">", "<=", "<>", "!=", ">=", "BETWEEN", "IN", "IS"])
            if op == "BETWEEN":
                return f"{col} BETWEEN {rng.randint(-3, 0)} AND {rng.randint(1, 12)}"
            if op == "IN":
                return f"{col} IN (-1,0,{rng.randint(1, 12)})"
            if op == "IS":
                return col + rng.choice([" IS NULL", " IS NOT NULL"])
            return f"{col} {op} {rng.randint(-3, 9)}"
        expr = rng.choice([" AND ", " OR "]).join(term() for _ in range(rng.randint(1, 7)))
        yield "events", "SELECT count(*),sum(cents),count(cents) FROM t WHERE " + expr, False


def invalid():
    one = "SELECT count(*) FROM t"
    grouped = "SELECT k, count(*) n FROM t"
    yield from [
        "", ">", "SELECT", "DELETE FROM t", "SELECT 1", "SELECT * FROM t",
        one+"; SELECT count(*) FROM t", one+" ;;", one+" garbage", one+" WHERE k == 0",
        "SELECT count(*) FROM x", "SELECT count(*) FROM read_parquet('outside.parquet')",
        "SELECT count(*) FROM read_parquet(['groups/p0.parquet'])",
        "SELECT SUM(k),MAX(m) FROM t", "SELECT SUM(unknown) FROM t", "SELECT k, count(*) FROM t",
        "SELECT count(DISTINCT k),count(*) FROM t", "SELECT count(DISTINCT k) FROM t WHERE m=1",
        "SELECT count(DISTINCT k) FROM t WHERE k IN ("+",".join(map(str,range(17)))+")",
        "SELECT count(DISTINCT k) FROM t WHERE k > 1 OR k IS NULL",
        "SELECT count(DISTINCT k) FROM t WHERE k >= 0 AND m < 1",
        one+" WHERE k = 9223372036854775808", one+" WHERE k < -9223372036854775809",
        one+" WHERE k=3 OR m=1 AND k=4", one+" WHERE k IS", one+" WHERE k IN (1,)",
        one+" WHERE k between 1 and", one+" WHERE k=3&amp", one+" WHERE k=2 AND",
        one+" WHERE starts_with(k,'')", one+" WHERE k = '3'", one+" WHERE m=+1",
        one+" WHERE k=3 | cat", one+" WHERE m=1 -- comment", one+" WHERE k IS NOT",
        grouped+" GROUP BY m ORDER BY n DESC", grouped+" GROUP BY k ORDER BY z DESC",
        grouped+" GROUP BY k ORDER BY n ASC", grouped+" GROUP BY k ORDER BY n DESC, m",
        grouped+" GROUP BY k ORDER BY n DESC LIMIT 0", grouped+" GROUP BY k LIMIT -1",
        grouped+" GROUP BY k ORDER BY n DESC LIMIT 131073",
        grouped+" GROUP BY k ORDER BY n DESC LIMIT 10; DROP TABLE t",
        "SELECT " + ",".join(["SUM(k)"]*33) + " FROM t",
    ]


def execute(root, apple):
    if apple:
        rel = "/inputs/" + root.name
        cmd = ["benchmarks/vm/guests.sh", "apple", "bash", rel+"/worker.sh", rel]
    elif platform.system() == "Linux" and platform.machine() == "aarch64":
        cmd = ["bash", str(root / "worker.sh"), str(root)]
    else:
        cmd = ["docker", "run", "--rm", "--network", "none", "--read-only",
               "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user", "65534:65534",
               "--tmpfs", "/tmp:rw,exec,size=8m", "--platform", "linux/arm64",
               "-v", f"{root}:/case:ro", "rust:1.90-slim-bookworm", "bash", "/case/worker.sh", "/case"]
    return subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, timeout=420).stdout.splitlines()


def run(root, options):
    (root / "reader").write_bytes(options.reader.read_bytes())
    (root / "reader").chmod(0o755)
    root.chmod(0o755)
    shutil.copyfile(Path(__file__).with_name("worker.sh"), root / "worker.sh")
    fixtures = make_fixture(root)
    cases, expected = [], []
    with duckdb.connect(config={"threads": 1}) as db:
        current = None
        for folder, q, ranked in statements(fixtures, options.seed):
            if folder != current:
                current = folder
                files = sorted((root/folder).glob("*.parquet"))
                db.read_parquet([str(f) for f in files]).create_view("t", replace=True)
            values = db.execute(q).fetchall()
            rows = [["NULL" if v is None else str(v) for v in row] for row in values]
            cases.append((folder, q))
            expected.append((rows, ranked))
            # Also pass paths as literal SQL and require exact ordered agreement with argv.
            if len(cases) <= 54 and folder == "events":
                paths = ",".join("'" + folder + "/" + f.name + "'" for f in files)
                cases.append((folder, q.replace(" FROM t", f" FROM read_parquet([{paths}])")))
                expected.append((rows, ranked))
    valid = len(cases)
    for q in invalid():
        cases.append(("groups", q))
        expected.append((None, False))
    for test in ("state LIKE '%end'", "state LIKE 'a_c'", "state IN ('a,b')",
                 "state = 'unfinished", "contains(state,'a') AND",
                 "octet_length(URL) > 4", "octet_length(URL) >= 0", "state IS NULL"):
        cases.append(("events", "SELECT count(*) FROM t WHERE " + test))
        expected.append((None, False))
    (root / "cases.tsv").write_text("".join(f"{folder}\t{q}\n" for folder, q in cases))
    results = execute(root, options.apple)
    failures = []
    for i, ((folder, q), (wanted, ranked), result) in enumerate(zip(cases, expected, results, strict=True)):
        rc, data = result.decode().split(":", 1)
        raw = bytes.fromhex(data)
        try:
            if wanted is None:
                assert rc == "2" and not raw
            else:
                assert rc == "0"
                actual = list(csv.reader(io.StringIO(raw.decode(), newline=""), strict=True))
                if ranked:
                    assert [r[-1] for r in actual] == [r[-1] for r in wanted]
                    assert sorted(actual) == sorted(wanted)
                else:
                    assert actual == wanted
        except (AssertionError, UnicodeError, csv.Error) as ex:
            failures.append(i)
            if len(failures) <= 16:
                print(f"{i} {folder} {q[:260]}\n  status={rc}, got={raw[:128]!r}, "
                      f"expected={str(wanted)[:150]} {ex}", file=sys.stderr)
    report = {"duckdb": duckdb.__version__, "pyarrow": pa.__version__, "seed": options.seed,
              "reader_sha256": sha256((root / "reader").read_bytes()).hexdigest(),
              "valid_queries": valid, "expected_rejections": len(cases)-valid,
              "failures": failures, "shards": len(list(root.glob("*/*.parquet")))}
    print(json.dumps(report, indent=2))
    if failures:
        raise SystemExit(1)


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apple", action="store_true", help="Run in the existing isolated benchmark VM")
    parser.add_argument("--reader", type=Path, default=ROOT/".build/zeroduck-sql")
    parser.add_argument("--seed", type=int, default=918284)
    options = parser.parse_args()
    base = ROOT / ".build/vm-input" if options.apple else ROOT / ".build"
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="sql-", dir=base) as tmp:
        run(Path(tmp), options)


if __name__ == "__main__":
    main()
