"""Exercise framing, checked arithmetic and finalization in the real ARM64 gatherer."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from struct import pack

from native import Native, counted

BIN = Path(os.environ["ZD_SCATTER_BIN"])
WITNESS = counted([BIN / "empty.parquet"])
U64 = (1 << 64) - 1
MIN, MAX = -(1 << 127), (1 << 127) - 1
GROUP = "SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=7 GROUP BY 1 ORDER BY 2 DESC,1"
SCALAR = "SELECT COUNT(*),SUM(value_count) FROM t WHERE feature_id=7"


def pair(a, b):
    return pack("<QQ", a, b)


def scalar(rows=1, valid=1, total=1):
    return pair(1, 0) + pair(rows, valid) + pair(total & U64, (total >> 64) & U64)


def grouped(*items, nulls=0):
    return pair(2, len(items)) + pair(nulls, 0) + pair(0, 0) + b"".join(pack("<qQ", *p) for p in items)


def frame(n, raw):
    return pair(n, len(raw)) + raw


def query(*rows):
    return b"".join(frame(i + 1, r) for i, r in enumerate(rows)) + pair(0, len(rows))


class Wire(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)

    def args(self, sql, cap=10, scratch=3):
        return [BIN / "gather", "--sql", sql, str(cap), str(scratch), self.work, "1"]

    def check(self, sql, raw, expected=None, *, witness=WITNESS, **opts):
        proc = subprocess.run(
            self.args(sql, **opts), input=witness + raw, capture_output=True, check=False, timeout=12
        )
        if expected is None:
            self.assertGreater(proc.returncode, 0, "should reject without signal")
            self.assertEqual(proc.stdout, b"")
        else:
            self.assertEqual(proc.returncode, 0, (proc.stderr, raw[:128]))
            self.assertEqual(proc.stdout, expected)
        self.assertEqual(list(self.work.iterdir()), [])

    def test_empty_and_exact_eof(self):
        self.check(GROUP, query(), b"")
        self.check(SCALAR, query(), b"0,NULL\n")
        self.check(SCALAR, query(scalar(4, 0, 0), scalar(2, 0, 0)), b"6,NULL\n")
        self.check(GROUP, query(grouped(), grouped(nulls=2)), b"NULL,2\n")
        self.check(
            GROUP, query(grouped((2, 1)), grouped((-2, 1), (2, 1), nulls=1)), b"2,2\n-2,1\nNULL,1\n"
        )
        for sql in (GROUP, SCALAR):
            for msg in (
                b"",
                pair(0, 1),
                pair(0, 0) + b"\0",
                pair(0, 0) * 2,
                frame(2, scalar()),
                frame(1, scalar()) + pair(0, 0),
                frame(1, scalar()) * 2 + pair(0, 2),
            ):
                with self.subTest(sql=sql, msg=msg):
                    self.check(sql, msg)
            self.check(sql, query(), witness=counted([BIN / "empty.parquet"] * 2))

    def test_reject_every_truncation(self):
        message = query(grouped((-12, 3), (30, 2), nulls=8))
        for i in range(len(message)):
            with self.subTest(length=i):
                self.check(GROUP, message[:i])

    def test_group_memory_and_byte_guard(self):
        # Set an address-space limit in a disposable process before exec.
        # This catches the old 1,284 MiB reservation even on hosts with
        # permissive memory overcommit. Neither limit is an RSS prediction.
        limit = (
            "import os, resource, sys; "
            "resource.setrlimit(resource.RLIMIT_AS, (int(sys.argv[1])<<20,)*2); "
            "os.execv(sys.argv[2],sys.argv[2:])"
        )
        root = Path(os.environ["ZD_SCATTER_FIXTURES"])
        path = min((root / "first/data").iterdir(), key=lambda f: f.stat().st_size)
        wrong = counted([root / "strings.parquet"])
        for program in ("partial", "gather"):
            cmd = self.args(GROUP)
            cmd[0] = BIN / program
            data = counted([path]) if program == "partial" else WITNESS + query(grouped((13, 9)))
            control = subprocess.run(cmd, input=data, capture_output=True, timeout=10, check=True)
            self.assertTrue(control.stdout)
            for mib, body, good in (
                (768, data, True),
                (512, data, False),
                (2048, wrong + (query() if program == "gather" else b""), False),
            ):
                with self.subTest(binary=program, mib=mib):
                    result = subprocess.run(
                        [sys.executable, "-B", "-S", "-c", limit, str(mib), *cmd],
                        input=body,
                        capture_output=True,
                        check=False,
                        timeout=10,
                    )
                    self.assertEqual(result.returncode, 0 if good else 2)
                    self.assertEqual(result.stdout, control.stdout if good else b"")
                    self.assertEqual(list(self.work.iterdir()), [])

    def test_malformed_body(self):
        for body in (
            grouped(),
            scalar() + b"!",
            pair(1, 1) + scalar()[16:],
            scalar(4, 5, 0),
            scalar(0, 0, 1),
            scalar(1, 0, -1),
        ):
            self.check(SCALAR, query(body))
        for body in (
            scalar(),
            grouped() + b"!",
            grouped((1, 0)),
            grouped((1, 1), (1, 1)),
            grouped((3, 1), (-1, 1)),
            grouped()[:-16] + pair(1, 0),
            pair(2, U64) + grouped()[16:],
            pair(2, 0) + pair(1, 1) + pair(0, 0),
        ):
            self.check(GROUP, query(body))
        for n in (0, 16, 47, 49, 64, U64 - 15, U64):
            self.check(GROUP, pair(1, n) + grouped() + pair(0, 1))
        self.check(SCALAR, pair(1, U64) + scalar() + pair(0, 1))

    def test_overflow_and_signed_carry(self):
        for a, b in ((U64, 1), (-1, 1), (-2, -3), (MAX - 1, 1), (MIN + 1, -1)):
            with self.subTest(a=a, b=b):
                self.check(SCALAR, query(scalar(total=a), scalar(total=b)), f"2,{a + b}\n".encode())
        self.check(SCALAR, query(scalar(total=MAX), scalar()))
        self.check(SCALAR, query(scalar(total=MIN), scalar(total=-1)))
        self.check(SCALAR, query(scalar(rows=U64), scalar()))
        self.check(GROUP, query(grouped(nulls=U64), grouped(nulls=1)))
        self.check(GROUP, query(grouped((8, U64)), grouped((8, 1))))
        self.check(GROUP, query(grouped((8, U64)), grouped((9, 2)), grouped((8, 1))), cap=1)

    def test_refill_and_final_ranking(self):
        large = grouped(*[(i - 3000, 1) for i in range(6000)])
        tail = grouped((-3000, 1), (2019, 2), nulls=1)
        expected = b"2019,3\n-3000,2\n-2999,1\n"
        self.check(GROUP + " LIMIT 3", query(large, tail), expected, cap=91)
        self.check(GROUP + " LIMIT 3", query(large, tail), cap=91, scratch=0)

    def test_arbitrary_pipe_boundaries(self):
        message = WITNESS + query(grouped((-2147483648, 7), (2147483647, 3)), grouped((0, 8), nulls=3))
        for n in (1, 7, 15, 16, 17, 31, 48, 64):
            with self.subTest(chunk=n), Native(self.args(GROUP)) as proc:
                for i in range(0, len(message), n):
                    proc.send(message[i : i + n])
                proc.end()
                raw = bytearray()
                while chunk := proc.read(23):
                    raw.extend(chunk)
                proc.complete()
                self.assertEqual(raw, b"0,8\n-2147483648,7\n2147483647,3\nNULL,3\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
