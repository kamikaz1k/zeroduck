"""Reference tests for signed-key consolidation, ordered output and join multiplicity."""

from collections import Counter
from pathlib import Path
from random import Random
from struct import pack
from subprocess import run
from tempfile import TemporaryDirectory, TemporaryFile
from unittest import TestCase, main

from test_route import csv, owner
from test_wire import BIN, GROUP, U64, WITNESS, grouped, query, scalar


def source(mode=3, fan=4, k=0, style=0, bodies=()):
    header = pack(
        "<8Q",
        mode,
        fan,
        k,
        style,
        *[len(x) for x in bodies],
        *([0] * (4 - len(bodies))),
    )
    return header + b"".join(bodies)


class Relations(TestCase):
    def verify(self, raw, expected=None):
        with TemporaryFile() as f:
            f.write(raw)
            f.flush()
            r = run(
                [BIN / "relations"],
                stdin=f,
                capture_output=True,
                timeout=4,
                check=False,
            )
        self.assertEqual(
            r.returncode, 0 if expected is not None else 2, (raw[:120], r.stderr)
        )
        if expected is not None and expected != r.stdout:
            self.fail(str((r.stdout[:90], expected[:90], len(r.stdout), len(expected))))

    def test_sorted_keys(self):
        for fan in (1, 2, 4):
            data = [
                (-(2**31), 3),
                (-5, 2),
                (0, 6),
                (1, 11000),
                (2**31 - 1, 4),
                (None, 7),
            ]
            parts = [
                csv([v for v in data if owner(v[0], fan) == i]) for i in range(fan)
            ]
            for k in (0, 1, 4, 5, 100):
                for style in (0, 1, 2):
                    if not style:
                        expected = csv(data[: k or None])
                    else:
                        out = [
                            f"{'NULL' if key is None else key}\n".encode()
                            for key, c in data
                            for _ in range(c if style == 2 else 1)
                        ]
                        expected = b"".join(out[: k or None])
                    self.verify(source(3, fan, k, style, parts), expected)
        for raw in (b"1,2\n1,1\n", b"0,2\n-1,3\n", b"NULL,1\n2,4\n"):
            self.verify(source(3, 1, 1, 1, [raw]))
        self.verify(source(3, 1, 0, 3, [b"0,1\n"]))

    def test_merge_join_and_nulls(self):
        x = grouped((-(2**31), 3), (-7, 4), (2, 5), (4, 18), nulls=9)
        y = grouped((-10, 6), (-7, 2), (4, 100), (2**31 - 1, 11), nulls=7)
        for b in (grouped(), grouped(nulls=4)):
            self.verify(source(4, 1, bodies=[b]), b"0\n")
            self.verify(source(5, 1, bodies=[x, b]), b"0\n")
            self.verify(source(6, 1, bodies=[b, y]), b"")
        self.verify(source(4, 1, bodies=[x]), b"4\n")
        self.verify(source(5, 1, bodies=[x, y]), b"1808\n")
        self.verify(source(6, 1, bodies=[x, y]), b"-7,8\n4,1800\n")
        self.verify(source(6, 1, k=1, bodies=[x, y]), b"-7,8\n")
        self.verify(
            source(7, 1, bodies=[x]), b"-2147483648,3\n-7,4\n2,5\n4,18\nNULL,9\n"
        )
        self.verify(source(7, 1, k=2, bodies=[x]), b"-2147483648,3\n-7,4\n")
        self.verify(
            source(7, 1, bodies=[grouped((2**31 - 1, U64))]),
            f"{2**31 - 1},{U64}\n".encode(),
        )

    def test_owner_errors(self):
        for b in (
            grouped((1, 1), (0, 1)),
            grouped((1, 0)),
            grouped((2**31, 1)),
            grouped((1, 1))[:-1],
            b"",
        ):
            for m in (4, 7):
                self.verify(source(m, 1, k=1, bodies=[b]))
        for m in (5, 6):
            self.verify(source(m, 1, bodies=[grouped((1, U64)), grouped((1, 2))]))
        self.verify(
            source(5, 1, bodies=[grouped((1, U64), (2, 1)), grouped((1, 1), (2, 1))])
        )

    def test_identical_self_join_input(self):
        x = grouped((-1, 30), (1, 5), (9, 6), nulls=9)
        self.verify(source(10, 1, bodies=[x]), b"961\n")
        self.verify(source(11, 1, bodies=[x]), b"-1,900\n1,25\n9,36\n")
        self.verify(source(11, 1, k=1, bodies=[x]), b"-1,900\n")
        self.verify(source(10, 1, bodies=[grouped(nulls=4)]), b"0\n")
        self.verify(source(11, 1, bodies=[grouped(nulls=4)]), b"")
        for mode in (10, 11):
            self.verify(source(mode, 1, bodies=[x, x]))
            self.verify(source(mode, 1, bodies=[grouped((0, 1 << 32))]))
            self.verify(source(mode, 1, bodies=[x[:-1]]))
        self.verify(source(12, 1, bodies=[x]))

    def test_cross_owner_bags(self):
        # Generate the reference from the two complete bags. The workers see
        # only their own signed keys. Compare multiplicity and order separately.
        rng = Random(190018)
        for fan in (1, 2, 4):
            for n in (1, 700, 33001):
                a = {k: rng.randrange(1, 7) for k in rng.sample(range(-n, n + 1), n)}
                b = {k: rng.randrange(1, 11) for k in rng.sample(range(-n, n + 1), n)}
                for key in (-(2**31), 2**31 - 1):
                    a[key] = 3
                    b[key] = 5
                a[0] = 39337
                b[0] = 4
                joint = sorted((k, a[k] * b[k]) for k in a.keys() & b.keys())
                left = sorted(a.items()) + [(None, 20)]
                joined = []
                unique = []
                totals = []
                for slot in range(fan):

                    def bag(counts, nulls, fan=fan, slot=slot):
                        return grouped(
                            *sorted(
                                (k, v)
                                for k, v in counts.items()
                                if owner(k, fan) == slot
                            ),
                            nulls=nulls if slot == 0 else 0,
                        )

                    pair = [bag(a, 20), bag(b, 30)]
                    rows = [p for p in joint if owner(p[0], fan) == slot]
                    joined.append(csv(rows))
                    totals.append(f"{sum(c for k, c in rows)}\n".encode())
                    self.verify(source(6, 1, bodies=pair), joined[-1])
                    self.verify(source(5, 1, bodies=pair), totals[-1])
                    own = [p for p in left if owner(p[0], fan) == slot]
                    unique.append(csv(own))
                    self.verify(source(7, 1, bodies=pair[:1]), unique[-1])
                    self.verify(
                        source(4, 1, bodies=pair[:1]),
                        f"{len(own) - int(slot == 0)}\n".encode(),
                    )
                self.verify(
                    source(8, fan, bodies=totals),
                    f"{sum(v for k, v in joint)}\n".encode(),
                )
                self.verify(source(3, fan, 0, 0, joined), csv(joint))
                self.verify(source(3, fan, 9, 0, joined), csv(joint[:9]))
                self.verify(
                    source(3, fan, 0, 1, unique),
                    b"".join(f"{k}\n".encode() for k in sorted(a)) + b"NULL\n",
                )
                expanded = (
                    b"".join(f"{k}\n".encode() * v for k, v in sorted(a.items()))
                    + b"NULL\n" * 20
                )
                self.verify(source(3, fan, 0, 2, unique), expanded)

    def test_wrong_owner_and_trailing_corruption(self):
        for fan in (2, 4):
            parts = [b""] * fan
            parts[1] = b"0,1\n"
            for style in range(3):
                self.verify(source(3, fan, 1, style, parts))
                parts[0] = b"0,1\n"
                self.verify(source(3, fan, 1, style, parts))
        for mode in (5, 6):
            self.verify(
                source(
                    mode,
                    1,
                    k=1,
                    bodies=[grouped((0, 1)), grouped((0, 1), (4, 3), (2, 1))],
                )
            )
            self.verify(source(mode, 1, bodies=[grouped(), grouped((1, 0))]))

    def test_scalar_reduction(self):
        self.verify(
            source(8, 4, bodies=[b"1234\n", b"5\n", b"11\n", b"0\n"]), b"1250\n"
        )
        self.verify(source(8, 1, bodies=[f"{U64}\n".encode()]), f"{U64}\n".encode())
        for v in (
            b"",
            b"\n",
            b"12",
            b"23\n4\n",
            b"0\x00",
            b"01\n",
            b"-1\n",
            f"{U64 + 1}\n".encode(),
        ):
            self.verify(source(8, 1, bodies=[v]))
        self.verify(source(8, 2, bodies=[f"{U64}\n".encode(), b"1\n"]))

    def test_bind_queries(self):
        tail = " from t a join t b on a.cell_id=b.cell_id where a.feature_id=-2147483648 and b.feature_id=3"
        other = tail.replace("join t", "join U")
        for sql, mode, a, b, k in [
            (
                "SELECT a.cell_id,COUNT(*) n"
                + other
                + " group by 1 order by 1 limit 9",
                6,
                -(2**31),
                3,
                9,
            ),
            ("SELECT count(*)" + other, 7, -(2**31), 3, 0),
            ("SELECT COUNT(DISTINCT cell_id) FROM t WHERE feature_id=-1", 1, -1, 0, 0),
            (
                "select DiStInCt cell_ID from T where feature_id = 2147483647 ORDER by 1; ",
                2,
                2**31 - 1,
                0,
                0,
            ),
            (
                "SELECT CELL_ID FROM t WHERE feature_id=0 order by 1\nlimit 12",
                3,
                0,
                0,
                12,
            ),
            (
                "select a.cell_id,count(*) n" + tail + " group by 1 order by 1 limit 2",
                4,
                -(2**31),
                3,
                2,
            ),
            ("select count(*)" + tail, 5, -(2**31), 3, 0),
        ]:
            with self.subTest(mode=mode):
                self.verify(
                    source(9, 1, bodies=[sql.encode()]), pack("<4q", mode, a, b, k)
                )

    def test_project_and_count_join_keys(self):
        for table, delta in (("t", 0), ("u", 1)):
            join = f" FROM t a JOIN {table} b ON a.cell_id=b.cell_id WHERE a.feature_id=-33 AND b.feature_id=0"
            for op, field, k in (
                (8, "a.cell_id", 22),
                (10, "DISTINCT a.cell_id", 1),
                (12, "count(distinct a.cell_id)", 0),
            ):
                sql = "SELECT " + field + join + (f" ORDER BY 1 LIMIT {k}" if k else "")
                self.verify(
                    source(9, 1, bodies=[sql.encode()]),
                    pack("<4q", op + delta, -33, 0, k),
                )
                self.verify(source(9, 1, bodies=[(sql + " LIMIT 1").encode()]))
                self.verify(
                    source(
                        9,
                        1,
                        bodies=[sql.replace("a.cell_id=", "a.feature_id=").encode()],
                    )
                )
        a = grouped((-5, U64), (4, 7), (10, 1), nulls=9)
        b = grouped((-5, 2), (4, 1), (9, 4), nulls=1)
        # DISTINCT must never multiply U64 by two, even speculatively.
        self.verify(source(5, 1, style=1, bodies=[a, b]), b"2\n")
        self.verify(source(6, 1, style=1, bodies=[a, b]), b"-5,1\n4,1\n")
        self.verify(source(10, 1, style=1, bodies=[a]), b"3\n")
        self.verify(source(11, 1, 2, 1, [a]), b"-5,1\n4,1\n")
        self.verify(source(5, 1, style=1, bodies=[grouped(nulls=123), b]), b"0\n")
        self.verify(source(6, 1, style=0, bodies=[a, b]))
        self.verify(source(6, 1, style=2, bodies=[a, b]))
        self.verify(source(4, 1, style=1, bodies=[a]))
        self.verify(source(7, 1, style=1, bodies=[a]))

    def test_independent_join_columns(self):
        for column, flag in [("cell_id", 0), ("vAlUe_CoUnT", 16)]:
            for projection, op in [
                (f"COUNT(DISTINCT {column})", 1),
                (f"DISTINCT {column}", 2),
                (column, 3),
            ]:
                text = f"SELECT {projection} FROM t WHERE feature_id=9"
                if op > 1:
                    text += " ORDER BY 1"
                self.verify(
                    source(9, 1, bodies=[text.encode()]),
                    pack("<4q", flag + op, 9, 0, 0),
                )
            for other, extra in [("cell_id", 0), ("value_count", 32)]:
                for table, delta in [("t", 0), ("u", 1)]:
                    suffix = f" FROM t a JOIN {table} b ON a.{column}=b.{other} WHERE a.feature_id=7 AND b.feature_id=7"
                    for projection, op in [
                        (f"a.{column},COUNT(*) n", 4 + 2 * delta),
                        ("COUNT(*)", 5 + 2 * delta),
                        (f"a.{column}", 8 + delta),
                        (f"DISTINCT a.{column}", 10 + delta),
                        (f"COUNT(DISTINCT a.{column})", 12 + delta),
                    ]:
                        text = f"SELECT {projection}" + suffix
                        if op in (4, 6):
                            text += " GROUP BY 1"
                        if op in (4, 6, 8, 9, 10, 11):
                            text += " ORDER BY 1"
                        self.verify(
                            source(9, 1, bodies=[text.encode()]),
                            pack("<4q", flag + extra + op, 7, 7, 0),
                        )
                        if projection != "COUNT(*)":
                            wrong = "cell_id" if flag else "value_count"
                            self.verify(
                                source(
                                    9,
                                    1,
                                    bodies=[text.replace(column, wrong, 1).encode()],
                                )
                            )
                    for wrong in (
                        "b.no_such_column",
                        "b.feature_id",
                        "a.value_count",
                        "value_count",
                    ):
                        bad = "SELECT COUNT(*)" + suffix.replace("b." + other, wrong, 1)
                        self.verify(source(9, 1, bodies=[bad.encode()]))

    def test_ranked_products(self):
        # Product buffers are bounded by the complete left body, including
        # a shared input, a NULL-only intersection and more than 64 KiB.
        for count in (0, 1, 17, 4096, 8195):
            a = [(i - 8000, i + 1) for i in range(count)]
            b = [(i - 8000, 10000 - i) for i in range(0, count, 2)]
            left = grouped(*a, nulls=8)
            right = grouped(*b, nulls=10)
            expected = grouped(*[(k, a[2 * j][1] * v) for j, (k, v) in enumerate(b)])
            self.verify(source(6, 1, style=2, bodies=[left, right]), expected)
            self.verify(
                source(11, 1, style=2, bodies=[left]),
                grouped(*[(k, n * n) for k, n in a]),
            )
        a = grouped((0, U64))
        self.verify(source(6, 1, style=2, bodies=[a, grouped((0, 1))]), a)
        self.verify(source(6, 1, style=2, bodies=[a, grouped((0, 2))]))
        self.verify(source(6, 1, k=1, style=2, bodies=[a, a]))
        self.verify(source(11, 1, k=1, style=2, bodies=[grouped((0, 1))]))
        for mode in (4, 5, 7, 8, 9, 10):
            self.verify(source(mode, 1, style=2, bodies=[a]))
        for style in (1, 2):
            self.verify(source(9, 1, style=style, bodies=[GROUP.encode()]))
        for a, af in [("cell_id", 0), ("value_count", 16)]:
            for b, bf in [("cell_id", 0), ("value_count", 32)]:
                for table, op in [("t", 14), ("u", 15)]:
                    sql = f"SELECT a.{a},COUNT(*) n FROM t a JOIN {table} b ON a.{a}=b.{b} WHERE a.feature_id=-1 AND b.feature_id=8 GROUP BY 1 ORDER BY "
                    for order, k in [("2 DESC,1", 0), ("n desc, 1 LIMIT 5", 5)]:
                        self.verify(
                            source(9, 1, bodies=[(sql + order).encode()]),
                            pack("<4q", op + af + bf, -1, 8, k),
                        )
                    for bad in (
                        "2 DESC",
                        "2 DESC,2",
                        "1 DESC,1",
                        "n,1",
                        "2 ASC,1",
                        "n DESC,1 DESC",
                    ):
                        self.verify(source(9, 1, bodies=[(sql + bad).encode()]))

    def test_unsupported_sql(self):
        for unknown in ("v", "tu", "u2", "u.b", "t.a"):
            bad = f"SELECT count(*) FROM t a JOIN {unknown} b ON a.cell_id=b.cell_id WHERE a.feature_id=1 AND b.feature_id=1"
            self.verify(source(9, 1, bodies=[bad.encode()]))
        self.verify(source(9, 1, bodies=[b"0," * 4096]))
        base = b"select cell_id from t where feature_id=1 order by 1"
        for sql in [
            b"",
            b"  ",
            b"x",
            base + b" limit 0",
            base + b" limit -1",
            base + b" limit 2147483648",
            base + b" DESC",
            base + b";SELECT 1",
            base + b" limit1",
            base + b";;",
            base + b"\x00",
            base.replace(b"=1", b"=-2147483649"),
            base.replace(b"=1", b"=01"),
            base.replace(b"cell_id", b"CELL\x7fID"),
            base.replace(b" by 1", b" by 2"),
            base.replace(b" where", b"where"),
            base.replace(b"=1", b"=-0"),
            base + b" " * 8192,
        ]:
            with self.subTest(query=sql[:80]):
                self.verify(source(9, 1, bodies=[sql]))


class Sorted(TestCase):
    def verify(self, data, expected=None, capacity=16, space=16):
        with TemporaryDirectory() as tmp:
            r = run(
                [BIN / "ordered", "--sql", GROUP, str(capacity), str(space), tmp, "1"],
                input=WITNESS + data,
                capture_output=True,
                check=False,
                timeout=10,
            )
            self.assertEqual(list(Path(tmp).iterdir()), [])
        if expected is None:
            self.assertGreater(r.returncode, 0)
        else:
            self.assertEqual(r.returncode, 0, r.stderr)
            if r.stdout != expected:
                self.fail(
                    str((r.stdout[:96], expected[:96], len(r.stdout), len(expected)))
                )
        return r.stderr

    def test_repeated_keys_across_spills(self):
        rng = Random(180018)
        for cap in (8, 256, 8192):
            total = Counter()
            parts = []
            for _ in range(17):
                keys = {
                    rng.choice([-(2**31), 2**31 - 1, 0, rng.randrange(-1000, 9000)])
                    for _ in range(350)
                }
                table = {k: rng.randint(1, 150) for k in keys}
                total.update(table)
                parts.append(grouped(*sorted(table.items()), nulls=7))
            self.verify(query(*parts), grouped(*sorted(total.items()), nulls=119), cap)

    def test_zero_and_null(self):
        self.verify(query(), grouped())
        self.verify(query(grouped(nulls=42)), grouped(nulls=42))
        self.verify(
            query(grouped((-(2**31), 1), (2**31 - 1, U64))),
            grouped((-(2**31), 1), (2**31 - 1, U64)),
        )

    def test_bad_data(self):
        pair = grouped((1, 1))
        for raw in [
            query(pair)[:-1],
            query(scalar()),
            query(pair) + b"\0",
            query(grouped((5, 2), (5, 3))),
            query(grouped((5, U64)), grouped((5, 1))),
            query(grouped(nulls=U64), grouped(nulls=1)),
        ]:
            self.verify(raw)
        self.verify(query(grouped(*[(i, 1) for i in range(1000)])), space=0)


if __name__ == "__main__":
    main()
