"""Pinned local queries and mandatory fallback, using the real worker path."""

from __future__ import annotations

import json
import socket
import sys
import tempfile
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from threading import Event, Lock
from time import monotonic

from qa_driver import Budget, Cancellation, run
from qa_index import Catalog, Selector, spans
from qa_native import Stream, bind
from qa_oracle import compare, parse
from qa_wire import schema
from r2_pages import MAGIC, Directory, Local, encode, store_page


class Meter(Local):
    def __init__(self, path, *, fault=False):
        super().__init__(path)
        self.fault = fault
        self.reads = []
        self.lock = Lock()

    def span(self, obj, lo, hi, kind):
        result = super().span(obj, lo, hi, kind)
        if kind == "data":
            with self.lock:
                self.reads.append((obj, lo, hi))
            if self.fault is True or self.fault == len(self.reads):
                return result[:-1] + bytes([result[-1] ^ 1])
        return result


def fail(function, contains):
    try:
        function()
    except ValueError as exc:
        assert contains in str(exc), exc
        return
    raise AssertionError("expected rejection")


def catalog_checks(lake, pin):
    # Sharing the page traversal code must not let a renamed ZDR1 ticket
    # pass for ZQA1 or allow a schema to drift beneath a trusted pin.
    original = Catalog(lake, pin, cache=0)
    assert original.gets == 1 and not original.cache
    legacy = dict(pin, format=MAGIC)
    fail(lambda: Catalog(lake, legacy), "wrong ticket")
    fail(lambda: Directory(lake, legacy), "unrelated pin")
    fail(lambda: Catalog(lake, pin, get_limit=0), "integer")
    fail(lambda: Catalog(lake, pin, byte_limit=1), "Index transfer")
    fail(lambda: Catalog(lake, pin, cache=33), "integer")
    for change, reason in [
        (lambda root: root.update(format=MAGIC), "unrelated pin"),
        (lambda root: root.update(templates=root["inventory"]), "inventory"),
        (lambda root: root["meta"].update(postings=0), "coverage counters"),
        (lambda root: root["meta"].update(groups=0), "integer"),
        (
            lambda root: root["meta"]["identity"].update(field=original.field % 63 + 1),
            "unrelated pin",
        ),
        (
            lambda root: root["meta"]["schema"][1][0].__setitem__(0, "other_name"),
            "inventory",
        ),
        (lambda root: root.update(hits=None, scan=None), "missing coverage"),
        (lambda root: root["inventory"].__setitem__(1, 99), "sparse inventory"),
        (
            lambda root: root["meta"].update(files=root["meta"]["files"] + 1),
            "incomplete file root",
        ),
    ]:
        changed = deepcopy(original.root)
        change(changed)
        with tempfile.TemporaryDirectory() as folder:
            altered_store = Meter(folder)
            altered = dict(pin, root=store_page(altered_store, encode(changed)))
            fail(lambda store=altered_store, p=altered: Catalog(store, p), reason)
            assert not altered_store.reads
    assert not lake.reads


def cancellation(root, header):
    flag = Cancellation()
    client, peer = socket.socketpair()
    with client, peer:
        peer.settimeout(1)
        flag.attach(client)
        flag.set()
        assert flag.is_set() and peer.recv(1) == b""
        flag.detach(client)
        fail(lambda: flag.attach(client), "cancelled")

    stop = Event()
    deadline = monotonic() + 5
    plan = bind(root, header, "select count(*) from sales", deadline)
    with tempfile.TemporaryDirectory() as work:
        with Stream(
            root,
            plan,
            1,
            capacity=64,
            scratch=1048576,
            output=1048576,
            folder=work,
            deadline=deadline,
            cancelled=stop.is_set,
        ) as job:
            stop.set()
            assert job.process.wait(timeout=2) != 0
            fail(job._check, "cancelled")
        assert not list(Path(work).iterdir())


def boundaries(root, home, bundle):
    def read(name, sql, **options):
        return run(root, Meter(home), bundle[name], sql, Budget(workers=1, **options))

    data, info = read("checked_frame", "select sum(signal) from sales")
    assert data == f"{sum(i % 19 for i in range(128))}\n".encode()
    assert info["read_layout"]["rewritten_groups"] == 1
    data, info = read("empty", "select count(*),sum(id) from sales")
    assert data == b"0,\n" and info["tasks"] == info["data_gets"] == 0
    assert read("some_empty", "select sum(id) from sales where id=2")[0] == b"2\n"
    data, info = read("windowed", "select count(*) from sales where s='Aa'")
    assert data == b"128\n" and info["hit_groups"] == 64 and not info["forced_groups"]
    data, info = read("windowed", "select count(*) from sales where s='missing'")
    assert data == b"0\n" and info["data_gets"] == 0
    data, info = read("exhausted", "select sum(id),count(*) from sales where id in (1,-1,131072)")
    assert data == b"131073,4\n" and info["forced_groups"] == info["groups"] == 2
    assert not info["pruned"] and info["index_fallback"] == "publisher scratch exhausted"
    sql = "select sum(c5) from sales where c2047=2048"
    data, info = read("paged", sql)
    assert data == b"6\n" and info["columns"] == [6, 2048]
    fail(lambda: read("paged", sql, index_gets=info["index_gets"]-1), "Index transfer")
    catalog = Catalog(Meter(home), bundle["paged"])
    fail(lambda: catalog.validate_pages({"count": 2048, "pages": []}), "incomplete column")
    pages = catalog.definition[1]["pages"]
    pages[0], pages[1] = pages[1], pages[0]
    fail(lambda: catalog.project(root, sql, monotonic() + 5), "wrong physical schema pages")
    sql = f'select sum("z{58:04999}") from sales where id=2'
    data, info = read("long_names", sql)
    assert data == b"59\n" and info["columns"] == [59, 60]
    catalog = Catalog(Meter(home), bundle["long_names"])
    descriptor = catalog.definition[1]
    assert 1 <= descriptor["step"] < 60
    fail(lambda: catalog.validate_pages(dict(descriptor, step=1)), "incomplete column")
    sql = "select sum(tail) from sales where id=3"
    assert read("nested", sql)[0] == b"9\n"
    lake = Meter(home)
    data, info = run(root, lake, bundle["nested"], "select count(opaque) from sales")
    assert data == b"2\n" and info["data_gets"] == 1 and info["data_bytes"] <= 100
    assert read("nested", "select sum(id) from sales where opaque is null")[0] == b"2\n"
    assert read("nested", "select sum(id) from sales where opaque is not null")[0] == b"4\n"
    fail(lambda: run(root, Meter(home, fault=1), bundle["nested"], "select count(opaque) from sales"),
         "presence checksum")
    catalog = Catalog(lake, bundle["nested"])
    obj, tail, groups = catalog.file(0)
    part = groups[0][1][0]
    task = [0, obj.ref(), tail, [3], [[0, [part]]]]
    assert len(spans(task, [1], catalog.definition[1])) == 1
    fail(lambda: spans(task, [2], catalog.definition[1]), "presence not allowed")
    task[4][0][1][0] = part[:6]
    fail(lambda: spans(task, [1], catalog.definition[1]), "missing presence")
    task[4][0][1][0] = [*part[:6], obj.ref()]
    fail(lambda: spans(task, [1], catalog.definition[1]), "invalid presence")
    lake = Meter(home)
    fail(lambda: run(root, lake, bundle["nested"], "select opaque from sales"), "unsupported")
    assert not lake.reads
    sql = "select sum(id),count(s) from sales"
    lake = Meter(home)
    data, info = run(root, lake, bundle["large_cell"], sql, Budget(workers=1))
    assert data == b"3,1\n" and info["data_gets"] == 2
    assert lake.reads[0][2] == lake.reads[1][1] and max(hi-lo for _,lo,hi in lake.reads) == 8 << 20
    fail(lambda: read("large_cell", sql, data_gets=1), "GET budget")
    fail(lambda: run(root, Meter(home, fault=2), bundle["large_cell"], sql), "checksum")
    sql = "select count(*) from sales where contains(s,'xyz')"
    data, info = read("large_text", sql)
    assert data == b"1\n" and info["data_gets"] == info["read_layout"]["range_hashes"] == 3
    fail(lambda: read("large_text", sql, data_gets=2), "GET budget")
    for fault in (1, 2, 3):
        lake = Meter(home, fault=fault)
        fail(lambda: run(root, lake, bundle["large_text"], sql), "range checksum")
        assert len(lake.reads) == fault
    catalog = Catalog(Meter(home), bundle["large_text"])
    obj, tail, groups = catalog.file(0)
    part = groups[0][1][1]
    task = [0, obj.ref(), tail, [1], [[0, [part]]]]
    assert len(spans(task, [2], catalog.definition[1])) == 3
    part[2].pop()
    fail(lambda: spans(task, [2], catalog.definition[1]), "range digest count")
    part[2] = part[2][0]
    fail(lambda: spans(task, [2], catalog.definition[1]), "missing range hashes")
    sql = "select s,count(*) from sales group by 1 order by 1 desc limit 1"
    data, info = read("backed", sql, groups=32, scratch_mib=4)
    assert data == b'"511' + b"t" * (65536 - 3) + b'",2\n'
    for prefix in ("worker_", "merge_"):
        labels, total = info[prefix+"label_spill"], info[prefix+"spill"]
        assert 1 << 20 < labels < total <= 2 << 20, info
    fail(lambda: read("backed", sql, groups=1024, scratch_mib=0), "long-key")
    fail(lambda: read("backed", sql, groups=32, scratch_mib=2), "capacity")
    sql = "select id from sales order by 1 desc limit "
    for n in (32768, 32769, 90000):
        data, info = read("streamed", sql + str(n), scratch_mib=16)
        assert data == b"".join(f"{43690-i//2}\n".encode() for i in range(min(n, 87382)))
        assert bool(info["rank_spill"]) == (n > 32768)
        assert info["rank_spill"] == info["merge_spill"] <= 8 << 20
    fail(lambda: read("streamed", sql + "32769", scratch_mib=0), "ranking storage")
    cols = ", ".join(f"id + {i} AS a{i}" for i in range(255))
    group = ", ".join(f"a{i}" for i in range(255))
    sql = f"SELECT {cols}, COUNT(*) FROM sales WHERE id < 1027 GROUP BY {group} ORDER BY 1 DESC LIMIT 1"
    data, info = read("streamed", sql, groups=2)
    assert data == (",".join(str(1026 + i) for i in range(255)) + ",2\n").encode()
    assert info["group_slots"] == 2 and min(info["worker_spill"], info["merge_spill"]) > 16 << 20
    data, info = read("streamed", sql, groups=32768)
    assert info["group_slots"] == 1024 and info["merge_spill"] > 0
    print("Empty pins, physical schema page integrity and shared long-label scratch checked")


def main(root, folder):
    primary = json.loads((folder / "pin.json").read_bytes())
    fixture = json.loads((folder / "tests.json").read_bytes())
    bundle = json.loads((folder / "pins.json").read_bytes())
    budget = Budget(groups=32, workers=3)
    count = 0
    home = folder / "objects"
    boundaries(root, home, bundle)

    def query(pin, case, full=False, **cost):
        nonlocal count
        lake = Meter(home)
        data, stats = run(root, lake, pin, case["sql"], replace(budget, **cost), no_index=full)
        compare(parse(data, case["types"]), case)
        assert stats["data_gets"] == len(lake.reads)
        assert len(lake.reads) == len(set(lake.reads)), "duplicate range"
        assert stats["data_bytes"] == sum(b - a for _, a, b in lake.reads)
        assert stats["peak_inflight"] <= stats["reservation"]["lanes"]
        count += 1
        return stats

    for case in fixture["cases"]:
        query(primary, case)
    for i, case in enumerate(bundle["cases"]):
        for variant in ("clean", "forced", "unknown"):
            stats = query(bundle[variant], case)
            if i == 0:
                assert stats["groups"] == {"clean": 3, "forced": 4, "unknown": 24}[variant], stats
                if variant == "clean":
                    assert stats["hit_groups"] == 6
            if i == 2:
                assert stats["groups"] == {"clean": 0, "forced": 1, "unknown": 24}[variant]
            if i == 3:
                assert not stats["pruned"] and stats["groups"] == 24
        check = query(bundle["clean"], case, True)
        assert check["groups"] == 24
        which = {6: "wide", 7: "number", 8: "nulls", 9: "nulls"}.get(i)
        if which:
            query(bundle[which], case)
    case = bundle["cases"][5]
    stats = query(bundle["clean"], case, memory_mib=512)
    assert stats["reservation"]["lanes"] == 1
    query(bundle["clean"], case, descriptors=64)
    lake = Meter(home)
    fail(lambda: run(root, lake, primary, "select imaginary from sales"), "unsupported")
    fail(
        lambda: run(root, lake, primary, case["sql"], replace(budget, index_gets=1)),
        "Index transfer",
    )
    fail(
        lambda: run(root, lake, primary, case["sql"], replace(budget, data_gets=1)),
        "GET budget",
    )
    fail(lambda: run(root, lake, primary, case["sql"], Budget(memory_mib=511)), "reserve")
    fail(lambda: run(root, lake, primary, case["sql"], Budget(descriptors=63)), "reserve")
    fail(lambda: Directory(lake, primary), "wrong ticket")
    catalog_checks(lake, primary)
    assert not lake.reads
    for name, value, expected in (("segments", 128, b"128\n"), ("mixed", 32, b"32\n")):
        pin = bundle[name]
        data, info = run(root, Meter(home), pin, f"select sum(id) from sales where id={value}")
        assert data == expected and info["files"] == 1 and info["forced_groups"]
        assert info["read_layout"]["objects"] > 1, info
        fail(lambda pin=pin: run(root, Meter(home, fault=True), pin, "select sum(id) from sales"), "checksum")
    data, info = run(root, Meter(home), bundle["mixed"], "select count(loc),sum(id) from sales")
    assert data == b"22,528\n" and info["read_layout"]["rewritten_groups"] == 1
    fail(lambda: run(root, Meter(home, fault=True), primary, case["sql"]), "checksum")
    large = bundle["refill"]
    for i, case in enumerate(bundle["refill_cases"]):
        for groups in (32768, 512):
            stats = query(large, case, groups=groups)
            if i == 2:
                assert stats["hit_groups"] == stats["groups"] == 4
            elif groups == 512:
                assert min(stats["worker_spill"], stats["merge_spill"]) > 65536
            else:
                assert stats["worker_spill"] == stats["merge_spill"] == 0
            if i == 0:
                assert stats["partial_bytes"] > stats["tasks"] * 1048576
    cases = bundle["refill_cases"]
    tiny = query(large, cases[0], groups=2)
    assert tiny["worker_spill"] and tiny["merge_spill"] > 256 * 2 * 224
    for limit in (
        {"groups": 128, "scratch_mib": 0},
        {"groups": 32768, "partial_mib": 1},
        {"groups": 2, "scratch_mib": 1},
    ):
        with tempfile.TemporaryDirectory() as work:
            try:
                fail(
                    lambda limit=limit: run(
                        root,
                        Meter(home),
                        large,
                        cases[0]["sql"],
                        replace(budget, **limit),
                        folder=work,
                    ),
                    "capacity",
                )
            except AssertionError as exc:
                raise AssertionError(limit) from exc
            assert not list(Path(work).iterdir())
    with Selector(root, monotonic() + 4) as selector:
        assert selector.union(64, [0, 1 << 63, 1, 1]) == ((1 << 63) | 1)
    for width, masks in [(63, [0, 1 << 63]), (2, [1, 1]), (3, [0, 0])]:

        def impossible(width=width, masks=masks):
            with Selector(root, monotonic() + 4) as selector:
                selector.union(width, masks)

        fail(impossible, "selector")
    cancellation(root, schema("sales", fixture["fields"], 1))
    print(
        f"{count} complete indexed and bypass queries. Duplicate ranges, fallback and failures checked"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
