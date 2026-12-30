"""Small offline fixtures and independent answers. Never constructs a PB of data."""

from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import struct
import tempfile

import duckdb
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from reference import ROOT, VERSION, connect

WORK = ROOT / ".build/vm-input/tpch-small"
GROUP = 122880
SF_ROWS = 6001215
LO, HI = -(1 << 63), (1 << 63) - 1
LARGE = (1 << 32) + 15
FAR = (126 << 32) + 15
SEED = 20261229


def require(ok, msg="fixture mismatch"):
    if not ok:
        raise ValueError(msg)


def digest(path):
    with path.open("rb") as f:
        return sha256(f.read()).hexdigest()


def capture_frame(values):
    """Emit the writer's decoded i64 vector. Keep zero values distinct from NULLs."""
    require(values.type == pa.int64())
    a = values.fill_null(0).to_numpy().astype("<i8", copy=False)
    valid = values.is_valid().to_numpy(zero_copy_only=False)
    bits = np.packbits(valid, bitorder="little").tobytes() if values.null_count else b""
    raw = struct.pack("<II", len(a), len(bits)) + a.tobytes() + bits
    return raw, np.unique(a[valid])


def wide_table(slot, source):
    """Shift a separate 8K-row projection into 64-bit key bands. Test data only."""
    rng = np.random.default_rng(SEED + slot)
    n = 8192
    k = source.column("l_partkey").combine_chunks().to_numpy().astype("int64").copy()
    k += (slot % 8 + 1) * (1 << 32)
    k += 10_000_000
    if slot % 3:
        k = k % 1024 + (slot % 8 + 1) * (1 << 32) + 20_000_000
    k[:3] = [501, -777, 501]  # scattered, repeated across files
    k[3] = [15, LARGE, FAR, -4294967281][slot % 4]
    if slot in (0, 31, 32, 63):
        k[4:7] = [LO + slot, HI - slot, 0]
    if slot == 63:
        k[-3:] = [HI - 100, HI - 100, HI - 100]
    nulls = rng.integers(0, 23, n) == 0
    nulls[:7] = False
    nulls[-3:] = False
    return pa.table(
        {"l_partkey": pa.array(k, mask=nulls), "l_extendedprice": source.column("l_extendedprice")}
    )


def materialize(out, db):
    # Original SF1 rows, original names, decimal scales and order. Split only
    # at the reference file's Parquet group boundaries for both CLI readers.
    db.execute("CALL dbgen(sf=1)").fetchall()
    require(db.execute("SELECT count(*) FROM lineitem").fetchone()[0] == SF_ROWS)
    refs = json.loads((ROOT / "benchmarks/results/tpch/sf1-reference.json").read_text())
    with (out / "reference.sql").open("w") as f:
        f.write(db.execute("SELECT query FROM tpch_queries() WHERE query_nr=6").fetchone()[0])
    sql = (out / "reference.sql").read_text()
    require(sha256(sql.encode()).hexdigest() == refs["queries"][5]["sql_sha256"])
    require(str(db.execute(sql).fetchone()[0]) == "123141078.2283")
    # Check composite membership as well as the simple domains.
    for relationship in [
        "lineitem ANTI JOIN partsupp ON (l_partkey=ps_partkey AND l_suppkey=ps_suppkey)",
        "lineitem ANTI JOIN orders ON l_orderkey=o_orderkey",
        "orders ANTI JOIN customer ON o_custkey=c_custkey",
        "partsupp ANTI JOIN part ON ps_partkey=p_partkey",
        "partsupp ANTI JOIN supplier ON ps_suppkey=s_suppkey",
        "supplier ANTI JOIN nation ON s_nationkey=n_nationkey",
        "customer ANTI JOIN nation ON c_nationkey=n_nationkey",
        "nation ANTI JOIN region ON n_regionkey=r_regionkey",
    ]:
        require(db.execute("SELECT count(*) FROM " + relationship).fetchone()[0] == 0, relationship)
    for name in ("sf1", "wide"):
        (out / name).mkdir(exist_ok=True)
    for i, start in enumerate(range(0, SF_ROWS, GROUP)):
        name = out / "sf1" / f"{i:02}.parquet"
        count = db.execute(
            f"""
            COPY (SELECT * FROM lineitem WHERE rowid >= {start} AND rowid < {start + GROUP})
            TO ? (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 122880)
        """,
            [str(name)],
        ).fetchall()[0][0]
        require(count == min(GROUP, SF_ROWS - start))
    # Use actual amounts, but keep modified IDs out of the SF1 database.
    source = db.sql("SELECT l_partkey,l_extendedprice FROM lineitem LIMIT 524288").to_arrow_table()
    for i in range(64):
        table = wide_table(i, source.slice(i * 8192, 8192))
        if i == 0:
            # The current reader rejects this decimal representation even for
            # a key-only query. Keep it as an explicit compatibility control.
            pq.write_table(
                table,
                out / "unsupported.parquet",
                compression="snappy",
                use_dictionary=False,
                store_decimal_as_integer=False,
            )
        pq.write_table(
            table,
            out / "wide" / f"{i:02}.parquet",
            compression="snappy",
            data_page_version="1.0",
            use_dictionary=i % 3 != 0,
            dictionary_pagesize_limit=1024 if i % 3 == 2 else 1 << 20,
            data_page_size=4096,
            store_decimal_as_integer=True,
        )
    return refs


def prepare(out, name, db, keys, refs):
    folder = out / name
    files = sorted(folder.glob("*.parquet"))
    expected = 49 if name == "sf1" else 64
    require(len(files) == expected)
    rows, hits, widths, lookup, sets, encodings = [], [], [], [], [], set()
    with (folder / "inputs").open("wb") as frames, (folder / "capture.want").open("wb") as want:
        for i, f in enumerate(files):
            pf = pq.ParquetFile(f)
            require(pf.num_row_groups == 1)
            rg = pf.metadata.row_group(0)
            group = {rg.column(j).path_in_schema: rg.column(j) for j in range(rg.num_columns)}
            for col in group["l_partkey"].encodings:
                encodings.add(col)
            widths.append(sum(group[c].total_compressed_size for c in ("l_partkey", "l_extendedprice")))
            vals = pf.read(columns=["l_partkey"]).column(0).combine_chunks()
            frame, unique = capture_frame(vals)
            frames.write(frame)
            raw = unique.tobytes()
            want.write(struct.pack("<I4s", len(raw) + 4, b"ZDK2") + raw)
            (folder / f"{i:02}.want").write_bytes(raw)
            rows.append(len(vals))
            sets.append(unique)
            defined = vals.drop_null().to_numpy()
            if name == "sf1":
                require(int(np.sum(defined == 15)) == refs["lineitem_match_counts"]["part_15"][i])
            hits.append([int(np.sum(defined == k)) for k in keys])
    # An independent SQL scan checks the raw input, including NULLs and exact decimals.
    db.read_parquet([str(p) for p in files]).create_view("trial", replace=True)
    selected = ",".join(str(k) for k in keys)
    answers = {
        k: (n, s)
        for k, n, s in db.execute(f"""
       SELECT l_partkey,count(*),sum(l_extendedprice)
       FROM trial WHERE l_partkey IN ({selected}) GROUP BY 1
    """).fetchall()
    }
    if name == "sf1":
        require(db.execute("SELECT count(*) FROM trial").fetchall()[0][0] == SF_ROWS)
        # Compare rows directly, group by group. The bound above also catches
        # losses at the tail. No full-table sort or high-memory hash join.
        for i, path in enumerate(files):
            expected_rows = db.sql(
                f"SELECT * FROM lineitem WHERE rowid>={i * GROUP} AND rowid<{(i + 1) * GROUP}"
            ).to_arrow_table()
            actual = pq.read_table(path)
            require(actual.column_names == expected_rows.column_names)
            # Arrow field nullability can differ between SQL and Parquet.
            for field in actual.column_names:
                col, ref = actual[field], expected_rows[field]
                if col.type != ref.type:
                    col = col.cast(ref.type, safe=True)
                require(col.equals(ref), f"SF1 values changed in group {i} field {field}")
        require(
            db.execute((out / "reference.sql").read_text().replace("lineitem", "trial")).fetchone()[0]
            == Decimal("123141078.2283")
        )
    for j, k in enumerate(keys):
        count, amount = answers.get(k, (0, None))
        require(sum(group[j] for group in hits) == count)
        mask = sum(1 << i for i, group in enumerate(hits) if group[j])
        lookup.append(
            dict(
                key=k,
                count=count,
                total=str(amount) if amount is not None else "NULL",
                mask=f"{mask:016x}",
                files=mask.bit_count(),
                column_bytes=sum(w for i, w in enumerate(widths) if mask >> i & 1),
            )
        )
    # A single pass over the full vector inventory checks every candidate slot.
    universe = np.unique(np.concatenate(sets))
    bits = np.zeros(len(universe), dtype="<u8")
    for i, unique in enumerate(sets):
        bits[np.searchsorted(universe, unique)] |= np.uint64(1 << i)
    for i, unique in enumerate(sets):
        require(np.array_equal(universe[((bits >> i) & 1) != 0], unique))
    records = np.empty(len(universe), dtype=[("key", "<i8"), ("mask", "<u8")])
    records["key"], records["mask"] = universe, bits
    (folder / "records").write_bytes(records.tobytes())
    with (folder / "cases.tsv").open("w") as f:
        for trial in lookup:
            print(trial["key"], trial["mask"], trial["count"], trial["total"], sep="\t", file=f)
    return dict(
        files=len(files),
        rows=sum(rows),
        parquet_bytes=sum(f.stat().st_size for f in files),
        column_bytes=sum(widths),
        encodings=sorted(encodings),
        keys=len(universe),
        memberships=sum(map(len, sets)),
        nulls=db.execute("SELECT count(*)-count(l_partkey) FROM trial").fetchall()[0][0],
        trials=lookup,
    )


def main():
    require(duckdb.__version__ == VERSION)
    WORK.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="zd-small-") as tmp, connect(Path(tmp)) as db:
        ext = ROOT / ".build/tpch.duckdb_extension"
        db.execute("LOAD '" + str(ext).replace("'", "''") + "'" if ext.is_file() else "LOAD tpch")
        refs = materialize(WORK, db)
        print("SF1, eight relationships and Q6 checked", flush=True)
        tests = {
            "sf1": [15, 1, 199999, 200000, 43675, 102101, 67679, 150713, 200001],
            "wide": [LO, HI, HI - 63, HI - 100, 0, 15, LARGE, FAR, -4294967281, 501, -777, LARGE + 1],
        }
        report = {}
        for name, keys in tests.items():
            info = prepare(WORK, name, db, keys, refs)
            report[name] = info
            print(name, info["rows"], info["keys"], info["memberships"], flush=True)
        (WORK / "input.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
