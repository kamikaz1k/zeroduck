"""Run the disk-backed merge independently of temporary file routing."""

from collections import Counter
from random import Random
from struct import pack
from subprocess import run
from tempfile import TemporaryFile
from unittest import TestCase, main

from test_relations import source
from test_route import owner, rank, csv, frame
from test_wire import BIN, U64, grouped


def invoke(body, name="external"):
    with TemporaryFile() as src:
        src.write(body)
        src.flush()
        return run([BIN / name], stdin=src, capture_output=True, timeout=6, check=False)


class External(TestCase):
    def compare(self, body, expected):
        r = invoke(body)
        self.assertEqual(r.returncode, 2 if expected is None else 0, (body[:64], r.stderr))
        if expected is not None:
            self.assertEqual((len(r.stdout), r.stdout), (len(expected), expected))

    def test_sorted_streams(self):
        rng = Random(967)
        # Distinct values, ties, uneven lists, NULL-only and empty streams.
        for count in [0, 1, 2, 3, 7, 8, 64, 1152]:
            frames, counts = [], Counter()
            nulls = 0
            for i in range(count):
                keys = set(rng.sample(range(-20000, 20000), rng.randrange(25)))
                if i % 9 == 0:
                    keys.update((-(2**31), -1, 2**31 - 1))
                if i % 13 == 12:
                    keys.clear()
                entries = [(k, rng.randrange(1, 1000)) for k in sorted(keys)]
                counts.update(dict(entries))
                nulls += i
                frames.append(frame(grouped(*entries, nulls=i)))
            data = pack("<8Q", 12, 1, 0, 0, count, 0, 0, 0) + b"".join(frames)
            want = grouped(*sorted(counts.items()), nulls=nulls)
            self.compare(data, want[48:] + want[:48])
        for n in (4095, 4096, 4097, 32768):
            raw = grouped(*[(i, 1) for i in range(n)], nulls=U64)
            head = pack("<8Q", 12, 1, 0, 0, 1, 0, 0, 0)
            self.compare(head + frame(raw), raw[48:] + raw[:48])

    def test_streamed_answers(self):
        def merge(style, limit, frames):
            return pack("<8Q", 12, 1, limit, style, len(frames), 0, 0, 0) + b"".join(
                map(frame, frames)
            )

        for n in (0, 1, 2, 7, 1152):
            counts = Counter()
            streams = []
            nulls = 0
            for i in range(n):
                keys = sorted({-2147483648, 2147483647, *range(-15000 + i, 15000, max(n, 1))})
                pairs = [(k, 1 + (i + 4) % 31) for k in keys]
                counts.update(dict(pairs))
                nulls += i
                streams.append(grouped(*pairs, nulls=i))
            rows = sorted(counts.items()) + ([(None, nulls)] if nulls else [])
            self.compare(merge(1, 0, streams), f"{len(counts)}\n".encode())
            for limit in (0, 1, 31000):
                self.compare(merge(2, limit, streams), csv(rows[: limit or None]))
        self.compare(merge(2, 0, [grouped(nulls=U64)]), csv([(None, U64)]))
        self.compare(merge(1, 1, [grouped()]), None)
        # Overflow on a key past LIMIT must invalidate the entire attempt.
        frames = [grouped((-2, 1), (5, U64)), grouped((5, 1))]
        for style, limit in [(0, 0), (1, 0), (2, 0), (2, 1)]:
            self.compare(merge(style, limit, frames), None)

    def test_sorted_rejections(self):
        one = pack("<8Q", 12, 1, 0, 0, 1, 0, 0, 0)
        two = pack("<8Q", 12, 1, 0, 0, 2, 0, 0, 0)
        raw = grouped((-2, 1), (0, 2), nulls=1)
        for bad in (
            raw[:47],
            raw[:-1],
            raw + b"x",
            grouped((0, 0)),
            grouped((2**31, 7)),
            grouped((4, 1), (4, 2)),
            grouped((3, 2), (1, 1)),
        ):
            self.compare(one + frame(bad), None)
        for i in range(8):
            words = [12, 1, 0, 0, 1, 0, 0, 0]
            words[i] = [13, 2, 1, 3, 1153, 1, 1, 1][i]
            self.compare(pack("<8Q", *words) + frame(raw), None)
        self.compare(one + frame(raw) + b"x", None)
        self.compare(one + pack("<Q", U64), None)
        self.compare(two + frame(raw), None)
        self.compare(two + frame(raw) + frame(grouped(nulls=U64)), None)
        self.compare(two + frame(raw) + frame(grouped((-2, U64))), None)
        # Check the frame limit even if all the inputs have zero keys.
        self.compare(pack("<8Q", 12, 1, 0, 0, 1153, 0, 0, 0) + frame(grouped()) * 1153, None)

    def test_product_pages(self):
        for n in (0, 1, 4095, 4096, 4097, 8192, 18137):
            pairs = [(i - 25, i % 15 + 1) for i in range(n)]
            data = grouped(*pairs, nulls=51)
            squared = grouped(*[(k, v * v) for k, v in pairs])
            # The only difference is that the header follows the last pair.
            for mode, bodies in [(11, [data]), (6, [data, data])]:
                self.compare(source(mode, 1, 0, 2, bodies), squared[48:] + squared[:48])

    def test_rank_order(self):
        counts = rank([(i, (i * i % 73) + 1) for i in range(-8001, 8432)] + [(None, 30)])
        for fan in (1, 2, 4):
            parts = [csv([p for p in counts if owner(p[0], fan) == i]) for i in range(fan)]
            for k in [0, 1, 7500]:
                self.compare(source(3, fan, k, 3, parts), csv(counts[: k or None]))
        for bad in [b"3,5\n4,6\n", b"1,5\n0,5\n", b"3,5\n3,5\n", b"1,1\n2,0\n"]:
            self.compare(source(3, 1, 1, 3, [bad]), None)

    def test_key_order(self):
        items = [(-2147483648, 1), (-5, 11000), (0, 3), (2147483647, 5), (None, 1)]
        for fan in [1, 2, 4]:
            parts = [csv([p for p in items if owner(p[0], fan) == i]) for i in range(fan)]
            for style in [0, 1, 2]:
                for limit in [0, 5]:
                    body = source(3, fan, limit, style, parts)
                    expected = invoke(body, "relations")
                    self.assertEqual(expected.returncode, 0)
                    self.compare(body, expected.stdout)

    def test_checked_operands(self):
        a = grouped((-9, 2), (0, 3), (19, 7), nulls=100)
        b = grouped((0, 7), (19, 5), (29, 7), nulls=3)
        for mode in [4, 5, 6, 7, 10, 11]:
            for style in [0, 1]:
                data = source(mode, 1, 0, style, [a, b] if mode in (5, 6) else [a])
                saved = invoke(data, "relations")
                self.compare(data, saved.stdout if saved.returncode == 0 else None)
        self.compare(source(8, 2, 0, 0, [b"12\n", b"15\n"]), b"27\n")
        self.compare(source(9, 1, 0, 0, [b"SELECT"]), None)
        for mode in (4, 5, 6, 7, 8, 10, 11):
            self.compare(source(mode, 1, 0, 3, [a]), None)
        self.compare(source(11, 1, 0, 2, [grouped((5, U64))]), None)
        self.compare(source(6, 1, 0, 2, [a, b[:-1]]), None)

    def test_large_input_boundary(self):
        # A sparse 512 MiB plus one file must fail before mapping or writing.
        with TemporaryFile() as src:
            src.write(source(3, 1, 0, 1, [b"1,1\n"]))
            src.truncate((512 << 20) + 1)
            r = run(
                [BIN / "external"],
                stdin=src,
                capture_output=True,
                timeout=6,
                check=False,
            )
            self.assertEqual((r.returncode, r.stdout), (2, b""))


if __name__ == "__main__":
    main()
