"""Differential checks against the native, hand-written ARM64 exchange."""

import os
from pathlib import Path
from random import Random
from struct import pack
from subprocess import run
from tempfile import TemporaryFile
from unittest import TestCase, main

from test_wire import grouped

ROUTE = Path(os.environ["ZD_SCATTER_BIN"]) / "route"
MAX = (1 << 64) - 1


def head(mode, fan, k=0, sizes=()):
    return pack("<8Q", mode, fan, k, 0, *sizes, *([0] * (4 - len(sizes))))


def owner(key, fan):
    return 0 if key is None else (((key * 0x9E3779B97F4A7C15) & MAX) >> 62) & (fan - 1)


def line(key, n):
    return f"{'NULL' if key is None else key},{n}\n".encode()


def frame(data):
    return pack("<Q", len(data)) + data


def csv(items):
    return b"".join(line(k, n) for k, n in items)


def rank(items):
    return sorted(items, key=lambda p: (-p[1], p[0] is None, p[0]))


class Exchange(TestCase):
    def run_case(self, wire, expected=None):
        with TemporaryFile() as src:
            src.write(wire)
            src.flush()
            p = run([ROUTE], stdin=src, capture_output=True, timeout=4, check=False)
        self.assertEqual(
            p.returncode, 0 if expected is not None else 2, (wire[:120], p.stderr)
        )
        if expected is not None and p.stdout != expected:
            self.fail(
                str(
                    (
                        wire[:100],
                        len(wire),
                        len(expected),
                        len(p.stdout),
                        expected[:120],
                        p.stdout[:120],
                    )
                )
            )

    def test_native_property(self):
        rng = Random(1048577)
        for n in [0, 1, 20, 100, 32770]:
            keys = [-(1 << 31), -15, -1, 0, 17, (1 << 31) - 1]
            keys.extend(rng.randrange(-(1 << 31), 1 << 31) for _ in range(n))
            items = (
                [
                    (k, rng.choice([1, MAX, 2, 2, 2, 3, 4, 32767, 10**19]))
                    for k in sorted(set(keys))
                ]
                if n
                else []
            )
            nulls = 2 if n in (1, 20, 32770) else 0
            all_items = items + ([(None, nulls)] if nulls else [])
            for fan in (1, 2, 4):
                groups = [
                    [p for p in items if owner(p[0], fan) == i] for i in range(fan)
                ]
                self.run_case(
                    head(1, fan) + grouped(*items, nulls=nulls),
                    b"".join(
                        frame(grouped(*g, nulls=nulls if i == 0 else 0))
                        for i, g in enumerate(groups)
                    ),
                )
                rng.shuffle(all_items)
                by_key = [
                    [p for p in all_items if owner(p[0], fan) == i] for i in range(fan)
                ]
                self.run_case(
                    head(2, fan) + csv(all_items),
                    b"".join(frame(csv(g)) for g in by_key),
                )
                for limit in [0, 1, 10, 30]:
                    # Also exercise suppression of the tail of a longer stream.
                    data = [
                        csv(rank(group)[: limit or None] if limit != 1 else rank(group))
                        for group in by_key
                    ]
                    self.run_case(
                        head(3, fan, limit, list(map(len, data))) + b"".join(data),
                        csv(rank(all_items)[: limit or None]),
                    )

    def test_refusals(self):
        for msg in (
            b"",
            head(1, 2),
            head(1, 4) + grouped((0, 0)),
            head(1, 4) + grouped((1, 1), (1, 2)),
            head(1, 4) + grouped((1, 1), (-1, 2)),
            head(1, 4) + grouped((2**31, 1)),
            head(1, 4) + grouped((-(2**31) - 1, 2)),
            head(2, 2, 1),
            head(2, 4, 0, [1]),
            head(0, 1),
            head(4, 2),
            head(3, 0),
            head(3, 3),
            head(3, 5),
            head(3, 2, 0, [0, 0, 4]) + b"1,1\n",
            head(3, 4, 0, [MAX]),
            head(3, 4, 0, [0, 4]) + b"0,1\n",
            head(3, 2, 0, [4]) + b"0,1\nx",
        ):
            self.run_case(msg)
        for bad in (
            b"-0,2\n",
            b"NULL,0\n",
            b"NUll,2\n",
            b"1,\n",
            b",1\n",
            b"0,02\n",
            b"1,-1\n",
            b"1,1",
            b"01,1\n",
            b"1,18446744073709551616\n",
            b"0,92233720368547758080\n",
            b"2147483648,1\n",
            b"4294967296,1\n",
            b"-2147483649,2\n",
            b"1,1\n\n",
        ):
            self.run_case(head(2, 4) + bad)
            self.run_case(head(3, 1, 1, [len(bad)]) + bad)
        for bad in (b"1,1\n1,1\n", b"0,1\n2,3\n", b"NULL,3\n1,3\n", b"2,1\n1,1\n"):
            self.run_case(head(3, 1, 1, [len(bad)]) + bad)
        good = head(1, 4) + grouped((-42, MAX), nulls=11)
        for n in range(len(good)):
            self.run_case(good[:n])


if __name__ == "__main__":
    main(verbosity=2)
