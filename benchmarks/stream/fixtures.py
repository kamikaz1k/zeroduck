"""Prepare deterministic test-only SQL and Parquet inputs. No benchmark query runs through Python."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import random
import shutil

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / ".build/vm-input/stream"
STAGE = BASE / "qa"
SEED = 0x5A445543
MIN_I64, MAX_I64 = -(1 << 63), (1 << 63) - 1
PRESET = [MIN_I64, MAX_I64, -(1 << 32), -3, -1, 0, 1, 3, 1 << 32, 1 << 48, 97, 7, 11]
SCHEMA = pa.schema([("k", pa.int64()), ("v", pa.int64()), ("d", pa.int32()), ("tag", pa.string())])


def put(name, rows, i):
    schema = SCHEMA if i % 3 else pa.schema(list(reversed(SCHEMA)))
    tab = pa.Table.from_pylist(rows, schema=schema)
    pq.write_table(
        tab,
        STAGE / name,
        use_dictionary=bool(rows and i % 4 in (0, 1)),
        compression=["snappy", "none", "zstd"][i % 3],
        data_page_version="1.0" if i % 2 else "2.0",
        row_group_size=[183, 4096, 1024, 2048][i % 4],
        data_page_size=4096,
    )


def random_files():
    rng = random.Random(SEED)
    files = {}
    for i, n in enumerate((0, 1, 3, 17, 131, 255, 299, 641, 777, 1111, 1813, 2135, 2993, 3197)):
        name = f"part {i}.parquet"
        rows = []
        for j in range(n):
            key = rng.choice(PRESET) if j % 5 else rng.randint(-300, 300)
            if i in (4, 7):
                key = j % 7
            if i == 3 or (i not in (4, 7, 10) and j % 13 == 0):
                key = None
            rows.append(
                dict(
                    k=key,
                    v=None
                    if j % 11 == 0
                    else rng.choice(PRESET)
                    if j % 23 == 0
                    else rng.randint(-500, 500),
                    d=None if j % 19 == 0 else rng.randint(-17, 31),
                    tag=None if j % 31 == 0 else rng.choice(["red", "orange", "rose", "blue", "r", ""]),
                )
            )
        put(name, rows, i)
        files[name] = rows
    return files


def csv(rows):
    return "".join(",".join("NULL" if v is None else str(v) for v in row) + "\n" for row in rows)


def expected_order(pairs):
    return sorted(pairs, key=lambda item: (-item[1], item[0] is None, item[0]))


def main():
    STAGE.mkdir(parents=True, exist_ok=True)
    files = random_files()
    db = duckdb.connect()
    db.execute("SET threads=1")
    rng = random.Random(SEED + 1)
    cases = []
    expected = sha256()
    references = Counter()
    names = list(files)

    def bind(label, indices):
        paths = [names[i] for i in indices]
        content = str(len(paths)) + "\n" + "".join(f"qa/{p}\n" for p in paths)
        (STAGE / f"{label}.paths").write_text(content)
        db.from_parquet([str(STAGE / p) for p in paths]).create_view("t", replace=True)
        rows = [r for p in paths for r in files[p]]
        if db.execute("SELECT count(*) FROM t").fetchone()[0] != len(rows):
            raise AssertionError("occurrence mismatch")
        return rows

    def case(label, sql, cap, *, order=False, python=None):
        ref_sql = sql + (" ORDER BY 1" if order else "")
        rows = db.execute(ref_sql).fetchall()
        if python is not None:
            if rows != python:
                raise AssertionError((sql, rows[:3], python[:3]))
            references["independent"] += 1
        kind = "group" if " GROUP BY " in sql else "scalar"
        references[kind] += 1
        out = csv(rows).encode()
        expected.update(out)
        ident = f"test{len(cases):04d}"
        (STAGE / f"{ident}.want").write_bytes(out)
        cases.append(f"{ident}\t{label}\t{cap}\t{kind}\t{sql};\n")

    # File order, retries as intentional repeated paths, empty and all-NULL files.
    paths = [
        [0],
        [0, 0],
        [1],
        [3, 0, 3],
        [4, 7, 4],
        [2, 3, 4, 5],
        [0, 5, 0, 3],
        list(range(14)),
        list(range(13, -1, -1)),
    ]
    paths += [[rng.randrange(14) for _ in range(rng.randint(2, 8))] for _ in range(15)]
    filters = [
        "k BETWEEN -16 AND 16",
        "k IS NOT NULL",
        "d IS NULL",
        "k IN (-3, 0, 1, 7, 97)",
        "v >= 10 AND d <= 4",
        "d >= -9 AND k < 7",
        "starts_with(tag, 'r')",
        "contains(tag, 'e')",
        "tag IN ('red','rose') AND v >= -7",
        "d BETWEEN -3 AND 4 OR k = 97",
        "v < -99999",
        "v IS NULL",
        "k IS NULL",
    ]
    for i, indexes in enumerate(paths):
        label = f"set{i:02d}"
        rows = bind(label, indexes)
        keys = [r["k"] for r in rows if r["k"] is not None]
        groups = Counter(r["k"] for r in rows)
        scalar = [
            (
                len(rows),
                len(keys),
                sum(keys) if keys else None,
                min(keys, default=None),
                max(keys, default=None),
            )
        ]
        case(label, "SELECT count(*),count(k),sum(k),min(k),max(k) FROM t", 1, python=scalar)
        cap = rng.choice([3, 7, 8, 15, 31, 33, 127, 513, 4096])
        case(
            label,
            "SELECT k,count(*) n FROM t GROUP BY 1 ORDER BY n DESC,1",
            cap,
            python=expected_order(groups.items()),
        )
        case(label, "SELECT k,count(*) FROM t GROUP BY k", 129, order=True)
        for j in range(5):
            clause = filters[(5 * i + j) % len(filters)]
            key = ("k", "d", "k")[j % 3]
            limit = rng.choice([1, 3, 5, 9, 13, 33, 127, 131072])
            cap = rng.choice([7, 16, 32, 65, 512, 131072])
            case(
                label,
                f"SELECT {key},count(*) FROM t WHERE {clause} GROUP BY 1 ORDER BY 2 DESC,1 LIMIT {limit}",
                cap,
            )
            case(label, f"SELECT max(v),min(v),sum(v),count(v),count(*) FROM t WHERE {clause}", cap)
    # Exact 8-way boundaries at 1, 8, 9, 64 and 65 runs, no input rescans.
    for n in (1, 2, 7, 8, 9, 63, 64, 65):
        name = f"merge-{n}.parquet"
        rows = [dict(k=(j * 257) % n, v=j, d=j, tag="r") for j in range(n)]
        put(name, rows, 5)
        files[name] = rows
        names.append(name)
        label = f"runs{n}"
        bind(label, [-1])
        for cap in (1, 3, n):
            case(
                label,
                "SELECT k,count(*) n FROM t GROUP BY 1 ORDER BY n DESC,1",
                cap,
                python=[(v, 1) for v in range(n)],
            )
    # Keep more than one page across an equal-count boundary and include INT64 endpoints.
    for idx, vals in enumerate(
        (
            [MIN_I64, MAX_I64] * 9 + [None, 0, -1, 1] * 9,
            [0] * 9000 + list(range(-300, 301)) + [None] * 8000,
            [MIN_I64] * 50,
            [MAX_I64] * 50,
            [None, 0, 1, 2, 3, 4, 5, 6, 7] * 250,
        )
    ):
        name = f"skew-{idx}.parquet"
        rows = [dict(k=k, v=j, d=j % 20, tag="blue") for j, k in enumerate(vals)]
        put(name, rows, idx)
        files[name] = rows
        names.append(name)
        label = f"skew{idx}"
        bind(label, [-1, -1])
        expected_pairs = expected_order(Counter(vals * 2).items())
        for limit in (1, 5, len(expected_pairs), 131072):
            case(
                label,
                f"SELECT k,count(*) n FROM t GROUP BY 1 ORDER BY n DESC,1 LIMIT {limit}",
                8,
                python=expected_pairs[:limit],
            )
        case(label, "SELECT sum(k),count(k),count(*) FROM t", 16)
    # The stock demo is used for command-line checks.
    for item in ("orders-a.parquet", "orders-b.parquet", "orders.paths", "orders.parquet"):
        shutil.copyfile(ROOT / "examples" / item, STAGE / item)
    (STAGE / "cases.tsv").write_text("".join(cases))
    manifest = dict(
        seed=SEED,
        duckdb=duckdb.__version__,
        pyarrow=pa.__version__,
        cases=len(cases),
        checks=dict(references),
        sha256=expected.hexdigest(),
    )
    (STAGE / "reference.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(manifest)


if __name__ == "__main__":
    main()
