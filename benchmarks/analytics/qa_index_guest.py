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
from qa_index import Catalog, Selector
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
            if self.fault:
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


def main(root, folder):
    primary = json.loads((folder / "pin.json").read_bytes())
    fixture = json.loads((folder / "tests.json").read_bytes())
    bundle = json.loads((folder / "pins.json").read_bytes())
    budget = Budget(groups=32, workers=3)
    count = 0
    home = folder / "objects"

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
    for limit in (
        {"groups": 128, "scratch_mib": 0},
        {"groups": 32768, "partial_mib": 1},
        {"groups": 2},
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
