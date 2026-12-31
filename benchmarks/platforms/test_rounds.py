"""Exercise the rolling exchange with invalid and adversarial messages offline."""

import sys
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase, main
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [
    str(HERE.parent / p) for p in ("elastic", "scatter", "remote_stream", "movielens")
]
from exchange_driver import Exchange
from exchange_node import Pieces, StateGone, address, traffic
from native import LostWorker
from peer_query import Charges, run
from pool_cli import prepare, parser
from query_job import definition
from r2_pages import MIB, digest, encode
from relation_ops import Shape
from rounds import active, layout, runs, split, start, stop, verify_fold
from route_wire import MAX_OWNER, MAX_WINDOW, control_body, seal, unpack_control


def piece(n, side, source=1, owner=0):
    p, raw = seal(bytes(48), "zlib1")
    return dict(
        p,
        task=digest(encode([n, side])),
        source=source,
        number=n,
        side=side,
        owner=owner,
        attempt=1,
        input="a" * 64,
    )


def prefix(n, side, request="b" * 64, first=1):
    return dict(
        seal(bytes(48), "zlib1")[0],
        first=first,
        through=n,
        side=side,
        owner=0,
        source=0,
        request=request,
    )


def packet():
    plan = dict(
        fan=4,
        case=[3, True, 0],
        relation=Shape(7, 3, 7, 0).plan(["1" * 64, "2" * 64]),
        budget=512 * MIB,
        engine="zero",
    )
    return dict(
        plan=plan,
        slot=0,
        owner=0,
        attempt=1,
        tasks=1027,
        counts=[1025, 2],
        parts=[prefix(1024, 0), piece(1025, 0), piece(1, 1), piece(2, 1)],
    )


class Batches(TestCase):
    def test_header_binds_coverage(self):
        q = packet()
        self.assertEqual([len(s) for s in split(q)], [2, 2])
        for key, replacement in (
            ("counts", [1026, 1]),
            ("counts", [1025, 1]),
            ("counts", [True, 1026]),
            ("counts", [1027]),
            ("tasks", 1026),
            ("owner", 1),
        ):
            with (
                self.subTest(key=key, replacement=replacement),
                self.assertRaises(ValueError),
            ):
                split(dict(q, **{key: replacement}))
        for i, k, v in (
            (0, "through", 1023),
            (0, "through", 0),
            (0, "through", 1025),
            (0, "side", 1),
            (1, "number", 1024),
            (1, "side", 1),
            (2, "side", 0),
            (1, "number", 1),
            (3, "task", q["parts"][2]["task"]),
            (3, "number", 3),
            (0, "source", 4),
            (0, "size", MAX_OWNER + 1),
            (2, "size", 9 * MIB),
        ):
            bad = deepcopy(q)
            bad["parts"][i][k] = v
            with self.subTest(key=k, i=i, v=v), self.assertRaises(ValueError):
                split(bad)
        for bad in [
            q["parts"][:-1],
            q["parts"] + [piece(3, 1)],
            q["parts"][::-1],
            [q["parts"][0], prefix(1025, 0), *q["parts"][2:]],
        ]:
            with self.assertRaises(ValueError):
                split(dict(q, parts=bad))

    def test_sparse_huge_count_is_constant_space(self):
        n = (1 << 60) - 1
        q = dict(
            packet(),
            tasks=n + 4,
            counts=[n, 4],
            parts=[prefix(n, 0), prefix(3, 1), piece(4, 1)],
        )
        self.assertEqual(active(split(q)), q["parts"][2:])
        self.assertEqual(active(split(q), {"merge_all": True}), q["parts"][1:])
        with self.assertRaises(ValueError):
            split(dict(q, parts=q["parts"][1:]))
        with self.assertRaises(ValueError):
            split(
                dict(
                    q,
                    parts=[
                        dict(p, size=MAX_OWNER) if "through" in p else p
                        for p in q["parts"]
                    ],
                )
            )

    def test_only_advance_the_active_side(self):
        q = dict(
            packet(),
            tasks=1026,
            counts=[1024, 2],
            parts=[prefix(1024, 0), piece(1, 1), piece(2, 1)],
        )
        t = traffic("s", active(split(q)), 0)
        rid = digest(encode(q))
        rows = [q["parts"][0], prefix(2, 1, rid)]
        meta = dict(scope="s", request=rid, transfers=t, prefixes=rows, consumed=3)
        self.assertEqual(verify_fold(q, meta, "s", t), rows)
        for bad in (
            [None, rows[1]],
            rows[:1],
            rows[::-1],
            [dict(rows[0], request=rid), rows[1]],
            [rows[0], prefix(1, 1, rid)],
            [rows[0], prefix(2, 1)],
            [rows[0], dict(rows[1], source=1)],
        ):
            with self.assertRaises((TypeError, ValueError)):
                verify_fold(q, dict(meta, prefixes=bad), "s", t)
        for k, v in (
            ("scope", "y"),
            ("consumed", 4),
            ("request", "d" * 64),
            ("transfers", {}),
        ):
            with self.assertRaises(ValueError):
                verify_fold(q, dict(meta, **{k: v}), "s", t)

    def test_carries_preserve_intervals(self):
        from random import Random

        rng = Random(102425)
        for schedule in [
            [1] * 1025,
            [256] * 400,
            [rng.randint(1, 1024) for _ in range(1001)],
        ]:
            prior = []
            total = combined = 0
            for width in schedule:
                parts = prior + [
                    dict(number=i) for i in range(total + 1, total + width + 1)
                ]
                unchanged, suffix = runs(parts)
                a = start(suffix[0])
                b = stop(suffix[-1])
                total += width
                combined += b - a + 1
                prior = [*unchanged, dict(first=a, through=b)]
                levels = [(stop(r) - start(r) + 1).bit_length() for r in prior]
                self.assertEqual(levels, sorted(set(levels), reverse=True))
                self.assertEqual(
                    [p["first"] for p in prior],
                    [1] + [p["through"] + 1 for p in prior[:-1]],
                )
                self.assertEqual(b, total)
                self.assertLessEqual(len(prior), total.bit_length())
            if schedule[0] == 256:
                self.assertLessEqual(combined, 9 * total)
                self.assertEqual(len(prior), 3)

    def test_every_small_schedule_and_forced_merge(self):
        # Each of nine gaps can be left open or end a batch with a
        # normal or a pressure-triggered merge. Every task carries its
        # own bit. Integer addition detects double counts and gaps.
        def visit(prior, total):
            if total == 10:
                return 1
            schedules = 0
            for end in range(total + 1, 11):
                pieces = prior + [
                    dict(number=n, bits=1 << (n - 1)) for n in range(total + 1, end + 1)
                ]
                for compact in [False, True] if end < 10 else [False]:
                    keep, folded = runs(pieces, compact)
                    self.assertTrue(folded)
                    self.assertEqual(keep + folded, pieces)
                    updated = keep + [
                        dict(
                            first=start(folded[0]),
                            through=end,
                            bits=sum(p["bits"] for p in folded),
                        )
                    ]
                    levels = []
                    first = 1
                    for p in updated:
                        self.assertEqual(p["first"], first)
                        self.assertEqual(
                            p["bits"], (1 << p["through"]) - (1 << (first - 1))
                        )
                        levels.append((p["through"] - first + 1).bit_length())
                        first = p["through"] + 1
                    self.assertEqual(levels, sorted(set(levels), reverse=True))
                    self.assertEqual(first, end + 1)
                    schedules += visit(updated, end)
            return schedules

        self.assertEqual(visit([], 0), 3**9)

    def test_signed_ordinal_boundary(self):
        end = (1 << 63) - 1
        q = dict(
            packet(),
            parts=[prefix(end - 1, 0), piece(end, 0)],
            counts=[end, 0],
            tasks=end,
        )
        self.assertEqual(len(split(q)[0]), 2)
        with self.assertRaises(ValueError):
            split(
                dict(
                    q,
                    parts=[prefix(end, 0), piece(1, 1)],
                    counts=[end, 1],
                    tasks=end + 1,
                )
            )
        with self.assertRaises(ValueError):
            split(
                dict(q, parts=[prefix(end + 1, 0)], counts=[end + 1, 0], tasks=end + 1)
            )

    def test_changed_or_skipped_run_never_advances(self):
        # After 6 complete tasks with runs [1,4], [5,6] the seventh
        # stays separate. The eighth rolls all three into [1,8].
        base = [prefix(4, 0), prefix(6, 0, first=5)]
        for n in (7, 8):
            prior = base + ([prefix(7, 0, first=7)] if n == 8 else [])
            q = dict(packet(), parts=prior + [piece(n, 0)], counts=[n, 0], tasks=n)
            d = digest(encode(q))
            tx = traffic("scope", active(split(q), q), 0)
            new = [*base, prefix(7, 0, d, 7)] if n == 7 else [prefix(8, 0, d)]
            meta = dict(
                request=d,
                scope="scope",
                transfers=tx,
                prefixes=new,
                consumed=len(q["parts"]),
            )
            self.assertEqual(verify_fold(q, meta, "scope", tx), new)
            for bad in (
                new[1:],
                new[:-1],
                new + new,
                [dict(new[0], first=2), *new[1:]],
                [dict(new[0], request="f" * 64), *new[1:]],
            ):
                with self.assertRaises(ValueError):
                    verify_fold(q, dict(meta, prefixes=bad), "scope", tx)
        with self.assertRaises(ValueError):
            split(
                dict(
                    packet(),
                    parts=[prefix(2, 0), prefix(4, 0, first=3)],
                    tasks=4,
                    counts=[4, 0],
                )
            )
        with self.assertRaises(ValueError):
            split(
                dict(
                    packet(),
                    parts=[prefix(4, 0), prefix(6, 0, first=4)],
                    tasks=6,
                    counts=[6, 0],
                )
            )

    def test_all_ordinal_bits_fit(self):
        from route_wire import MAX_META, MAX_RUNS

        pieces = []
        # Two sides at 62 occupied bits and a full receipt with large
        # offsets. Both totals together still fit a signed 63-bit count.
        n = 0
        for side in (0, 1):
            n = 0
            for level in reversed(range(62)):
                p = prefix(n + (1 << level), side, first=n + 1)
                pieces.append(p)
                n = p["through"]
        check = split(dict(packet(), parts=pieces, counts=[n, n], tasks=2 * n))
        self.assertEqual(list(map(len, check)), [62, 62])
        self.assertLessEqual(len(pieces), MAX_RUNS)
        self.assertLess(len(encode(pieces)) + 2048, MAX_META)

    def test_byte_pressure_combines_adjacent_runs(self):
        parts = [prefix(4, 0), prefix(6, 0, first=5), piece(7, 0)]
        self.assertEqual(layout([parts], {})[0][0], parts[:2])
        parts[0]["size"] = MAX_OWNER // 2
        self.assertEqual(layout([parts], {})[0], ([], parts))

    def test_one_or_two_sides_share_the_retained_run_budget(self):
        # Check metadata admission at the exact limits shown on the
        # roadmap without allocating the actual multi-megabyte runs.
        limit = (MAX_OWNER - 48) // 16
        self.assertEqual(limit, 1572861)
        single = dict(prefix(9, 0), size=48 + 16 * limit)
        full = dict(packet(), tasks=9, counts=[9, 0], parts=[single])
        self.assertEqual(split(full)[0], [single])
        with self.assertRaises(ValueError):
            split(dict(full, parts=[dict(single, size=single["size"] + 16)]))
        halves = [dict(prefix(5, i), size=MAX_OWNER // 2) for i in (0, 1)]
        pair = dict(packet(), tasks=10, counts=[5, 5], parts=halves)
        self.assertEqual(split(pair), [[halves[0]], [halves[1]]])
        for side in (0, 1):
            bad = deepcopy(pair)
            bad["parts"][side]["size"] += 16
            with self.assertRaisesRegex(ValueError, "combined prefix budget"):
                split(bad)

    def test_large_ordinals_with_a_full_window(self):
        from route_wire import MAX_MESSAGE

        base = (1 << 61) - 1
        entries = [prefix(base, 0), prefix(base, 1)]
        entries.extend(piece(base + i + 1, 1) for i in range(MAX_WINDOW))
        q = dict(
            packet(),
            tasks=2 * base + MAX_WINDOW,
            counts=[base, base + MAX_WINDOW],
            parts=entries,
        )
        self.assertEqual([len(side) for side in split(q)], [1, 1 + MAX_WINDOW])
        self.assertLess(len(encode(q)), MAX_MESSAGE)
        self.assertEqual(
            [len(merge) for keep, merge in layout(split(q), q)], [0, MAX_WINDOW]
        )

    def test_empty_side_and_size_limits(self):
        for missing in [0, 1]:
            n = MAX_WINDOW
            counts = [n, n]
            counts[missing] = 0
            parts = [piece(i + 1, 1 - missing) for i in range(n)]
            q = dict(packet(), tasks=n, counts=counts, parts=parts)
            self.assertEqual(len(split(q)[missing]), 0)
            counts[1 - missing] += 1
            with self.assertRaises(ValueError):
                split(dict(q, tasks=n + 1, parts=parts + [piece(n + 1, 1 - missing)]))
        for n in (0, 1, MAX_WINDOW):
            q = dict(
                packet(),
                tasks=n,
                counts=[0, n],
                parts=[piece(i + 1, 1) for i in range(n)],
            )
            self.assertEqual(len(split(q)[1]), n)

    def test_delayed_trim_cannot_erase_later_batch(self):
        scope = "c" * 64
        p = Pieces(0)
        p.save(scope, {"old": b"piece"})
        receipt = dict(request="r", prefixes=[prefix(1024, 0)])
        key = address(scope, receipt["prefixes"][0])
        p.prepare(scope, 0, {key: b"counts"}, receipt)
        self.assertEqual(p.retry(scope, 0, "r"), receipt)
        with self.assertRaises(ValueError):
            p.retry(scope, 0, "changed")
        with self.assertRaises(ValueError):
            p.trim(scope, 0, [])
        self.assertEqual(p.read(scope, ["old"]), [b"piece"])
        ack = p.trim(scope, 0, [key])
        p.save(scope, {"now": b"piece2"}, 1)
        self.assertEqual(ack, p.trim(scope, 0, [key]))
        self.assertEqual(p.read(scope, ["now", key]), [b"piece2", b"counts"])
        with self.assertRaises(StateGone):
            p.read(scope, ["old"])
        for stale in (0, 2):
            with self.assertRaises(ValueError):
                p.save(scope, {"forged": b"bad"}, stale)
        with self.assertRaises(ValueError):
            p.trim(scope, 0, [])
        with self.assertRaises(ValueError):
            p.trim(scope, 1, [])
        p.clear(scope)
        self.assertFalse(p.prefixes or p.live or p.pending)
        with self.assertRaises(StateGone):
            p.available(scope, 1)

    def test_deadline_and_compact_control(self):
        from round_driver import milliseconds
        from time import monotonic

        with self.assertRaises(TimeoutError):
            milliseconds(monotonic() - 1)
        self.assertEqual(milliseconds(monotonic() + 10000), 180000)
        data = b"abcd" * 8000
        wire = control_body(data)
        self.assertLess(len(wire), len(data))
        self.assertEqual(unpack_control(wire, ["deflate"], len(data)), data)
        self.assertEqual(unpack_control(data, None, len(data)), data)
        for b, enc, limit in [
            (wire, ["zip"], len(data)),
            (wire, ["deflate"] * 2, len(data)),
            (wire, ["deflate"], len(data) - 1),
            (wire + b"x", ["deflate"], len(data)),
            (wire + wire, ["deflate"], len(data) * 2),
            (b"x", ["deflate"], len(data)),
            (wire[:-1], ["deflate"], len(data)),
        ]:
            with self.assertRaises(ValueError):
                unpack_control(b, enc, limit)

    def test_mixed_side_pressure(self):
        ex = Exchange(4)
        ex.live = 1
        ex.occupied[2] = 25 * MIB
        with patch.object(ex, "fold") as do:
            ex.before_batch(4, 256, None, None)
            do.assert_called_once()

    def test_no_trim_when_one_owner_returns_bad_receipt(self):
        ex = Exchange(2)
        ex.spec = {}
        ex.scope = "c" * 64
        ex.side = 0
        ex.plan = packet()["plan"]
        ex.live = ex.completed = 1
        ex.end = 1e18
        ex.outputs = [[piece(1, 0, owner=i)] for i in range(2)]
        ex.ledger = None

        def send(slot, path, q, attempts, cost=0):
            self.assertEqual(path, "/exchange/fold")
            return dict(request="wrong")

        ex.acknowledged = send
        window = SimpleNamespace(accepted=1, pool=SimpleNamespace(attempts=2))
        with (
            ThreadPoolExecutor(2) as workers,
            self.assertRaises((KeyError, ValueError)),
        ):
            ex.fold(workers, window)
        self.assertEqual(ex.folds, 0)
        self.assertTrue(ex.outputs[0])


class Records(TestCase):
    def test_bridge_counters_ignore_only_inactive_tunnels(self):
        from direct_lab import bridge_bytes

        def line(name, rx, tx):
            return f"  {name}: {rx} 1 0 0 0 0 0 0 {tx} 2 0 0 0 0 0 0\n"

        idle = line("ip6tnl0", 0, 0)
        local = line("lo", 110, 110)
        active = line("eth0", 20, 50)
        self.assertEqual(bridge_bytes(local + idle + active), (20, 50))
        for invalid in (
            idle + local,
            active + active,
            active + line("eth1", 0, 1),
            line("eth0", -2, 0),
            active + line("tunl0", 1, 0),
            "eth0: 3 4",
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                bridge_bytes(invalid)

    def test_packaged_cli_receipts(self):
        import re
        from round_evidence import RESULT

        observed = []
        for line in (RESULT / "rounds-cli.log").read_text().splitlines():
            if line == "refused with empty stdout":
                observed.append(None)
            else:
                mark = re.fullmatch(r"complete (\d+) rows ([1-9]\d*) B", line)
                self.assertIsNotNone(mark)
                observed.append(int(mark[1]))
        self.assertEqual(
            observed,
            [
                1,
                6,
                1,
                1,
                1,
                0,
                None,
                None,
                None,
                None,
                1,
                1,
                3,
                3,
                1,
                2,
                1,
                None,
                1,
                None,
                None,
                1,
                None,
                1,
            ],
        )

    def test_reject_changed_evidence(self):
        from round_evidence import audit, read

        base = read("edge")
        self.assertEqual(audit("edge", base)["n"], 24)
        # Use a real paired run so each change leaves every other field valid.
        for path in [
            ("nodes", "before", "limits", 1, "cpu"),
            ("oracle", "sources", "4097", "rows"),
            ("rows", 0, "answer", "rows"),
            ("rows", 1, "traffic", "data", "put"),
            ("rows", 0, "traffic", "index", "rx"),
            ("rows", 0, "rpc", "response_bytes"),
            ("rows", 0, "exchange", "peer_bytes"),
            ("rows", 0, "exchange", "folded_tasks"),
            ("rows", 0, "exchange", "final_window"),
            ("rows", 1, "exchange", "peak_window"),
            ("rows", 1, "exchange", "owners", 0, "stats", "consumed"),
            ("rows", 2, "settings", "pool", "readers"),
            ("rows", 2, "settings", "options", "scratch_mib"),
            ("rows", 14, "inputs", 1, "tasks"),
            ("rows", 14, "binding", "right"),
        ]:
            bad = deepcopy(base)
            obj = bad
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] += 1
            with self.subTest(path=path), self.assertRaises(ValueError):
                audit("edge", bad)
        for case in ("missing", "repeat", "truncated", "wrong session", "wrong pin"):
            bad = deepcopy(base)
            rows = bad["rows"]
            if case == "missing":
                rows.pop(0)
            elif case == "repeat":
                rows.append(rows[0])
            elif case == "truncated":
                rows[1]["exchange"]["owners"].pop()
            elif case == "wrong session":
                rows[0]["exchange"]["owners"][1]["scope"] = "d" * 64
            else:
                rows[14]["input_pins"].reverse()
            with self.subTest(case=case), self.assertRaises(ValueError):
                audit("edge", bad)

    def test_measured_network_and_carries(self):
        from round_evidence import audit, read

        # These mutations target real receipts. Change just one field
        # without regenerating the other counters that should agree.
        for suite, name, changes in (
            (
                "interfaces",
                "network-resume",
                [
                    (("replay", "previous", 0, "accepted"), 0),
                    (("replay", "used", "index_bytes"), 0),
                    (("replay", "used", "exchange"), 0),
                    (("replay", "peer_seen"), -1),
                    (("interfaces", -1, "tx"), 0),
                    (("interfaces", 2, "rx"), 1 << 40),
                    (("exchange", "range_opens"), 0),
                    (("settings", "replay"), False),
                    (("settings", "reuse"), False),
                ],
            ),
            (
                "tree",
                "large-runs",
                [
                    (("exchange", "peak_runs"), 7),
                    (("exchange", "fold_carried"), 0),
                    (("exchange", "fold_combined"), 0),
                    (("exchange", "final_window"), 24),
                    (("exchange", "range_opens"), 409700),
                    (("settings", "merge_all"), True),
                    (("traffic", "data", "conflicts"), 1),
                ],
            ),
        ):
            base = read(suite)
            for path, replacement in changes:
                bad = deepcopy(base)
                obj = next(
                    r
                    for r in bad["rows"]
                    if r["name"] == name and r["engine"] == "zero"
                )
                for key in path[:-1]:
                    obj = obj[key]
                self.assertNotEqual(obj[path[-1]], replacement)
                obj[path[-1]] = replacement
                with (
                    self.subTest(suite=suite, path=path),
                    self.assertRaises(ValueError),
                ):
                    audit(suite, bad)
            bad = deepcopy(base)
            bad["nodes"]["peer_control"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "different column control"):
                audit(suite, bad)

    def test_unchanged_inventory_and_physical_results(self):
        import json
        from round_evidence import RESULT, physical

        base = json.loads((RESULT / "rounds-files.json").read_bytes())
        self.assertEqual(physical(base), 409700)
        for field in ("files", "rows", "manifest", "size", "answer"):
            bad = deepcopy(base)
            bad["results"]["409700"][field] = None
            with self.subTest(field=field), self.assertRaises(ValueError):
                physical(bad)
        for field in ("version", "sql"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                physical(dict(base, **{field: "changed"}))


class Replay(TestCase):
    def setUp(self):
        self.spec = definition({"run": "a" * 16}, "SELECT 1", readers=4, attempts=2)
        self.spec.update(peer_replay=True)
        self.store = SimpleNamespace(account_index=None, mode="emulator")
        self.pool = SimpleNamespace(controls=True)

    def test_only_definite_loss_allows_replay(self):
        for problem in (
            StateGone("removed"),
            ValueError("bad hash"),
            TimeoutError(),
            LostWorker(),
        ):
            with patch("peer_query.execute") as execute:

                def fail(*args, **kwargs):
                    ledger = kwargs["ledger"]
                    ledger.driver = SimpleNamespace(
                        stats={"peer_reserved": 1, "peer_bytes": 1, "peer_requests": 0},
                        scope="s",
                        completed=3,
                        folds=1,
                    )
                    raise problem

                execute.side_effect = fail
                with self.assertRaises(type(problem)):
                    run(self.store, self.pool, self.spec, None, None, 4, relation=True)
                self.assertEqual(
                    execute.call_count, 2 if isinstance(problem, StateGone) else 1
                )
        with patch("peer_query.execute", side_effect=StateGone()) as execute:
            with self.assertRaises(StateGone):
                run(
                    self.store,
                    self.pool,
                    dict(self.spec, peer_replay=False),
                    None,
                    None,
                    4,
                    relation=True,
                )
            self.assertEqual(execute.call_count, 1)

    def test_grouped_deadline_covers_index_and_delivery(self):
        from endpoints import Indexed
        from io import BytesIO

        def work(store, fleet, **kwargs):
            self.assertIsNot(store, self.store)
            self.assertEqual(store.read_deadline, 110)
            # A delayed index page and a late finalization both reject the job.
            with patch("ranged.monotonic", return_value=111):
                with self.assertRaises(TimeoutError):
                    Indexed.span(store, None, 0, 1, "index")
                kwargs["hook"]("closed", None)
                kwargs["output"].write(b"too late")

        out = BytesIO()
        with (
            patch("peer_query.execute_query", side_effect=work),
            patch("peer_query.monotonic", return_value=100),
            patch("ranged.monotonic", return_value=101),
            patch("endpoints.monotonic", return_value=101),
        ):
            for replay in (False, True):
                spec = dict(self.spec, peer_replay=replay, peer_timeout_s=10)
                with self.assertRaises(TimeoutError):
                    run(self.store, self.pool, spec, None, None, 4, output=out)
                self.assertFalse(hasattr(self.store, "read_deadline"))
                self.assertFalse(out.getvalue())

    def test_one_combined_budget(self):
        for column, n in Charges(self.spec).ceiling.items():
            ledger = Charges(self.spec)
            ledger.charge(**{column: n})
            with self.assertRaises(ValueError):
                ledger.charge(**{column: 1})
        ledger = Charges(self.spec)
        ledger.attempt(1)
        ledger.prior = 1
        with self.assertRaises(ValueError):
            ledger.attempt(2)

    def test_acknowledgement_retries_count_against_replay(self):
        from exchange_node import TRIM
        from threading import Lock

        ledger = Charges(self.spec)
        ex = Exchange(2, ledger=ledger)
        ex.fleet = SimpleNamespace(lock=Lock())
        ex.scope = "b" * 64
        q = dict(scope=ex.scope, round=0, keep=[])
        ack = encode(dict(advanced=digest(encode([ex.scope, 0, []]))))
        with patch.object(ex, "send", side_effect=[LostWorker(), ack]):
            ex.acknowledged(0, TRIM, q, 2)
        ledger.retire()
        self.assertEqual(ledger.prior, 2)
        with self.assertRaises(ValueError):
            ledger.attempt(1)

    def test_expired_prefix_refuses_trim_and_map(self):
        p = Pieces(0)
        p.save("s", {"a": b"a"})
        p.expires = 0
        with self.assertRaises(StateGone):
            p.trim("s", 0, ["missing"])
        with self.assertRaises(StateGone):
            p.save("s", {}, epoch=2)

    def test_changed_spec_is_not_replayed(self):
        def fail(*args, **kwargs):
            kwargs["ledger"].driver = SimpleNamespace(
                stats={"peer_reserved": 1, "peer_bytes": 1, "peer_requests": 0},
                scope="s",
                completed=3,
                folds=1,
            )
            self.spec["pin"]["run"] = "b" * 16
            raise StateGone("lost")

        with patch("peer_query.execute", side_effect=fail) as execute:
            with self.assertRaisesRegex(ValueError, "original job"):
                run(self.store, self.pool, self.spec, None, None, 4, relation=True)
            self.assertEqual(execute.call_count, 1)

    def test_cli_bounds(self):
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as folder:
            pin = Path(folder) / "pin"
            pin.write_bytes(encode(dict(mode="emulator", format="ZDR1")))
            cfg = dict(origin=dict(mode="emulator"), dedicated_peers=True)
            args = [
                "--worker-pool",
                "cfg",
                "--native-dir",
                folder,
                "--pin",
                str(pin),
                "-q",
                "SELECT 1",
            ]

            def load(flags):
                return prepare(parser().parse_args(args + flags), cfg, 4)[0]

            for extra in (
                ["--stage-tasks", "1025"],
                ["--stage-tasks", "0"],
                ["--peer-timeout-s", "0"],
                ["--peer-timeout-s", "86401"],
                ["--attempts", "1", "--peer-replay"],
            ):
                with self.assertRaises(ValueError):
                    load(["--reducers", "2", *extra])
            with self.assertRaises(ValueError):
                load(["--peer-replay"])
            spec = load(
                [
                    "--reducers",
                    "2",
                    "--stage-tasks",
                    "4",
                    "--peer-timeout-s",
                    "7200",
                    "--peer-replay",
                ]
            )
            self.assertEqual(
                (spec["peer_timeout_s"], spec["stage_tasks"], spec["peer_replay"]),
                (7200, 4, True),
            )


if __name__ == "__main__":
    main()
