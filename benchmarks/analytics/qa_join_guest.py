"""Differential and rejection tests for the local two-pin analytical join."""

from __future__ import annotations

import json
import struct
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from time import monotonic

from qa_cases import Q12
from qa_driver import Budget
from qa_index_guest import Meter, fail
from qa_join import join
from qa_native import Stream, bind
from qa_oracle import compare, parse
from qa_wire import CONFIRM_BUILD, END, PROBE, config, frame, join_header, routing, schema

ON = " from lineitem join orders on l_orderkey=o_orderkey"
COUNT = "select count(*)" + ON


def protocol(root):
    names = [["pk", "int64"], ["mode", "string"]]
    dims = [["fk", "int64"], ["v", "string"]]
    table = ["p", names]
    other = ["d", dims]
    header = join_header(table, other, 1)
    fail(lambda: join_header(table, table, 1), "different tables")
    fail(lambda: join_header(table, ["d", names], 1), "repeated")
    fail(lambda: join_header(table, other, 3), "different tables")
    deadline = monotonic() + 10
    tail = " from p join d on pk=fk"

    def parse_sql(sql):
        return bind(root, header, sql, deadline)

    plan = parse_sql("select count(*)" + tail)
    assert routing(plan) == ([1, 3], [])
    assert struct.unpack_from("<QII", plan, 8112) == (2, 1, 3)
    wide = ["d", [[f"key{i}", "int64"] for i in range(60)]]
    last = bind(
        root,
        join_header(table, wide, 1),
        "select count(*) from p,d where key59=pk",
        deadline,
    )
    assert routing(last) == ([1, 62], [])
    assert struct.unpack_from("<QII", last, 8112) == (65538, 1, 62)
    wide[1].append(["key60", "int64"])
    extra = bind(root, join_header(table, wide, 1),
                 "select count(*) from p,d where key60=pk", deadline)
    assert routing(extra) == ([1, 63], [])
    expanded = join_header(table, ["d", [[f"k{i}", "int64"] for i in range(511)]], 1)
    assert routing(bind(root, expanded, "select count(*) from p,d where k510=pk", deadline)) == ([1, 513], [])
    for fmt, end in [
        (lambda n: "select sum(" + "+".join(["1"] * n) + ")" + tail, 2048),
    ]:
        full = parse_sql(fmt(end))
        assert full[8112:8128] == plan[8112:8128]
        over = fmt(end + 1)
        assert parse_sql(over)[8112:8128] == plan[8112:8128]
    for length in (5039, 5040, 32768):
        expanded = parse_sql("select count(*)" + tail + " where v='" + "x" * length + "'")
        assert expanded[8112:8128] == plan[8112:8128]
        assert (len(expanded) > 8192) == (length > 5039)

    def plain(i, n, raw):
        size = len(raw)
        return i, [0, size, "", 0, 0, [[0, size, size, n, 0]]], raw

    def column(i, *values):
        n = len(values)
        return frame(n, [plain(i, n, struct.pack(f"<{n}q", *values))])

    def run(query, packet, limit, rc=0):
        res = subprocess.run(
            [root / "qa-exec"],
            input=query + config(1, lookup=limit) + packet,
            capture_output=True,
            check=False,
            timeout=3,
        )
        assert res.returncode == rc, (limit, rc, res.returncode)
        if not rc:
            # A scan with no matches emits no partial. The final aggregate
            # alone is responsible for producing the scalar COUNT of zero.
            with Stream(
                root,
                query,
                2,
                capacity=4096,
                scratch=0,
                output=64,
                folder=None,
                deadline=monotonic() + 3,
            ) as merger:
                merger.partial(res.stdout)
                return int(merger.finish())

    build = column(3, 1, 1, (1 << 20) + 1, -1)
    probe = column(1, 1, (1 << 20) + 1, -1, 9)
    good = build + PROBE + probe + END
    for packet, limit, rc in (
        (good, 4 * 12, 0),
        (good, 4 * 12 - 1, 5),
        (good, 0, 2),
        (good, (64 << 20) + 1, 2),
        (PROBE + END, 1, 0),
        (build + END, 48, 2),
        (PROBE + good, 48, 2),
        (PROBE + PROBE + END, 48, 2),
        (probe + END, 48, 2),
        (PROBE + build + END, 48, 2),
        (good[:-1], 48, 2),
        (good + END, 48, 2),
        (struct.pack("<QQ", 2, 0) + END, 48, 2),
    ):
        count = run(plan, packet, limit, rc)
        if not rc:
            assert count == (4 if packet == good else 0)

    # The high schema slot is a column for one table and metadata for a join.
    single = bind(
        root,
        schema("p", names + wide[1], 1),
        "select count(key60) from p",
        deadline,
    )
    assert routing(single) == ([63], [])
    assert run(single, column(63, 1, 2) + END, 0) == 2
    assert run(last, column(62, 1, 1) + PROBE + column(1, 1) + END, 24) == 2
    assert run(plan, build + PROBE + END, 48) == 0
    assert run(plan, PROBE + probe + END, 48) == 0

    def window(raw, a, b):
        size, rows = struct.unpack_from("<QQ", raw)
        return struct.pack("<QQ", size | (a << 32), rows | (b << 32)) + raw[16:]

    for a, b in ((0, 2), (2, 4), (1, 3)):
        assert run(plan, window(build, a, b) + PROBE + probe + END, 24) == 2
    for a, b in ((2, 2), (3, 2), (0, 5), (1, 0)):
        run(plan, window(build, a, b) + PROBE + END, 48, 2)
    run(plan, build + PROBE + window(probe, 1, 2) + END, 48, 2)
    run(single, window(column(63, 1, 2), 0, 1) + END, 0, 2)
    run(plan, build + PROBE + CONFIRM_BUILD + END, 48, 2)
    run(single, CONFIRM_BUILD + END, 0, 2)

    # Cross the eight-byte copy boundary in both directions, then overwrite
    # the input vectors. A saved text must survive the next frame intact.
    def payload(text):
        data = text.encode()
        return frame(
            1,
            [
                plain(3, 1, struct.pack("<q", -9)),
                plain(4, 1, struct.pack("<I", len(data)) + data),
            ],
        )

    for text in ("", "雪", "1234", "12345", "hello world"):
        match = parse_sql("select count(*)" + tail + " where v='" + text + "'")
        pair = payload(text) + payload("x") + PROBE + column(1, -9, -9) + END
        need = 2 * (12 + 1 + 4) + len(text.encode()) + 1
        assert run(match, pair, need) == 2
        run(match, pair, need - 1, 5)


def reject(root, home, line, orders, budget):
    store = Meter(home)

    def call(sql, *, allocations=budget, **kw):
        return join(root, store, line, orders, sql, allocations, **kw)

    for sql in (
        "select count(*) from orders",
        "select count(*) from lineitem left join orders on o_orderkey=l_orderkey",
        "select count(*) from lineitem, lineitem where o_orderkey=l_orderkey",
        "select count(*) from lineitem, orders where l_orderkey=qty",
        "select count(*) from lineitem, orders where l_orderkey<>o_orderkey",
        "select count(*) from lineitem, orders where l_shipmode=o_orderpriority",
        "select count(*) from lineitem, orders where l_receiptdate=o_date",
        "select count(*) from lineitem, orders where qty=o_price",
        "select count(*) from lineitem, orders where qty=1 and o_orderkey=l_orderkey",
        "select count(*) from orders, lineitem where l_orderkey=o_orderkey or units=1",
        "select count(*) from orders, lineitem where l_orderkey=o_orderkey and qty=1 or units=1",
        COUNT + " and qty=units",
        COUNT + " union all " + COUNT,
    ):
        fail(lambda text=sql: call(text), "unsupported")
    fail(lambda: call(COUNT, lookup_mib=0), "integer")
    fail(lambda: call(COUNT, lookup_mib=65), "integer")
    fail(lambda: call(COUNT, allocations=replace(budget, memory_mib=511)), "reserve")
    fail(lambda: call(COUNT, allocations=replace(budget, index_gets=1)), "index budget")
    fail(
        lambda: join(root, store, line, dict(orders, root=line["root"]), Q12, budget),
        "unrelated pin",
    )
    assert not store.reads
    fail(
        lambda: call(Q12, allocations=replace(budget, data_gets=1)), "data read budget"
    )
    assert len(store.reads) <= 1
    store.fault = True
    fail(lambda: call(COUNT), "column checksum")
    store.fault = False
    _, stats = call(Q12)
    calls = stats["index_gets"]
    fail(
        lambda: call(Q12, allocations=replace(budget, index_gets=calls - 1)),
        "Index transfer",
    )
    data_reads = stats["data_gets"]
    fail(
        lambda: call(Q12, allocations=replace(budget, data_gets=data_reads - 1)),
        "read budget",
    )
    call(Q12, allocations=replace(budget, index_gets=calls, data_gets=data_reads))
    fail(
        lambda: call(
            "select item,count(*)" + ON + " group by 1",
            allocations=replace(budget, groups=2, scratch_mib=0),
        ),
        "capacity",
    )


def cli(root, folder):
    args = [
        sys.executable,
        "-B",
        "-S",
        Path(__file__).with_name("qa_cli.py"),
        "--native-dir",
        root,
        "--pin",
        folder / "lineitem.json",
        "--lookup-pin",
        folder / "orders.json",
        "--stats",
    ]
    local = ["--objects", folder / "objects"]
    for options, sql, success in [
        (local, Q12, True),
        (local, "select * from lineitem", False),
        (local + ["--lookup-mib", "0"], Q12, False),
        (
            local + ["--groups", "2", "--scratch-mib", "0"],
            "select item,count(*)" + ON + " group by 1",
            False,
        ),
        (["--worker-pool", "absent"], Q12, False),
    ]:
        job = subprocess.run(
            [*args, *options, "-q", sql], capture_output=True, timeout=5, check=False
        )
        if success:
            assert (
                job.returncode == 0 and job.stdout == b'"MAIL",5,11\n"SHIP",7,17\n'
            ), job.stderr
            assert json.loads(job.stderr)["lookup_capacity"] == 64 << 20
        else:
            assert job.returncode == 2 and not job.stdout


def main(root, folder):
    home = folder / "objects"
    cases = json.loads((folder / "joins.json").read_bytes())
    line, orders = cases["lineitem"], cases["orders"]
    budget = Budget(workers=1, memory_mib=512, scratch_mib=16)
    protocol(root)
    windows(root, folder, budget)
    reject(root, home, line, orders, budget)
    cli(root, folder)
    matches = pruned = 0

    def trial(case, *, reverse=False, slots=4096, full=False):
        nonlocal matches
        store = Meter(home)
        a, b = (orders, line) if reverse else (line, orders)
        raw, stats = join(
            root, store, a, b, case["sql"], replace(budget, groups=slots), no_index=full
        )
        compare(parse(raw, case["types"]), case)
        assert len(store.reads) == stats["data_gets"]
        assert sum(hi - lo for _, lo, hi in store.reads) == stats["data_bytes"]
        assert stats["build"]["rows"] == (105 if reverse else 54)
        assert stats["build"]["groups"] == (21 if reverse else 12)
        assert stats["reservation"]["lanes"] == 1
        if full:
            assert not stats["pruned"]
        matches += 1
        return stats

    for i, case in enumerate(cases["cases"]):
        try:
            stats = trial(case)
            if i < 21:
                trial(case, reverse=True)
            if case["sql"].startswith("select o_orderpriority,l_shipmode,count(*)"):
                assert any(row[0] and len(row[0].encode()) > 8 for row in case["rows"])
                for reverse in (False, True):
                    narrow = trial(case, slots=8, reverse=reverse)
                    assert narrow["worker_spill"] and narrow["merge_spill"]
            if stats["pruned"]:
                bypass = trial(case, full=True)
                assert stats["data_bytes"] <= bypass["data_bytes"]
                pruned += int(stats["data_bytes"] < bypass["data_bytes"])
            if case["sql"] == Q12:
                assert stats["pruned"] and stats["probe"]["columns"] == [1, 2, 4, 5, 6]
                assert stats["build"]["columns"] == [1, 2]
                # Three all-NULL groups and one mandatory group overlapping MAIL.
                assert stats["probe"]["forced_groups"] == 4
                assert case["rows"] == [["MAIL", 5, 11], ["SHIP", 7, 17]]
            if i == 2:
                assert stats["build"]["columns"] == stats["probe"]["columns"] == [1]
                assert case["rows"] == [[404]]
            if case["sql"].startswith("select l_orderkey,count"):
                tiny = trial(case, slots=2)
                assert tiny["worker_spill"] > 0 and tiny["merge_spill"] > 0
        except Exception:
            print("Failed join", i, case["sql"])
            raise
    assert pruned >= 6
    print(
        f"{matches} local join answers against DuckDB, {pruned} read fewer bytes with postings"
    )


def windows(root, folder, budget):
    tickets = json.loads((folder / "pins.json").read_bytes())
    sql = "select id,count(label) from sales join d on id=fk group by 1 order by 1"
    lake = Meter(folder / "objects")

    def query(probe="some_empty", allocations=budget, **options):
        return join(root, lake, tickets[probe], tickets["oversize"], sql, allocations, **options)

    data, stats = query()
    assert data == b"1,65536\n2,16384\n", data
    assert stats["lookup_retries"] == 1 and stats["lookup_passes"] == 2
    assert stats["data_gets"] == len(lake.reads) == 5
    assert stats["probe"]["data_gets"] == 2 and stats["build"]["data_gets"] == 3
    assert stats["data_bytes"] == sum(b - a for _, a, b in lake.reads)
    assert stats["build"]["rows"] == 65537
    lake.reads.clear()
    fail(lambda: query(lookup_mib=64), "lookup payload")
    assert len(lake.reads) == 1
    lake.reads.clear()
    fail(lambda: query(allocations=replace(budget, data_gets=4)), "read budget")
    assert len(lake.reads) == 4
    assert query("empty")[0] == b""
    print("A09 confirmed build windows, no probe on failed build, shared retry budget")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
