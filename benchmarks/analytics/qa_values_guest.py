"""Full native data path, exact operands, NULLs and no result on failure."""

import json
import struct
import subprocess
from datetime import date, timedelta
from time import monotonic

from qa_cases import Q1, Q6
from qa_driver import Budget, run
from qa_index import Catalog
from qa_index_guest import Meter
from qa_native import Stream, bind
from qa_oracle import compare, parse
from qa_wire import END, config, frame, routing, schema, statement


def padding(root):
    """DuckDB can pad IDs and definition levels to a terminal block of 256."""
    header = schema("t", [("k", "int64")], 1)
    plan = subprocess.check_output(
        [root / "qa-bind"], input=statement(header, "select k from t"), timeout=3
    )
    assert routing(plan) == ([1], [])
    dictionary = struct.pack("<qq", 91, -8)
    # Bit width 1, (32 * 8) IDs. The first three are 1,0,1.
    valid = bytes([1, 65, 5]) + bytes(31)
    for ids in [valid, valid[:-1], valid + b"x", bytes([1, 67, 5]) + bytes(32)]:
        columns = [
            (
                1,
                [
                    0,
                    len(dictionary) + len(ids),
                    "",
                    0,
                    0,
                    [[0, 16, 16, 2, 1], [0, len(ids), len(ids), 3, 2]],
                ],
                dictionary + ids,
            )
        ]
        job = subprocess.run(
            [root / "qa-exec"],
            input=plan + config(1) + frame(3, columns) + END,
            capture_output=True,
            check=False,
            timeout=5,
        )
        if ids == valid:
            assert job.returncode == 0 and len(job.stdout) == 3 * 64
            assert [struct.unpack_from("<q", job.stdout, 8 + i * 64)[0] for i in range(3)] == [
                -8,
                91,
                -8,
            ]
        else:
            assert job.returncode == 2 and not job.stdout

    # A padded bit in a definition stream must never create an extra value.
    # Only three rows exist, and exactly two are present.
    valid = bytes([65, 5]) + bytes(30) + b"\xff"
    for levels in [valid, valid[:-1], valid + b"x", bytes([67, 5]) + bytes(32)]:
        raw = struct.pack("<I", len(levels)) + levels + dictionary
        length = len(raw)
        part = [0, length, "", 1, 0, [[0, length, length, 3, 0]]]
        job = subprocess.run(
            [root / "qa-exec"],
            input=plan + config(1) + frame(3, [(1, part, raw)]) + END,
            capture_output=True, check=False, timeout=5,
        )
        if levels == valid:
            assert job.returncode == 0 and len(job.stdout) == 3 * 64
            assert [struct.unpack_from("<qq", job.stdout, i * 64) for i in range(3)] == [
                (1, 91), (0, 0), (1, -8)
            ]
        else:
            assert job.returncode == 2 and not job.stdout


def calendar_cycle(root):
    """Stream all 146,097 days of one full Gregorian era across the Unix epoch."""
    header = schema("t", [("d", "date32[day]")], 1)
    deadline = monotonic() + 25
    plan = bind(root, header, "select d from t", deadline)
    epoch = date(1970, 1, 1)
    first, last = ((date(y, 1, 1) - epoch).days for y in (1600, 2000))
    assert last - first == 146097
    for start in range(first, last, 32768):
        days = range(start, min(last, start + 32768))
        raw = struct.pack(f"<{len(days)}i", *days)
        layout = [0, len(raw), "", 0, 0, [[0, len(raw), len(raw), len(days), 0]]]
        opts = {
            "capacity": 2,
            "scratch": 0,
            "output": 4 << 20,
            "folder": None,
            "deadline": deadline,
        }
        with Stream(root, plan, 1, **opts) as scan:
            scan.send(frame(len(days), [(1, layout, raw)]))
            data = scan.finish()
        with Stream(root, plan, 2, **opts) as merge:
            merge.partial(data)
            result = merge.finish().decode().splitlines()
        for i, value in zip(days, result, strict=True):
            assert value == (epoch + timedelta(days=i)).isoformat(), (i, value)
    print("146097 calendar outputs matched 1600-01-01 through 1999-12-31")


def main(root, folder):
    padding(root)
    calendar_cycle(root)
    home = folder / "objects"
    suites = json.loads((folder / "values.json").read_bytes())
    comparisons = failures = both_spilled = 0
    for suite in suites:
        assert suite["forward"]["identity"]["field"] == 8
        # SUM promotes coefficients to 128 bits. Check the input scale
        # independently of how the result is rendered.
        header = Catalog(Meter(home), suite["forward"]).header
        scale = 2 if suite["little"] else 3
        for sql, expected in [
            (
                Q1,
                [
                    (0, 3),
                    (0, 3),
                    (22, 34),
                    (22, 32 + scale),
                    (22, 32 + 2 * scale),
                    (22, 34 + 2 * scale),
                    (25, 34),
                    (25, 32 + scale),
                    (25, 32 + scale),
                    (21, 0),
                ],
            ),
            (Q6, [(22, 32 + 2 * scale)]),
        ]:
            plan = bind(root, header, sql, monotonic() + 3)
            assert sum(struct.unpack_from("<QQ", plan, 24)) == len(expected)
            assert [
                struct.unpack_from("<Q8xQ", plan, 288 + i * 64) for i in range(len(expected))
            ] == expected

        def trial(case, which, slots=4096, workers=2, full=False, *, pins=suite):
            nonlocal comparisons
            lake = Meter(home)
            out, stats = run(
                root,
                lake,
                pins[which],
                case["sql"],
                Budget(groups=slots, workers=workers),
                no_index=full,
            )
            compare(parse(out, case["types"]), case)
            assert stats["data_bytes"] == sum(hi - lo for _, lo, hi in lake.reads)
            if slots == 4096:
                assert stats["worker_spill"] == stats["merge_spill"] == 0
            comparisons += 1
            return stats

        for case in suite["cases"]:
            try:
                sql = case["sql"]
                stats = trial(case, "forward")
                if sql in (Q1, Q6) or sql.startswith("select l_shipdate,"):
                    assert not stats["pruned"]
                    for workers, slots in [(1, 4096), (3, 2)]:
                        stress = trial(case, "reverse", slots, workers)
                        if sql == Q1 and slots == 2:
                            assert stress["worker_spill"] and stress["merge_spill"]
                            both_spilled += 1
                if sql.startswith("select count(*),count(l_discount)"):
                    discount = trial(case, "decimal")
                    if "null" in sql.lower() and "l_discount in" in sql:
                        assert not discount["pruned"]
                    if (
                        "l_discount = .05" in sql
                        or "l_discount = -." in sql
                        or "in (.0501" in sql
                    ):
                        assert discount["pruned"]
                        trial(case, "decimal", full=True)
                        if ".0501" in sql:
                            assert case["rows"] == [[0, 0, None]]
                    if "l_shipdate = DATE '1969" in sql:
                        assert stats["pruned"]
                        trial(case, "forward", full=True)
                if sql.startswith("select sum(l_extendedprice * (1-l_discount)),max"):
                    assert case["rows"] == [[None, None, None]]
            except Exception:
                print("failed A02", suite["little"], case["sql"], flush=True)
                raise
        for sql in suite["failures"]:
            lake = Meter(home)
            try:
                run(root, lake, suite["forward"], sql)
            except ValueError as exc:
                if "l_shipdate" in sql:
                    assert "unsupported" in str(exc) and not lake.reads, exc
                else:
                    assert "rejected" in str(exc) and lake.reads, exc
                failures += 1
            else:
                raise AssertionError("accepted invalid operation: " + sql)
    assert both_spilled == 2 and failures == 12
    print(
        f"A02 passed {comparisons} comparisons, {failures} matched errors and eight hybrid "
        f"padding checks. Q1 spilled at both stages on both layouts."
    )
