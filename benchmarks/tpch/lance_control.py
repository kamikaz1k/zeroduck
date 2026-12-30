"""Isolated Lance comparison. Neither Lance nor this test drives a ZeroDuck query."""

from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory
import json

import duckdb
import lance
import numpy as np
import pyarrow as pa
import pyarrow.dataset as ds

from fixtures import WORK, require
from pages import PAIR


def storage(folder):
    # Include manifests, transactions and all retained files. No block rounding.
    paths = [p for p in folder.rglob("*") if p.is_file()]
    return {
        "files": len(paths),
        "all_bytes": sum(p.stat().st_size for p in paths),
        "index_bytes": sum(p.stat().st_size for p in paths if "_indices" in p.parts),
    }


def exact(lookup, row):
    require(lookup[0] == row["count"])
    require(lookup[1] == (None if row["total"] == "NULL" else Decimal(row["total"])))


def static(out):
    source = WORK / "sf1"
    info = json.loads((WORK / "input.json").read_text())["sf1"]
    files = sorted(source.glob("*.parquet"))
    rows = np.fromfile(source / "records", dtype=PAIR)
    expected = pa.table({"l_partkey": rows["key"], "locations": rows["mask"]})
    location = out / "map.lance"
    side = lance.write_dataset(expected, location)
    before = storage(location)
    side.create_scalar_index("l_partkey", "BTREE")
    side = lance.dataset(location)
    require(side.to_table().sort_by("l_partkey").equals(expected))
    report = {
        "parquet_bytes": info["parquet_bytes"],
        "pairs": info["memberships"],
        "mapped_keys": len(rows),
        "zero_pack_bytes": (source / "index.zdt").stat().st_size,
        "lance_map": before,
        "lance_map_btree": storage(location),
    }
    # Optional full-table Lance control over the same rows. Values come from
    # the source files. Aggregate the filtered Arrow results as exact decimals.
    fullpath = out / "lineitem.lance"
    source_scan = ds.dataset([str(p) for p in files], format="parquet").scanner(use_threads=False)
    full = lance.write_dataset(source_scan.to_reader(), fullpath)
    require(full.count_rows() == info["rows"])
    report["lance_lineitem"] = storage(fullpath)
    full.create_scalar_index("l_partkey", "BTREE")
    full = lance.dataset(fullpath)
    report["lance_lineitem_btree"] = storage(fullpath)
    side_btree = full_btree = 0
    with duckdb.connect() as db:
        db.execute("SET threads=4")
        for trial in info["trials"]:
            expr = f"l_partkey={trial['key']}"
            scanner = side.scanner(columns=["locations"], filter=expr)
            side_btree += int("ScalarIndexQuery" in scanner.explain_plan(True))
            choices = scanner.to_table().column(0).to_pylist()
            mask = choices[0] if choices else 0
            require(len(choices) <= 1 and mask == int(trial["mask"], 16))
            use = [str(p) for i, p in enumerate(files) if not mask or mask >> i & 1]
            answer = db.execute(
                """
                SELECT count(*),sum(l_extendedprice) FROM read_parquet(?) WHERE l_partkey=?
            """,
                [use, trial["key"]],
            ).fetchall()[0]
            exact(answer, trial)
            scanner = full.scanner(columns=["l_extendedprice"], filter=expr)
            full_btree += int("ScalarIndexQuery" in scanner.explain_plan(True))
            values = scanner.to_table().column(0).to_pylist()
            exact((len(values), sum(values) if values else None), trial)
    require(side_btree >= 8 and full_btree >= 8)
    report.update(queries=len(info["trials"]), side_btree_plans=side_btree, full_btree_plans=full_btree)
    return report


def window(out):
    """Same global membership lists as the native 1,024-file experiment."""
    info = json.loads((WORK / "window.json").read_text())
    folder = WORK / "window"
    # The independently derived lists were compared byte-for-byte with
    # the output of the native page reader. Persist these as uint64 lists.
    expected = np.fromfile(folder / "all.out", dtype="<u8")
    offsets = np.zeros(info["keys"] + 1, dtype=np.int32)
    data = np.empty(info["memberships"], dtype="<u8")
    start = 0
    for i in range(info["keys"]):
        length = int(expected[start])
        require(1 <= length <= info["files"])
        offsets[i + 1] = offsets[i] + length
        data[offsets[i] : offsets[i + 1]] = expected[start + 1 : start + 1 + length]
        start += length + 1
    require(offsets[-1] == len(data) and start + 1 == len(expected) and expected[start] == 0)
    keys = np.arange(1, info["keys"] + 1, dtype="<i8")
    table = pa.table({"l_partkey": keys, "locations": pa.ListArray.from_arrays(offsets, data)})
    location = out / "window.lance"
    side = lance.write_dataset(table, location)
    before = storage(location)
    side.create_scalar_index("l_partkey", "BTREE")
    side = lance.dataset(location)
    require(side.to_table().sort_by("l_partkey").equals(table))
    files = sorted(folder.glob("*.parquet"))
    require(len(files) == info["files"])
    ids = {i * (info["domain"] - 1) // (len(files) - 1): str(p) for i, p in enumerate(files)}
    plans = 0
    with duckdb.connect(config={"threads": 4}) as db:
        for trial in info["trials"]:
            expr = f"l_partkey={trial['key']}"
            scan = side.scanner(columns=["locations"], filter=expr)
            plans += int("ScalarIndexQuery" in scan.explain_plan(True))
            choices = scan.to_table().column(0).to_pylist()
            require(len(choices) <= 1)
            paths = [ids[v] for v in choices[0]] if choices else []
            require(len(paths) == trial["files"])
            exact(
                db.execute(
                    """
                SELECT count(*),sum(l_extendedprice) FROM read_parquet(?) WHERE l_partkey=?
            """,
                    [paths or list(ids.values()), trial["key"]],
                ).fetchone(),
                trial,
            )
    require(plans == len(info["trials"]))
    return dict(
        mapped_keys=len(keys),
        pairs=len(data),
        queries=plans,
        lance_map=before,
        lance_map_btree=storage(location),
        zero_pack_bytes=info["index_bytes"],
    )


def changes(out):
    """A separate append-only Lance side table of immutable file memberships.

    No mask rewrite. The external snapshot still has to decide which files
    are live and which aren't covered by the side table yet.
    """
    location = out / "changes.lance"

    def entries(i):
        keys = np.fromfile(WORK / "wide" / f"{i:02}.want", dtype="<i8")
        return pa.table({"l_partkey": keys, "file_id": np.full(len(keys), i, dtype="<i8")})

    def matches(version, key):
        return set(
            version.to_table(columns=["file_id"], filter=f"l_partkey={key}").column(0).to_pylist()
        )

    db = duckdb.connect(config={"threads": 4})

    def recheck(key, ids, expected):
        require(ids)
        files = [str(WORK / "wide" / f"{i:02}.parquet") for i in sorted(ids)]
        count, total = db.execute(
            """
            SELECT count(*),sum(l_extendedprice) FROM read_parquet(?) WHERE l_partkey=?
        """,
            [files, int(key)],
        ).fetchall()[0]
        require(f"{count},{total:.2f}" == expected, "versioned Parquet recheck failed")

    current = lance.write_dataset(pa.concat_tables([entries(i) for i in range(8)]), location)
    current.create_scalar_index("l_partkey", "BTREE")
    pin = current.version
    rows = (WORK / "changes" / "versions.tsv").read_text().splitlines()
    nlag = nold = nafter = 0
    candidates = unpruned = retired = 0
    for i, row in enumerate(rows):
        _, _, key, prev, nxt, old_answer, new_answer = row.split()
        live = set(map(int, nxt.split(",")))
        oldlive = set(map(int, prev.split(",")))
        newly_visible = live - oldlive
        require(newly_visible == {8 + i})
        version = current.version
        before = matches(current, key)
        # Without a live-file check and missing coverage, a nonempty
        # stale mask omits exactly one newly inserted qualifying row.
        require(before & live and not (before & newly_visible))
        # Negative control. Applying only the previous index against live
        # files produces exactly the obsolete answer on these chosen keys.
        require(old_answer != new_answer)
        recheck(key, before & live, old_answer)
        chosen = (before & live) | newly_visible
        recheck(key, chosen, new_answer)
        candidates += len(chosen)
        unpruned += len(live)
        retired += int(bool(before - live))
        nlag += 1
        current = lance.write_dataset(entries(8 + i), location, mode="append")
        recheck(key, matches(current, key) & live, new_answer)
        nafter += 1
        recheck(key, matches(lance.dataset(location, version=version), key) & oldlive, old_answer)
        nold += 1
    require(matches(lance.dataset(location, version=pin), "15") == {0, 4})
    counts = current.stats.index_stats("l_partkey_idx")
    original = storage(location)
    current.optimize.optimize_indices()
    optimized = lance.dataset(location)
    stats = optimized.stats.index_stats("l_partkey_idx")
    require(stats["num_unindexed_rows"] == 0)
    for row in rows:
        _, _, key, _, ids, _, expected = row.split()
        live = set(map(int, ids.split(",")))
        recheck(key, matches(optimized, key) & live, expected)
    db.close()
    return dict(
        commits=len(rows),
        prior_pins=nold,
        lagging_pins=nlag,
        refreshed_pins=nafter,
        stale_negative_controls=nlag,
        queries_with_retired_candidates=retired,
        selected_files=candidates,
        live_files=unpruned,
        rechecked_after_optimization=len(rows),
        indexed_rows=counts["num_indexed_rows"],
        unindexed_rows=counts["num_unindexed_rows"],
        unindexed_after=stats["num_unindexed_rows"],
        storage=original,
        after_maintenance=storage(location),
    )


def main():
    require(lance.__version__ == "15.0.0")
    with TemporaryDirectory(prefix="zd-lance-") as d:
        out = Path(d)
        report = {"pylance": lance.__version__, "pyarrow": pa.__version__, "duckdb": duckdb.__version__}
        report["static"] = static(out)
        print(report["static"], flush=True)
        report["window"] = window(out)
        print(report["window"], flush=True)
        report["changes"] = changes(out)
        print(report["changes"], flush=True)
        (WORK / "lance.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
