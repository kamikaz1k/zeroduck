"""Exercise the full signed-key fold, product, rank and merge chain on ARM64."""

import json
import os
import sys
from collections import Counter
from io import BytesIO
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory, TemporaryFile
from unittest import TestCase, main

from test_route import csv, owner, rank
from test_wire import BIN, grouped

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "platforms"))
from native import Zero
from r2_pages import MIB, digest, encode
from relation_matrix import Query
from relation_ops import Shape, bind, finish, native_owner
from rounds import fold, split
from route_wire import MAX_OWNER, open_piece, partition, seal
from peer_spill import LocalRun, configuration, run_limit
from runtime import Result


def guard():
    return None


def maps(data, slot, fan):
    return grouped(
        *sorted(
            (k, n) for k, n in data.items() if k is not None and owner(k, fan) == slot
        ),
        nulls=data.get(None, 0) if slot == 0 else 0,
    )


class Staged(TestCase):
    def test_all_bindings(self):
        # Independently vary every operator, snapshot binding and key.
        with TemporaryDirectory() as tmp:
            for op in range(1, 16):
                for flag in [0, 16, 32, 48] if op >= 4 else [0, 16]:
                    other = "u" if op in (6, 7, 9, 11, 13, 15) else ""
                    k = 0 if op in (1, 5, 7, 12, 13) else 11
                    q = Query("pin", op + flag, -123, 7 if op >= 4 else 0, k, other)
                    self.assertEqual(bind(BIN, q.sql, tmp), Shape(**q.binding))
                    self.assertEqual(bind(BIN, q.sql, tmp).two_tables, bool(other))

    def execute(self, sides, shape, *, fan, batches, external=False):
        engine = Zero(BIN)
        plan = dict(
            fan=fan,
            case=[shape.left, True, shape.limit],
            budget=64 * MIB,
            engine="zero",
            relation=shape.plan([str(i + 1) * 64 for i in range(len(sides))]),
            scratch=16,
            groups=8,
            codec="zlib1",
        )
        if external:
            plan["disk"]=configuration(384)
        cap=run_limit(plan) if external else None
        sizes = []
        with TemporaryDirectory() as tmp, TemporaryFile() as src:
            work = Path(tmp)
            src.write(bytes(64))
            for slot in range(fan):
                entries = []
                counts = [0] * len(sides)
                blobs = {}

                def fetch(rows):
                    for p in rows:
                        value=blobs[digest(encode(p))]
                        if isinstance(value,LocalRun):
                            yield value.verify(p)
                        else:
                            yield open_piece(p, value, "zlib1", MAX_OWNER)

                def request():
                    return dict(
                        slot=slot,
                        owner=slot,
                        attempt=1,
                        plan=plan,
                        parts=entries,
                        tasks=sum(counts),
                        counts=counts,
                    )

                for i, stream in enumerate(sides):
                    for n, data in enumerate(stream, 1):
                        if sum(counts) and sum(counts) % batches == 0:
                            q = request()
                            rows, saved, _ = fold(
                                q, engine, split(q), fetch, work, guard
                            )
                            entries = [p for p in rows if p]
                            keep={digest(encode(p)) for p in rows}
                            for h,item in list(blobs.items()):
                                if h not in keep:
                                    if isinstance(item,LocalRun):
                                        item.close()
                                    del blobs[h]
                            blobs.update((digest(encode(p)), wire) for p, wire in saved)
                        raw = data[slot]
                        piece, wire = seal(raw, "zlib1")
                        entries.append(
                            dict(
                                piece,
                                source=slot,
                                owner=slot,
                                attempt=1,
                                number=n,
                                task=digest(encode([i, n])),
                                input=digest(raw),
                                side=i,
                            )
                        )
                        blobs[digest(encode(entries[-1]))] = wire
                        counts[i] = n
                body = Result(src)
                stats, _ = native_owner(
                    engine, shape, split(request()), fetch, 8, 16, guard, body, work, disk_limit=cap
                )
                for item in blobs.values():
                    if isinstance(item,LocalRun):
                        item.close()
                self.assertEqual(stats["consumed"], len(entries))
                self.assertLessEqual(stats["peak_keys"], 8)
                self.assertLessEqual(stats["peak_scratch"], 16 * MIB)
                sizes.append(body.bytes)
            out = BytesIO()
            result = Result(out)
            finish(BIN, src, sizes, shape, result,disk_limit=cap)
            self.assertEqual(list(work.iterdir()), [])
            return out.getvalue(), result.summary()

    def test_original_parquet_against_duckdb(self):
        root = Path(os.environ["ZD_SCATTER_FIXTURES"])
        cases = json.loads((root / "staged.json").read_bytes())
        self.assertEqual(len(cases), 54)
        engine = Zero(BIN)
        fan = 2
        with TemporaryDirectory() as tmp:
            work = Path(tmp)
            cache = {}

            def route(name, case):
                if (name, case) not in cache:
                    pieces = []
                    for i in range(2):
                        path = root / f"{name}{i}.parquet"
                        partial = work / "result"
                        proc, manifest = engine.partial(case.sql, [path], 8, 16, work)
                        with proc, partial.open("xb") as out:
                            proc.send(manifest)
                            proc.end()
                            while buf := proc.read(65536):
                                out.write(buf)
                            engine.stats(proc.complete(), 1, 8, 16)
                        receipt = dict(
                            size=partial.stat().st_size,
                            sha=digest(partial.read_bytes()),
                        )
                        pieces.append(
                            dict(partition(BIN, partial, receipt, fan, True, guard))
                        )
                        partial.unlink()
                    cache[name, case] = pieces
                return cache[name, case]

            for row in cases:
                with self.subTest(sql=row["sql"]):
                    shape = bind(BIN, row["sql"], tmp)
                    sides = [
                        route(
                            "u" if side and shape.two_tables else "t", shape.case(side)
                        )
                        for side in range(len(shape.sources))
                    ]
                    _, answer = self.execute(sides, shape, fan=fan, batches=1)
                    self.assertEqual(answer, row["answer"])
                    _, disk_answer = self.execute(sides, shape, fan=fan, batches=1,external=True)
                    self.assertEqual(disk_answer, row["answer"])
            self.assertEqual(list(work.iterdir()), [])

    def products(self, sides, *, k, fan, batches):
        shape = Shape(14 if len(sides) == 1 else 15, -3, -3, k)
        items = [
            [[maps(data, slot, fan) for slot in range(fan)] for data in side]
            for side in sides
        ]
        out, _ = self.execute(items, shape, fan=fan, batches=batches)
        left, right = (sum(s, Counter()) for s in (sides[0], sides[-1]))
        expected = rank(
            [(n, v * right[n]) for n, v in left.items() if n is not None and right[n]]
        )
        self.assertEqual(out, csv(expected[:k] if k else expected))

    def test_late_winner_and_empty(self):
        # Every individual batch is won by a different key. The winner
        # must be determined after the last multiplication.
        all_runs = [Counter({n: 8, 42: 5, None: 1000}) for n in range(12)]
        for fan in (2, 4):
            for width in (1, 4, 12, 13):
                self.products([all_runs], k=1, fan=fan, batches=width)
                self.products([all_runs, []], k=1, fan=fan, batches=width)
                self.products([[], all_runs], k=1, fan=fan, batches=width)

    def test_old_task_boundary_and_both_inputs(self):
        # Cross the former stop with 1,025 tasks per side. Most tasks do
        # not contribute on both owners. A last task changes the ranking.
        a = [Counter({i % 23: 2, 41: 1, None: 3}) for i in range(1024)]
        b = [Counter({i % 31: 4, 41: 2, None: 3}) for i in range(1024)]
        a.append(Counter({-500: 4096}))
        b.append(Counter({-500: 8192}))
        for width in (256, 1024):
            self.products([a], k=1, fan=2, batches=width)
            self.products([a, b], k=0, fan=2, batches=width)

    def test_ties_and_spill(self):
        rng = Random(716)
        for width in (1, 3, 5, 64):
            sides = [
                [
                    Counter(
                        {
                            **{
                                rng.randrange(-250, 250): rng.randint(1, 7)
                                for _ in range(170)
                            },
                            -(1 << 31): 80,
                            (1 << 31) - 1: 80,
                            None: 90,
                        }
                    )
                    for _ in range(length)
                ]
                for length in (5, 3)
            ]
            for k in (0, 1, 7, 1000):
                self.products(sides, k=k, fan=4, batches=width)


if __name__ == "__main__":
    main()
