"""Offline exchange protocol and adversarial framing controls."""

import gzip
import json
import sys
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE.parent / p) for p in ("elastic", "scatter", "remote_stream", "movielens")
]
from cases import Case
from endpoints import Indexed
from exchange_driver import Exchange, bound_case, check_owner, map_parts
from exchange_node import Pieces, check_plan, requests_by_source, traffic
from pool_cli import parser, prepare
from query_job import definition
from r2_pages import digest, encode
from relation_driver import lower
from relation_ops import Shape
from rounds import split
from route_wire import MAX_WINDOW, ROUTE_SHA, address, open_piece, seal, validate_piece


def block(n=1, i=0):
    p, wire = seal(bytes(range(48)), "zlib1")
    return dict(
        p, task="0" * 64, source=2, number=n, attempt=1, owner=i, input="a" * 64
    ), wire


class Protocol(TestCase):
    def test_piece(self):
        p, wire = block()
        validate_piece(p, 0, 1)
        self.assertEqual(open_piece(p, wire, "zlib1"), bytes(range(48)))
        for data in (wire[:-1], wire + b"b", wire * 2, b""):
            with self.assertRaises(ValueError):
                open_piece(dict(p, wire=len(data), hash=digest(data)), data, "zlib1")
        for field, value in (
            ("size", 2),
            ("wire", 1),
            ("sha", "b" * 64),
            ("hash", "a" * 64),
        ):
            with self.assertRaises(ValueError):
                open_piece(dict(p, **{field: value}), wire, "zlib1")
        for field, value in (
            ("owner", 1),
            ("number", 2),
            ("attempt", False),
            ("source", 4),
            ("input", "x"),
        ):
            with self.assertRaises(ValueError):
                validate_piece(dict(p, **{field: value}), 0, 1)

    def test_source_identity_release_and_bounds(self):
        data = Pieces(2)
        scope = "3" * 64
        p, wire = block()
        idx = address(scope, p)
        data.save(scope, {idx: wire})
        with self.assertRaises(ValueError):
            data.save(scope, {idx: wire})
        with self.assertRaises(ValueError):
            data.save("a" * 64, {idx: wire})
        with patch("exchange_node.MAX_HELD", len(wire)), self.assertRaises(ValueError):
            data.save(scope, {"new": b"z"})
        data.clear("b" * 64)
        self.assertEqual(data.read(scope, [idx]), [wire])
        for changed in (
            dict(p, owner=1),
            dict(p, attempt=2),
            dict(p, source=1),
            dict(p, number=2),
        ):
            with self.assertRaises(ValueError):
                data.read(scope, [address(scope, changed)])
        for ids in ([], [idx, idx], [idx, "later"]):
            with self.assertRaises(ValueError):
                data.read(scope, ids)
        data.expires = 0
        with self.assertRaises(ValueError):
            data.read(scope, [idx])
        data.expire()
        self.assertEqual((data.held, len(data.live)), (0, 0))

    def test_missing_stale_or_duplicate_map(self):
        t = SimpleNamespace(key="0" * 64, number=1)
        parts = [block(i=i)[0] for i in range(2)]
        r = dict(
            receipt=dict(size=48, sha="a" * 64),
            body=dict(scope="q", parts=parts, usage=dict(rc=0)),
        )

        def verify(row):
            return map_parts(row, "q", t, 1, 2, 2, True)

        self.assertEqual(verify(r), parts)
        for other in (
            parts[:1],
            parts[::-1],
            parts[:1] * 2,
            [parts[0], dict(parts[1], attempt=2)],
            [parts[0], dict(parts[1], input="b" * 64)],
            [parts[0], dict(parts[1], source=1)],
        ):
            with self.assertRaises(ValueError):
                verify(dict(r, body=dict(r["body"], parts=other)))
        with self.assertRaises(ValueError):
            verify(dict(r, body=dict(r["body"], scope="earlier")))

    def test_owner_retry_fenced(self):
        q = dict(
            attempt=2,
            slot=1,
            owner=0,
            parts=[block()[0]],
            tasks=1,
            result_limit=100,
            plan=dict(codec="zlib1", case=[1, True, 1]),
        )
        msg = b"NULL,1\n"
        p, wire = seal(msg, "zlib1")
        m = dict(
            request=digest(encode(q)),
            tasks=1,
            scope="q",
            attempt=2,
            slot=1,
            owner=0,
            part=p,
            rows=1,
            stats={"consumed": 1},
            usage={"rc": 0},
            transfers=traffic("q", q["parts"], 1),
        )
        self.assertEqual(check_owner(m, q, "q", wire), msg)
        for field, value in (
            ("tasks", 0),
            ("scope", "z"),
            ("attempt", 1),
            ("owner", 1),
            ("slot", 0),
            ("request", "b" * 64),
            ("rows", 0),
            ("stats", {"consumed": 0}),
        ):
            with self.assertRaises(ValueError):
                check_owner(dict(m, **{field: value}), q, "q", wire)
        bad = deepcopy(q)
        bad["parts"][0]["attempt"] = 2
        with self.assertRaises(ValueError):
            check_owner(m, bad, "q", wire)

    def test_exact_query_and_budgets(self):
        self.assertEqual(bound_case(4, Case(4, True, 10).sql), Case(4, True, 10))
        for sql in (
            Case(4, False).sql,
            Case(3, True).sql,
            Case(4, True).sql + " LIMIT 0",
            Case(4, True).sql + " LIMIT 01",
            Case(4, True).sql + " LIMIT 10 OFFSET 1",
        ):
            with self.assertRaises(ValueError):
                bound_case(4, sql)
        ex = Exchange(4)
        ex.plan = {"budget": 7}
        ex.charge(7)
        with self.assertRaises(ValueError):
            ex.charge(1)

    def test_batch_window_does_not_limit_total_coverage(self):
        # Simulate the transport only. Force hundreds of consecutive folds
        # in the actual map barrier and validate each logical task number.
        for bound in (1, 3, 4, 256, 257, MAX_WINDOW):
            for count in (1023, 1024, 1025, 4097):
                ex = Exchange(4)
                ex.spec = {"stage_tasks": bound}
                receipt = dict(size=48, sha=digest(bytes(48)))

                def issue(t):
                    barrier.slots[t.number] = SimpleNamespace(receipt=receipt)

                def accept(n):
                    barrier.slots.pop(n)
                    self.assertEqual(n, barrier.accepted + 1)
                    barrier.accepted = n

                def submit(_, assignment):
                    t, a, slot = assignment
                    self.assertEqual(a, 1)
                    pieces = [
                        dict(source=slot, wire=12, number=t.number) for _ in range(4)
                    ]
                    return SimpleNamespace(result=lambda: (receipt, pieces, 10))

                def fold(workers, window):
                    self.assertLessEqual(len(ex.outputs[0]), bound)
                    self.assertEqual(
                        [p["number"] for p in ex.outputs[0]],
                        list(range(ex.completed - ex.live + 1, ex.completed + 1)),
                    )
                    ex.outputs = [[] for _ in range(4)]
                    ex.live = 0

                barrier = SimpleNamespace(
                    issue=issue,
                    accept=accept,
                    accepted=0,
                    slots={},
                    lease=lambda n: (n, None, 1),
                    deliver=lambda *args: True,
                )
                ex.fold = fold
                tasks = (SimpleNamespace(number=i) for i in range(1, count + 1))
                parts, stats = ex.maps(
                    tasks, barrier, SimpleNamespace(submit=submit), lambda: None
                )
                self.assertEqual(stats["launched"], count)
                self.assertLessEqual(ex.stats["peak_window"], bound)
                self.assertEqual(barrier.accepted, count)
                self.assertFalse(barrier.slots)
                self.assertEqual(parts[0][-1]["number"], count)


class Relations(TestCase):
    def setUp(self):
        self.shape = Shape(5, -7, 9, 0)
        self.plan = dict(
            job="0" * 64,
            session="1" * 64,
            route=ROUTE_SHA,
            codec="zlib1",
            fan=4,
            scratch=48,
            groups=8,
            budget=400,
            engine="zero",
            case=[-7, True, 0],
            relation=self.shape.plan(["2" * 64, "3" * 64]),
        )

    def test_identity_and_sides(self):
        check_plan(self.plan)
        for edits in (
            dict(jobs=["1" * 64]),
            dict(jobs=["2" * 64] * 2),
            dict(keys=[5, 9]),
            dict(kernel="a" * 64),
            dict(ordered="b" * 64),
            dict(keys=[-7, -7]),
            dict(op=3),
            dict(limit=2),
            dict(keys=[-7, False]),
            dict(keys=[]),
        ):
            with self.subTest(edits=edits), self.assertRaises(ValueError):
                check_plan(
                    dict(self.plan, relation=dict(self.plan["relation"], **edits))
                )
        left = dict(block()[0], side=0)
        right = dict(left, side=1)
        validate_piece(left, 0, 1, 0)
        with self.assertRaises(ValueError):
            validate_piece(right, 0, 1, 0)
        with self.assertRaises(ValueError):
            validate_piece(left, 0, 1)
        key = digest(encode(self.plan))
        self.assertNotEqual(address(key, left), address(key, right))
        pulls = list(requests_by_source(key, [left, right]))
        self.assertEqual(len(pulls), 2)
        self.assertNotEqual(pulls[0][2], pulls[1][2])
        q = dict(
            parts=[left, right],
            counts=[1, 1],
            plan=self.plan,
            tasks=2,
            owner=0,
            attempt=1,
        )
        with self.assertRaisesRegex(ValueError, "duplicate source task"):
            split(q)
        right["task"] = "9" * 64
        self.assertEqual(split(q), [[left], [right]])
        for bad in ([0, 1], [1], [0, 1, 1], [True, 1], [3, -1], []):
            with self.assertRaises(ValueError):
                split(dict(q, counts=bad))
        self.assertEqual(split(dict(q, parts=[], counts=[0, 0], tasks=0)), [[], []])

    def test_same_feature_different_columns(self):
        spec = definition({"format": "ZDR1", "mode": "emulator"}, "select 1", readers=4)
        for flags in (0, 16, 32, 48):
            op = Shape(5 + flags, -7, -7, 0)
            self.assertEqual(op.shared, flags in (0, 48))
            for control in (True, False):
                engine = SimpleNamespace(
                    name="duckdb" if control else "zero", image=spec["image"]
                )
                children = lower(spec, op, control, engine)
                self.assertEqual(len(children), 1 if op.shared else 2)
                for i, child in enumerate(children):
                    name = "value_count" if flags & (16 << i) else "cell_id"
                    self.assertTrue(
                        child["sql"].startswith("SELECT " + name + ",COUNT(*)")
                    )
                    if control:
                        self.assertEqual(Case(*child["case"]).sql, child["sql"])
                    else:
                        self.assertIsNone(child["case"])
        for op in (0, 16, 32, 33, 34, 35, 48, 64, 78):
            with self.assertRaises(ValueError):
                Shape(op, 1, 0, 0)
        for bad in ("x", "feature_id", "value_count,cell_id", "CELL_ID"):
            with self.assertRaises(ValueError):
                Case(-1, True, column=bad)

    def test_budget_split_and_common_input(self):
        spec = definition({"format": "ZDR1", "mode": "emulator"}, "select 1", readers=4)
        engine = SimpleNamespace(name="zero", image=spec["image"])
        caps = (
            ("options", "data_mib"),
            ("options", "reads"),
            ("options", "index_mib"),
            ("options", "index_gets"),
            ("pool", "exchange_mib"),
        )
        for group, key in caps:
            spec[group][key] = 7
        before = deepcopy(spec)
        children = lower(spec, self.shape, False, engine)
        self.assertEqual(before, spec)
        self.assertNotEqual(children[0]["nonce"], children[1]["nonce"])
        for i, key in enumerate((-7, 9)):
            self.assertEqual(children[i]["sql"], Case(key, True).sql)
            self.assertEqual(children[i]["pin"], spec["pin"])
        for group, key in caps:
            self.assertEqual([s[group][key] for s in children], [4, 3])
        same = Shape(5, -7, -7, 0)
        self.assertTrue(same.shared)
        reused = lower(spec, same, False, engine)
        self.assertEqual(len(reused), 1)
        for group, key in caps:
            self.assertEqual(reused[0][group][key], 7)
        plan = dict(self.plan, relation=same.plan(["2" * 64]))
        self.assertEqual(Shape.decode(plan), same)
        self.assertEqual(
            split(dict(plan=plan, counts=[0], parts=[], owner=0, attempt=1, tasks=0)),
            [[]],
        )
        for group, key in caps:
            bad = deepcopy(spec)
            bad[group][key] = 1
            with self.assertRaises(ValueError):
                lower(bad, self.shape, False, engine)

    def test_lost_or_incomplete_scalar(self):
        q = dict(
            plan=self.plan,
            slot=0,
            attempt=1,
            owner=0,
            tasks=0,
            parts=[],
            counts=[0, 0],
            result_limit=100,
        )
        for msg in (b"0\n", b"", b"12\n1\n", b"9" * 21 + b"\n"):
            p, data = seal(msg, "zlib1")
            meta = dict(
                scope="q",
                request=digest(encode(q)),
                owner=0,
                attempt=1,
                slot=0,
                tasks=0,
                transfers=traffic("q", [], 0),
                usage=dict(rc=0),
                stats=dict(consumed=0, spool=48),
                part=p,
                rows=msg.count(b"\n"),
            )
            if msg == b"0\n":
                self.assertEqual(check_owner(meta, q, "q", data), msg)
                with self.assertRaises(ValueError):
                    check_owner(meta, dict(q, counts=[0]), "q", data)
                with self.assertRaises(ValueError):
                    check_owner(
                        dict(meta, stats=dict(consumed=0, spool=25 << 20)), q, "q", data
                    )
            else:
                with self.assertRaises(ValueError):
                    check_owner(meta, q, "q", data)

    def test_two_pins_never_coalesce(self):
        pin = dict(format="ZDR1", mode="emulator", run="a" * 16)
        right = dict(pin, run="b" * 16)
        spec = definition(pin, "select 1", readers=4)
        engine = SimpleNamespace(name="zero", image=spec["image"])
        both = Shape(7, 7, 7, 0)
        single = Shape(5, 7, 7, 0)
        with self.assertRaises(ValueError):
            lower(spec, both, False, engine)
        spec["right_pin"] = right
        with self.assertRaises(ValueError):
            lower(spec, single, False, engine)
        for invalid in (
            dict(right, mode="R2"),
            dict(right, run=right["run"] + "/"),
            dict(right, format="ZDR2"),
        ):
            with self.assertRaises(ValueError):
                lower(dict(spec, right_pin=invalid), both, False, engine)
        for rhs in (pin, right):
            pair = lower(dict(spec, right_pin=rhs), both, False, engine)
            self.assertEqual([p["pin"] for p in pair], [pin, rhs])
            self.assertEqual(len({digest(encode(p)) for p in pair}), 2)
            self.assertFalse(any("right_pin" in p for p in pair))
        with patch("endpoints.Origin") as origin:
            origin.return_value.emulator = True
            left = Indexed({"origin": {}}, pin["run"], client=object())
            other = left.at_run(right["run"])
            self.assertIs(left.client, other.client)
            self.assertIs(left.origin, other.origin)
            self.assertIs(left.lock, other.lock)
            left.account("data", 1, 20, 0)
            other.account("data", 2, 23, 0)
            self.assertEqual(left.stats()["data"]["rx"], 43)
            self.assertEqual(left.run, pin["run"])
            self.assertEqual(other.run, right["run"])
            with self.assertRaises(ValueError):
                left.at_run("other/prefix")

    def test_cli_explicit_dedicated_pool_only(self):
        with TemporaryDirectory() as tmp:
            pin = Path(tmp) / "ticket"
            pin.write_bytes(encode(dict(mode="emulator", format="ZDR1")))
            base = [
                "--worker-pool",
                "cfg",
                "--pin",
                str(pin),
                "-q",
                "select 1",
                "--distributed-sql",
            ]
            flags = ["--native-dir", tmp, "--reducers", "2"]

            def run(extra, width=4, dedicated=True):
                cfg = dict(origin=dict(mode="emulator"), dedicated_peers=dedicated)
                return prepare(parser().parse_args(base + extra), cfg, width)

            spec, sizing = run(flags)
            self.assertEqual(spec["pool"]["readers"], 4)
            self.assertIsNone(sizing)
            for extra in (
                [],
                flags[:2],
                flags[2:],
                flags + ["--readers", "auto"],
                flags + ["--deadline-ms", "4"],
                flags + ["--checkpoint-dir", tmp],
            ):
                with self.assertRaises(ValueError):
                    run(extra)
            for width, dedicated in ((2, True), (4, False), (16, True)):
                with self.assertRaises(ValueError):
                    run(flags, width, dedicated)


class Receipts(TestCase):
    """Confirm the offline gates fail even when the final answer still matches."""

    @classmethod
    def setUpClass(cls):
        import relation_evidence as evidence

        cls.audit = evidence
        with gzip.open(evidence.RESULT / "relations-emulator.json.gz") as f:
            cls.run_data = json.load(f)

    def test_two_input_accounting(self):
        e = self.audit
        a = self.run_data
        name = "dimension"
        ref = a["oracle"]["answers"][name]
        q = e.TIMED["emulator"][name]
        base = next(
            r
            for r in a["rows"]
            if r["name"] == name and r["engine"] == "zero" and r["fan"] == 4
        )
        pins = {}
        e.settings(a["shared"][name], q, 8192, pins)

        def inspect(r):
            e.audit_row(r, q, ref, 8192, {}, pins)

        inspect(base)
        for fields, value, message in (
            (("input_pins", 1), base["input_pins"][0], "misbound input"),
            (("inputs", 1, "planner", "rc"), 1, "per-side limits"),
            (("inputs", 1, "index_gets"), 0, "incorrect combined"),
            (("exchange", "owners", 2, "attempt"), 2, "unaccepted owner"),
            (("exchange", "owners", 0, "scope"), "0" * 64, "wrong session"),
            (("exchange", "owners", 1, "stats", "spool"), e.MAX_OWNER + 1, ""),
            (("rpc", "response_bytes"), 0, "exchange accounting"),
            (("rpc", "request_bytes"), 0, "unaccounted worker"),
            (("exchange", "peer_reserved"), 0, "exchange accounting"),
            (("traffic", "data", "put"), 1, "unexpected object"),
            (("traffic", "data", "rx"), 0, "omitted object"),
            (("stats", "peak_scratch"), 49 * e.MIB, "spill cap"),
        ):
            with self.subTest(fields=fields):
                row = deepcopy(base)
                target = row
                for field in fields[:-1]:
                    target = target[field]
                self.assertNotEqual(target[fields[-1]], value)
                target[fields[-1]] = value
                with self.assertRaisesRegex(ValueError, message):
                    inspect(row)

    def test_unequal_resources_and_reused_attempt(self):
        e = self.audit
        a = self.run_data

        def inspect(archive):
            e.verify(archive, "emulator", {}, {}, set(), defaultdict(list))

        for key, bad in (("cpu", 2), ("ram", 512 * e.MIB), ("swap", e.MIB)):
            with self.subTest(key=key):
                nodes = deepcopy(a["nodes"])
                for stage in ("before", "after"):
                    nodes[stage]["limits"][0][key] = bad
                with self.assertRaises(ValueError):
                    inspect(dict(a, nodes=nodes))
        rows = a["rows"][:]
        rows[1] = deepcopy(rows[1])
        for owner in rows[1]["exchange"]["owners"]:
            owner["scope"] = rows[0]["exchange"]["owners"][0]["scope"]
        with self.assertRaisesRegex(ValueError, "reused session"):
            inspect(dict(a, rows=rows))


if __name__ == "__main__":
    main()
