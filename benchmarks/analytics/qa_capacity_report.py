"""Build the capacity tab from archived local correctness comparisons."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "benchmarks/results/analytics/boundaries"
PLAN = ROOT / "ROADMAP.json"
REGISTER = ROOT / "benchmarks/analytics/CAPACITY.md"


def source_digest():
    """Pin the benchmark recipe and both native and Python reader paths."""
    inputs = sorted((ROOT / "engine/sql/analytics").glob("*.hex"))
    inputs += [ROOT / "engine/sql/analytics/executor-source.sh", ROOT / "benchmarks/remote_stream/r2_pages.py"]
    inputs += [ROOT / "benchmarks/analytics" / f"qa_{name}.py" for name in (
        "boundaries", "batches", "codes", "driver", "index", "join", "layout", "native",
        "oracle", "publish", "wire", "worker")]
    h = hashlib.sha256()
    for path in inputs:
        h.update(path.relative_to(ROOT).as_posix().encode() + b"\0")
        h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()

FAMILIES = {
    "rank": ("A06", "Global top one and every group", "43,689–43,691 keys in 1, 16 or 17 row groups"),
    "reply": ("A06", "Projected rows", "65,535–65,537 rows across a 4 MiB reply"),
    "grants": ("A06", "Disjoint data ranges", "1,023–1,025 selected chunks with an unused column between each pair"),
    "runs": ("A16", "Sorted runs", "255, 256, 257 and 32,769 runs with two in-memory groups"),
    "csv": ("A16", "Final CSV size", "8 MiB ±1 byte, validated before delivery"),
    "groups": ("S06", "Row groups per file", "15–17, 63–65 and 129 groups, aggregate and last-key lookup"),
    "pages": ("S06", "Pages in one column chunk", "511–513, 16,383–16,385 and 20,480 tiny pages"),
    "footer": ("S06", "Footer including trailer", "65,534–65,536 bytes"),
    "file": ("S06", "Physical file size", "98,000,000 bytes ±1 and 512 MB, indexed and unfiltered"),
    "encoded": ("S06", "Encoded group", "8 MiB ±1 byte, aggregate and prefix filter"),
    "rows": ("S06", "Rows in a group", "1,048,576 rows ±1, with and without an index predicate"),
    "vectors": ("S06", "Decoded memory", "63 and 72 MiB of vectors and over 4 GiB of logical repeated text"),
    "fields": ("A15", "Physical columns", "62–8,192 columns, first and last field"),
    "last": ("A15", "High column ordinals", "A filter on field 100 and arithmetic across fields 63 and 64"),
    "double": ("A15", "DOUBLE", "Unused column and COUNT of a floating-point field"),
    "bool": ("A15", "Boolean", "Unused column and COUNT of a Boolean field"),
    "validity": ("A15", "Presence and null checks", "Boolean, FLOAT, DOUBLE and binary, plain and dictionary pages"),
    "active": ("A15", "Arithmetic and truth values", "Sum a DOUBLE, filter a Boolean by its value"),
    "text": ("A14", "Text keys", "55–65,538 bytes, hash collisions, prefixes, CSV quoting and compound ordering"),
    "in": ("A18", "IN list", "15–8,193 alternatives, including IN and NOT IN with NULL"),
    "filters": ("A18", "Predicate leaves", "15–4,097 conditions and nested AND, OR, NOT and CASE"),
    "keys": ("A18", "Grouping columns", "3–255 keys with COUNT, including a ranked merge after spill"),
    "measures": ("A18", "Aggregate measures", "7–257 sums in a single result"),
    "project": ("A18", "Projected values", "7–257 expressions, including 256 nullable Zstandard text columns"),
    "spill": ("A16", "Local sorted runs", "48 and 64 MiB crossings, including 255 keys and over 256 runs"),
    "passes": ("A16", "Extra merge passes", "8,388,609 rows cycling through 131 keys, 128 and 256 resident groups"),
    "lookup": ("A09", "Join lookup payload", "64 MiB ±1 byte and 128 MiB +1 with duplicates and null keys"),
    "arena": ("A14", "Distinct long labels", "31 MiB ±1 byte including 16 bytes per unique label"),
    "dictionary": ("A14", "Dictionary saturation", "32,767–32,769 short labels with reversed dictionaries"),
    "postings": ("S06", "Index occupancy", "131,071–131,073 distinct keys, a 12 MiB posting column ±1 byte and absent keys"),
    "shape": ("A09", "Join shape", "Identical inputs for inner and left equality joins, including duplicates and null keys"),
    "scratch": ("S06", "Index build scratch", "Same 131,073 keys. ZeroDuck publisher confined to 1 MiB of local scratch"),
    "empty": ("S06", "Empty and all-null inputs", "Rows, grouped results, scalar aggregates and index misses"),
    "top": ("A10", "Ranked results", "4,095–65,537 winners in order, full sorting and a billion-row limit on three rows"),
    "sql": ("A18", "SQL statement length", "16,383–65,537 UTF-8 bytes including spaces"),
    "scalar": ("A18", "Scalar program", "One string at 5,038–49,153 bytes and 2,047–2,049 balanced terms"),
    "depth": ("A18", "Expression nesting", "15–1,025 levels, including CASE and up to 1,024 pending operations"),
    "use": ("A15", "Simultaneous inputs", "62–513 fields in the same expression or filter"),
    "wjoin": ("A09", "Wide join", "62–513 fields across two tables, duplicate keys, unused fields, long labels"),
    "writer": ("S06", "Writer encodings", "Checksummed Zstandard, Data Page V2, three delta encodings, GZIP, Brotli and LZ4"),
    "type": ("A15", "Additional physical types", "Unused or counted integers, time, timestamp, fixed binary and DECIMAL(30,2)"),
    "name": ("A15", "Column names", "54–59,000 bytes, former 120 KiB packet ±1, case folding, quoting and UTF-8"),
    "cli": ("A18", "Repeated sums and IN lists", "31–33 measures and 15–17 IN options across three ZeroDuck entry points"),
    "card": ("A16", "Integer group table", "131,071–131,073 keys including a complete result without LIMIT"),
    "many": ("S06", "Many chunks", "63–1,025 row groups, sum all rows and use the final index key"),
    "token": ("A18", "Long predicate chains", "Across the old 8,191-token boundary of the argument reader"),
    "winners": ("A10", "Single-key LIMIT", "Request 131,071–131,073 winners from just three distinct keys"),
    "pair": ("A10", "Composite LIMIT", "Rank 63–65 distinct pairs with unique counts and a text predicate"),
    "bytekey": ("A14", "Grouped text", "56 bytes to 1 MiB plus one byte, including duplicate labels"),
    "dimension": ("A09", "Dimension keys and rows", "131,072 distinct keys and 1,048,576 selected rows, each ±1"),
    "cell": ("S06", "Single large value", "12 MiB ±1 byte, a verified binary presence record, and large strings alone and together"),
    "window": ("S06", "Shared scan memory", "Two uncompressed strings at the last aligned frame size ±1 byte, with and without the second field"),
    "nested": ("A15", "Nested values", "Counts and outer null tests on LIST and STRUCT, child access and list subscripts"),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def statement_id(row):
    return row.get("sql_sha", hashlib.sha256(row["sql"].encode()).hexdigest())


def fingerprint(run):
    """Tie cases to the full statement, input bytes, answer, order and budget.

    Sort by case identity to make a change in execution order harmless.
    A fixture or reference change needs a deliberate review.
    """
    cases = []
    for row in run["cases"]:
        signature = {k: row.get(k) for k in (
            "name", "sql", "sql_bytes", "sql_sha", "file_sha", "bytes", "lookup_sha",
            "lookup_bytes", "ordered", "scratch_mib")}
        signature["reference"] = row.get("oracle", row["duckdb"])
        cases.append(signature)
    cases.sort(key=lambda c: (c["name"], c["sql_sha"]))
    body = json.dumps(cases, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(body).hexdigest()


def image_digest():
    tree = ast.parse((ROOT / "benchmarks/analytics/qa_native.py").read_text())
    pins, = (ast.literal_eval(a.value) for a in tree.body if isinstance(a, ast.Assign)
             and isinstance(a.targets[0], ast.Name) and a.targets[0].id == "IMAGES")
    return hashlib.sha256("".join(pins.values()).encode()).hexdigest()


def inventory():
    """Use the reviewed Markdown table as the one source for the UI."""
    rows = []
    mentioned = set()
    actions = {"Stream", "Spill", "Replay", "Rewrite", "Scan", "Budget", "Stop", "Feature"}
    header = "## Boundary inventory\n"
    raw = REGISTER.read_text()
    require(raw.count(header) == 1, "missing inventory")
    for line in raw.split(header)[1].splitlines():
        if not line.startswith("| ") or line.startswith("| Task |"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        require(len(cells) == 7 and all(cells), "malformed register entry")
        item, reader, boundary, action, detail, coverage, source = cells
        require(action in actions, "unknown fallback")
        match = re.fullmatch(r"\[[^\]]+\]\(([^)]+)\)", source)
        require(match, "missing guard source")
        path = (REGISTER.parent / match[1]).resolve()
        require(path.is_relative_to(ROOT) and path.is_file(), f"missing source {source}")
        if coverage not in ("Review", "Guard", "files", "paths", "spill"):
            families = set(coverage.split(","))
            require(families <= FAMILIES.keys(), f"unmatched evidence for {boundary}")
            mentioned.update(families)
        rows.append(dict(id=item, reader=reader, boundary=boundary, action=action, detail=detail,
                         coverage=coverage, source=path.relative_to(ROOT).as_posix()))
    require(len({(r["reader"], r["boundary"]) for r in rows}) == len(rows), "duplicate guard")
    require(mentioned == FAMILIES.keys(), f"unmapped families {FAMILIES.keys() - mentioned}")
    return rows


def outcomes(run, *, historical=False):
    result = {}
    for case in run["cases"]:
        key = case["name"], statement_id(case)
        require(key not in result, "duplicate boundary check")
        oracle = case.get("oracle", case["duckdb"])
        if "oracle" in case:
            require("expression depth" in case["duckdb"].get("error", "").lower()
                    and case["retry"] == "DuckDB with max_expression_depth=16384",
                    "unidentified reference rerun")
        require(oracle["rows"] >= 0 and len(oracle["sha"]) == 64, "missing reference")
        require(len(case["file_sha"]) == 64 and case["bytes"] > 0, "missing physical input")
        if "source" in run:
            require((case["scratch_mib"] == (3074 if key[0].startswith("passes-") else 160)),
                    "scratch policy")
            require(len(key[1]) == 64, "missing statement")
            require(case["ordered"] == ("order_sha" in oracle), "order coverage")
            if case["sql_bytes"] <= 2048:
                require(case["sql_bytes"] == len(case["sql"].encode()) and
                        key[1] == hashlib.sha256(case["sql"].encode()).hexdigest(), "statement hash")
        engines = ["duckdb", "iceblood", "zeroduck"]
        if case["name"].split("-")[0] in ("cli", "card", "many", "token", "bytekey", "dimension", "winners", "pair"):
            engines.extend(("cli", "file_list"))
        for engine in engines:
            other = case[engine]
            if other.get("error"):
                require(set(other) <= {"error", "stage"}, "error with an answer")
            else:
                require("error" not in other, "empty error")
                require(all(other.get(k) == v for k, v in oracle.items()),
                        f"answer mismatch in {engine} on {key}")
                if engine == "zeroduck" and "source" in run and not historical:
                    verify_resources(case)
        result[key] = case
    return result


def verify_resources(case):
    item = case["zeroduck"]
    name = case["name"]
    peak, frames, size = (item[k] for k in ("peak_frame", "partial_frames", "partial_bytes"))
    require(0 <= peak <= 65536 and 0 <= frames and peak <= size <= peak * frames
            and bool(frames) == bool(peak), "incorrect partial byte counts")
    limit = (case["scratch_mib"] // 2) << 20
    tasks = item["tasks"] if "tasks" in item else item["lookup_passes"]
    require(0 <= item["worker_label_spill"] <= item["worker_spill"] <= limit * tasks
            and 0 <= item["merge_label_spill"] + item["rank_spill"] <= item["merge_spill"]
            and item["merge_spill"] + item["output_spill"] <= limit, "scratch reservation")
    require(item["output_spill"] == max(0, item["output_bytes"] - (8 << 20)),
            "staged output size")
    if name == "rank-43691-1":
        require((peak, frames, size) == (65472, 65, 4194336), "lost A06 crossing")
    if name.startswith("passes-"):
        slots = int(name.rsplit("-", 1)[-1])
        require((item["group_slots"], item["data_bytes"], item["rows"], item["worker_spill"]) ==
                (slots, 572243, 131, 1610612928 if slots == 128 else 0), "unexpected run evidence")
    if name.startswith("lookup-"):
        expected = (int(name.split("-")[1]) - 1) // (64 << 20)
        require(item["lookup_retries"] == expected and item["lookup_passes"] == 1 + expected,
                "incorrect lookup replay")
    if name == "scratch-postings":
        require(item["index_fallback"] == "publisher scratch exhausted" and item["forced_groups"]
                and item["data_bytes"] > 0, "uncovered scratch fallback")
    if name == "cell-range-12582912" and "COUNT(s)" in case["sql"]:
        require(item["data_gets"] == 2 and item["data_bytes"] == (12 << 20), "missing second range")
    if name == "cell-range-12582913" and "COUNT(s)" in case["sql"]:
        require(item["data_gets"] == 2 and item["data_bytes"] == 62
                and item["read_layout"]["presence_bytes"] == 29, "missing presence fallback")
    if name.startswith("grants-"):
        require(item["data_gets"] == int(name.split("-")[1]), "incorrect range count")
    if name.startswith("writer-checked"):
        require(item["read_layout"].get("rewritten_groups") == 1, "missing checksum rewrite")
    if name == "cell-wide-text" and case["sql"] != "SELECT SUM(id) FROM t":
        require(item["read_layout"]["range_hashes"] == item["data_gets"] == 2
                and item["data_bytes"] == 13981052, "large range count")
    if name.startswith("window-"):
        require(item["data_gets"] == (10 if "tail" in case["sql"] else 5)
                and item["worker_spill"] == 0, "wrong single-row grants")
    if name.startswith("postings-wide-") and "missing" in case["sql"]:
        require(item["forced_groups"] == item["data_gets"] == item["data_bytes"] == 0
                and item["index_gets"] == 1 and item["index_bytes"] <= 449,
                "oversized posting lost pruning")


EXPECTED_INPUTS = "bf2fc3c801f1f48c867979abcdc653defb81f4957151f9ff4b2b58a7b65e6a07"
EXPECTED_REFUSALS = "45d4e3d0b19dc0dc7ddf657025e3f3ab8c12a8e6f2d430ab3ef080faf5fe4ce3"
FEATURE_GAPS = {"active-double", "active-bool", "nested-child", "nested-element", "shape-left"}


def refusals(run):
    # Record *which* query and reason, including the two older entry points.
    failed = sorted((x["name"], x["sql_sha"], engine, x[engine]) for x in run["cases"]
                    for engine in ("zeroduck", "cli", "file_list", "duckdb", "iceblood")
                    if x.get(engine, {}).get("error"))
    return hashlib.sha256(json.dumps(failed, sort_keys=True).encode()).hexdigest()


def summary(before, current):
    require(current["source"] == source_digest(), "rerun the matrix after changing the reader or fixtures")
    require(current["image"] == image_digest() and current["other_images"] == {
        "zeroduck": "b2da5f8c38758ee228bc7b39def54b927c0379f5113c1242af385a99fd23241f",
        "zeroduck-stream-wide": "216f012ad420795d37cfd654fb8b0d7436fea167501503b056b9068bc16ed7a2",
    }, "different ZeroDuck image")
    require(current["policy"] == dict(workers=1, zeroduck_mib=512, duckdb_mib=512, iceblood_mb=512,
                                       iceblood_scratch="no CLI quota", timing=False), "different resource policy")
    require(current["iceblood"] == "iceblood 0.5.0-dev0 (unknown commit)", "unknown engine label")
    old, new = outcomes(before), outcomes(current)
    require(fingerprint(current) == EXPECTED_INPUTS, "changed capacity tests or reference outputs")
    require(refusals(current) == EXPECTED_REFUSALS, "review changed refusals")
    for engine in ("iceblood_sha", "duckdb", "pyarrow", "host"):
        require(before[engine] == current[engine], "different environment")
    require(len(old) == 58 and old.keys() <= new.keys(), "missing original capacity check")
    for key, original in old.items():
        repeat = new[key]
        require(all(original[k] == repeat[k] for k in ("file_sha", "bytes"))
                and all(original[engine][k] == repeat[engine][k]
                        for engine in ("duckdb", "iceblood") for k in ("sha", "rows")),
                "changed baseline file or reference")
        require("error" in original["zeroduck"] or "error" not in repeat["zeroduck"],
                "new failure in an original passing query")

    def passed(rows, engine="zeroduck"):
        return sum("error" not in row[engine] for row in rows)

    families, side = [], []
    for prefix, (item, name, detail) in FAMILIES.items():
        rows = [r for (label, _), r in new.items() if label.split("-")[0] == prefix]
        require(rows, f"untested family {prefix}")
        errors = {}
        for engine in ("zeroduck", "duckdb", "iceblood"):
            stops = Counter(r["name"] for r in rows if "error" in r[engine])
            if stops:
                errors[engine] = dict(stops)
        if "cli" in rows[0]:
            side.append(dict(key=prefix, name=name, total=len(rows), cli=passed(rows, "cli"),
                             file_list=passed(rows, "file_list"), zero=passed(rows),
                             duck=passed(rows, "duckdb"), ice=passed(rows, "iceblood"),
                             unsupported=all(r["file_list"].get("error", "").startswith("unsupported:")
                                             for r in rows)))
        families.append(dict(key=prefix, id=item, name=name, detail=detail, total=len(rows),
                             zero=passed(rows), duck=passed(rows, "duckdb"), ice=passed(rows, "iceblood"),
                             rejections=errors))
    require(sum(x["total"] for x in families) == len(new), "untracked boundary check")
    feature = sum("error" in row["zeroduck"] and row["name"] in FEATURE_GAPS for row in new.values())
    staged = [row["zeroduck"] for row in new.values() if row["name"].startswith("passes-")]
    edge = (73 << 20) - 32
    frames = []
    for length, pair in ((edge + 1, False), (edge, True), (edge + 1, True)):
        row, = [r for r in new.values() if r["name"] == f"window-{length}"
                and ("tail" in r["sql"]) == pair]
        item = row["zeroduck"]
        require(all("error" not in row[e] for e in ("duckdb", "iceblood")), "window reference")
        # The first field contains half the bytes remaining after two
        # 50-byte headers. Each active field then needs nine vector bytes.
        body = length if pair else (length - 100) // 2 + 50
        need = ((body + 15) & ~15) + (18 if pair else 9)
        require((need > 73 << 20) == ("error" in item), "window refusal")
        frames.append(dict(input=body, need=need, reads=item.get("data_gets"),
                           size=item.get("data_bytes"), file=row["bytes"]))
    return dict(base=len(old), prior=passed(old.values()), repeat=passed(new[k] for k in old), frames=frames,
                reruns=sum("retry" in row for row in new.values()),
                ordered=sum(row["ordered"] for row in new.values()), feature=feature,
                capacity=len(new) - passed(new.values()) - feature,
                total=len(new), zero=passed(new.values()), ice=passed(new.values(), "iceblood"),
                duck=passed(new.values(), "duckdb"), groups=families, readers=side, register=inventory(),
                passes=[{k: x[k] for k in ("rows", "group_slots", "worker_spill", "data_bytes")}
                        for x in sorted(staged, key=lambda x: x["group_slots"])])


def file_counts(current):
    """The three file-list sizes are additional cases, outside the main matrix."""
    raw = (RESULTS / "files.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() ==
            "c7114b4ea5b868cbd639f753eec177d867d3d99315589f029195711f9f2a47bd",
            "unexpected file-count receipt")
    run = json.loads(raw)
    require(run["recipe"] == hashlib.sha256(REGISTER.with_name("qa_fan_in.py").read_bytes()).hexdigest(),
            "rerun the file-count checks after changing the fixture")
    require(all(run[k] == current[k] for k in ("source", "image", "other_images", "policy", "duckdb",
                                               "iceblood_sha", "pyarrow", "host")), "different file-count setup")
    require([r["n"] for r in run["cases"]] == [65534, 65535, 65536], "file-count coverage")
    rows = []
    for r in run["cases"]:
        n = r["n"]
        require(all(r[k]["sum"] == 14 for k in ("file_list", "zeroduck", "duckdb", "iceblood")),
                "last two matching files were not both counted")
        expected = {"sum": 14} if n <= 65535 else {"error": "reader declined (status 2)"}
        require(r["cli"] == expected, "unexpected file argument behavior")
        indexed = r["zeroduck"]
        require(indexed["groups"] == indexed["data_gets"] == 2 and indexed["data_bytes"] == 58
                and indexed["index_gets"] == 6, "file count lost selective reads")
        rows.append(dict(n=n, cli="sum" in r["cli"], file_list=True, zero=True, duck=True, ice=True,
                         index_bytes=indexed["index_bytes"], data_bytes=indexed["data_bytes"]))
    paths = []
    require([r["size"] for r in run["paths"]] == [1023, 1024, 1025, 4094, 4095, 4096],
            "path length coverage")
    for r in run["paths"]:
        ok = r["linux_open"]
        host = r["host_open"]
        require(ok == (r["size"] < 4096) and host == (r["size"] < 1024), "changed OS control")
        for k in ("cli", "file_list", "duckdb", "iceblood"):
            opened = ok if k in ("cli", "file_list") else host
            require(r[k] == {"sum": 14} if opened else set(r[k]) == {"error"}, "path control mismatch")
        paths.append(dict(size=r["size"], linux=ok, mac=host))
    return rows, paths


def evidence():
    require(hashlib.sha256((RESULTS / "before.json").read_bytes()).hexdigest() ==
            "73a44f4e64689d16b462bdb5235553cf4b3ff62791e5bed94d57acc253fb16a7",
            "unexpected baseline replacement")
    before, current = (json.loads((RESULTS / (version + ".json")).read_bytes())
                       for version in ("before", "current"))
    latest = outcomes(current)
    # Extra reproductions captured after the original baseline. They use
    # the exact same input and SQL as the new rows and are never rescored.
    for filename, stamp, errors in (
        ("codec-before.json", "dbc099a3b1a244434d934190f8add54be12cf11209700ee5c88f5f1ff0a8c4cf", 1),
        ("large-row-before.json", "b3e4e308ac013cae2a43eb4c590e3c483130b72fef2efbbe860f49444394c86d", 3),
        ("posting-before.json", "8346396109da3133f187cc31b8ab9177db664cfb6ce66564efd4dccc2ecd2580", 0),
    ):
        raw = (RESULTS / filename).read_bytes()
        require(hashlib.sha256(raw).hexdigest() == stamp, "changed reproduction")
        run = json.loads(raw)
        require(all(run[k] == current[k] for k in ("policy", "duckdb", "iceblood_sha", "pyarrow", "host")),
                "changed reproduction environment")
        failures = 0
        for key, original in outcomes(run, historical=True).items():
            now = latest[key]
            require(all(now[k] == original[k] for k in ("file_sha", "bytes", "duckdb", "iceblood"))
                    and "error" not in now["zeroduck"], "changed reproduction case")
            failures += "error" in original["zeroduck"]
            if original["name"] == "postings-wide-12582913" and "missing" in original["sql"]:
                old = original["zeroduck"]
                require(old["forced_groups"] == 1 and old["data_gets"] == 3 and
                        old["data_bytes"] == 12582946, "lost old posting scan")
        require(failures == errors, "lost original refusals")
    files, paths = file_counts(current)
    return dict(summary(before, current), files=files, paths=paths)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update", action="store_true")
    data = evidence()
    plan = PLAN.read_text()
    if parser.parse_args().update:
        marker = '  "poolCoverage":'
        if '  "boundaries":' in plan:
            plan = plan[:plan.index('  "boundaries":')] + plan[plan.index(marker):]
        block = json.dumps(data, ensure_ascii=False, indent=2).replace("\n", "\n  ")
        PLAN.write_text(plan.replace(marker, '  "boundaries": ' + block + ',\n' + marker))
    require(data == json.loads(PLAN.read_text())["boundaries"], "stale capacity dashboard")
    print(f'{data["prior"]} → {data["repeat"]} / {data["base"]} original. '
          f'ZeroDuck {data["zero"]}, DuckDB {data["duck"]}, Iceblood {data["ice"]} / {data["total"]}.')
