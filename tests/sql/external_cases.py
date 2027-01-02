"""Parquet transformations and independent, complete SQL result oracles for A07."""

import json
import random
import sys
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

N = 1 << 17
LOW, HIGH = -(1 << 63), (1 << 63) - 1


def cell(value):
    return "NULL" if value is None else str(value)


def canonical(rows):
    # JSON escapes delimiters and embedded newlines. Keep duplicate rows in the multiset.
    ordered = sorted(tuple(map(cell, row)) for row in rows)
    h = sha256()
    for row in ordered:
        h.update(json.dumps(row, separators=(",", ":")).encode() + b"\n")
    return {"sha": h.hexdigest(), "rows": len(ordered)}


def collision(i):
    # Pathological yet valid signed keys. All hit the same initial slot
    # in both banks. This is a capacity test, not a typical speed sample.
    target = i << 25
    value = ((target ^ (target >> 32)) * pow(0x9E3779B1, -1, 1 << 64)) % (1 << 64)
    value ^= value >> 32
    return value - (1 << 64) if value >> 63 else value


class Cases:
    def __init__(self, folder):
        self.root = folder
        self.cases = []
        self.files = {}

    def write(self, name, columns, codec, dictionary, rg, **options):
        import pyarrow as pa
        import pyarrow.parquet as pq

        path = self.root / (name + ".parquet")
        assert path.name not in self.files
        table = pa.table(columns)
        pq.write_table(
            table,
            path,
            row_group_size=rg,
            compression=codec,
            use_dictionary=dictionary,
            write_page_checksum=True,
            **options,
        )
        assert pq.read_table(path).equals(table)
        self.files[path.name] = dict(
            sha=sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size, rows=len(table)
        )
        return path.name

    def add(self, key, paths, sql, rows, order="", **spec):
        # Text IS NULL is outside the direct SQL dialect. Check these
        # against both references and require a refusal on both local paths.
        if "w IS NULL" in sql:
            spec["plan_limit"] = True
        self.cases.append(
            dict(key=key, paths=paths, sql="SELECT " + sql + ";", order=order, **canonical(rows), **spec)
        )

    def mixed(self):
        import pyarrow as pa

        rng = random.Random(78102)
        labels = [
            None,
            "",
            "a",
            "B",
            "missing?",
            'a,"b',
            "C\nD",
            "冰",
            "😀",
            "E" * 8,
            "E" * 9,
            "E" * 10,
            "E" * 16,
            "E" * 24,
            "e\u0301",
            "é",
            "zip",
        ]
        integers = [None, 0, 1, 2, 3, -7, -8, 4, LOW, HIGH, 1 << 32, -(1 << 32)]
        source = []
        for i in range(3719):
            k = rng.choice(integers)
            w = rng.choice(labels)
            m = None if k == -7 or w == "zip" or i % 9 == 0 else rng.choice(integers)
            source.append((k, w, m, None if i % 5 == 0 else i % 7))
        paths, observed = [], []
        for index, (codec, dictionary, rg) in enumerate(
            [("snappy", True, 1600), ("zstd", False, 431), ("none", True, 573)]
        ):
            part = source[index * 1200 : (index + 1) * 1200 + 119]
            if index % 2:
                part = part[::-1]
            columns = {
                k: pa.array(v, type=t)
                for (k, t), v in zip(
                    zip(("k", "w", "m", "flag"), (pa.int64(), pa.string(), pa.int64(), pa.int32())),
                    zip(*part),
                )
            }
            path = self.write(
                "mixed-" + str(index),
                columns,
                codec,
                dictionary,
                rg,
                data_page_version="2.0" if index == 2 else "1.0",
                data_page_size=1024,
            )
            paths.append(path)
            observed.extend(part)
            if index == 1:
                paths.append(path)
                observed.extend(part)
        for key, col, idx, where, take in [
            ("integers", "k", 0, "", lambda x: True),
            ("bytes", "w", 1, "", lambda x: True),
            ("range", "k", 0, " WHERE k BETWEEN -8 AND 3", lambda x: -8 <= x <= 3),
            ("integer-in", "k", 0, " WHERE k IN (-7,1,3)", lambda x: x in (-7, 1, 3)),
            ("text-in", "w", 1, " WHERE w IN ('a','zip','冰')", lambda x: x in ("a", "zip", "冰")),
            ("text-zero", "w", 1, " WHERE w = 'XYZ'", lambda x: False),
            ("empty", "k", 0, " WHERE k = 555", lambda x: False),
            ("int-null", "k", 0, " WHERE k IS NULL", lambda x: False),
            ("int-present", "k", 0, " WHERE k IS NOT NULL", lambda x: True),
            ("int-ends", "k", 0, f" WHERE k IN ({LOW},0,{HIGH},{LOW})", lambda x: x in (LOW, 0, HIGH)),
            (
                "exclusion",
                "k",
                0,
                " WHERE k BETWEEN -8 AND 2 AND k <> 0",
                lambda x: -8 <= x <= 2 and x != 0,
            ),
            ("prefix", "w", 1, " WHERE starts_with(w,'')", lambda x: True),
            ("substring", "w", 1, " WHERE contains(w,'E')", lambda x: "E" in x),
            ("byte-present", "w", 1, " WHERE w IS NOT NULL", lambda x: True),
            ("byte-null", "w", 1, " WHERE w IS NULL", lambda x: False),
        ]:
            n = len({r[idx] for r in observed if r[idx] is not None and take(r[idx])})
            self.add(key, paths, f"count(DISTINCT {col}) FROM t" + where, [(n,)])
        # Same truth set as exclusion, but three physical predicates exceed
        # the scalar binding contract before the execution policy is chosen.
        self.add(
            "three-comparisons",
            paths,
            "count(DISTINCT k) FROM t WHERE k >= -8 AND k <= 2 AND k <> 0",
            [(len({r[0] for r in observed if r[0] is not None and -8 <= r[0] <= 2 and r[0] != 0}),)],
            plan_limit=True,
        )
        for key, col, idx, where, take in [
            ("by-int", "k", 0, "", lambda k, w, m, f: True),
            ("by-null", "k", 0, " WHERE k IS NULL", lambda k, w, m, f: k is None),
            ("by-mask", "k", 0, " WHERE flag >= 3", lambda k, w, m, f: f is not None and f >= 3),
            (
                "by-multi",
                "k",
                0,
                " WHERE flag < 3 AND w <> 'a'",
                lambda k, w, m, f: f is not None and f < 3 and w is not None and w != "a",
            ),
            ("by-in", "k", 0, " WHERE k IN (-7, 0, 3)", lambda k, w, m, f: k in (-7, 0, 3)),
            ("by-byte", "w", 1, "", lambda k, w, m, f: True),
            ("by-independent", "w", 1, " WHERE flag >= 3", lambda k, w, m, f: f is not None and f >= 3),
            ("by-many", "w", 1, " WHERE w <> 'a'", lambda k, w, m, f: w is not None and w != "a"),
            (
                "by-filter",
                "w",
                1,
                " WHERE starts_with(w,'E')",
                lambda k, w, m, f: w and w.startswith("E"),
            ),
            (
                "by-two",
                "w",
                1,
                " WHERE k > 1 OR flag >= 3",
                lambda k, w, m, f: (k is not None and k > 1) or (f is not None and f >= 3),
            ),
            ("by-empty", "w", 1, " WHERE flag = 555", lambda *row: False),
            ("by-filter-zero", "w", 1, " WHERE w = ''", lambda k, w, m, f: w == ""),
            ("by-text-null", "w", 1, " WHERE w IS NULL", lambda k, w, m, f: w is None),
            ("by-text-present", "w", 1, " WHERE w IS NOT NULL", lambda k, w, m, f: w is not None),
            (
                "by-range",
                "k",
                0,
                " WHERE k BETWEEN -8 AND 2 AND k <> 0",
                lambda k, w, m, f: k is not None and -8 <= k <= 2 and k != 0,
            ),
            (
                "by-optional",
                "k",
                0,
                " WHERE k < -1 OR k IS NULL",
                lambda k, w, m, f: k is None or k < -1,
            ),
            (
                "by-disjunction",
                "w",
                1,
                " WHERE w IS NULL OR w = 'a' OR m IS NULL",
                lambda k, w, m, f: w in (None, "a") or m is None,
            ),
        ]:
            selected = [r for r in observed if take(*r)]
            groups = defaultdict(set)
            for row in selected:
                values = groups[row[idx]]
                if row[2] is not None:
                    values.add(row[2])
            tail = " FROM t" + where + " GROUP BY 1 ORDER BY n DESC"
            rows = [(k, len(v)) for k, v in groups.items()]
            if idx == 0:
                tail += ",1"
            self.add(
                key, paths, f"{col}, count(DISTINCT m) n" + tail, rows, "int" if idx == 0 else "count"
            )
            if idx:
                freq = Counter(row[1] for row in selected)
                self.add(key + "-freq", paths, "w, count(*) n" + tail, freq.items(), "count")
                if key == "by-byte":
                    text = "'0x' || hex(w)"
                    self.add(
                        "hex",
                        paths,
                        text + ", count(*) n" + tail,
                        [
                            (None if w is None else "0x" + w.encode().hex().upper(), n)
                            for w, n in freq.items()
                        ],
                        "count",
                    )
        freq = Counter((r[0], r[1]) for r in observed if r[1] and r[1].startswith("E"))
        assert len(freq) <= 64
        self.add(
            "composite",
            paths,
            "k, w, count(*) n FROM t WHERE starts_with(w,'E') GROUP BY 1,2 ORDER BY n DESC LIMIT 64",
            [(k, w, n) for (k, w), n in freq.items()],
            "count",
        )
        predicate = " WHERE k >= 0 AND starts_with(w,'E') GROUP BY 1 ORDER BY n DESC"
        freq = Counter(
            w for k, w, _, _ in observed if k is not None and k >= 0 and w and w.startswith("E")
        )
        self.add("masked-text", paths, "w, count(*) n FROM t" + predicate, freq.items(), "count")
        # Identity is byte-for-byte, including NUL, non-UTF8 and zero lengths.
        binary = [b"", b"\0", b"a\0", b"\0a", b"a\0b", b"\xfe\xff", None, b"\xff" * 8, b"\xff" * 9]
        # Map to hex for output so CSV handling in a CLI cannot erase NUL.
        data = [(rng.choice(binary), i % 67 if i % 3 else None) for i in range(2111)]
        path = self.write(
            "binary",
            dict(w=[r[0] for r in data], m=[r[1] for r in data]),
            "snappy",
            True,
            371,
            data_page_size=256,
        )
        self.add("binary", [path], "count(DISTINCT w) FROM t", [(len(binary) - 1,)])
        for distinct, measure in [(True, "DISTINCT m"), (False, "*")]:
            entries = []
            for w in binary:
                rows = [m for b, m in data if b == w]
                n = len(set(rows) - {None}) if distinct else len(rows)
                entries.append((None if w is None else "0x" + w.hex().upper(), n))
            self.add(
                "binary-" + ("members" if distinct else "counts"),
                [path],
                f"'0x'||hex(w),count({measure}) n FROM t GROUP BY w ORDER BY n DESC",
                entries,
                "count",
            )

    def boundaries(self):
        for n in (4096, 4097):
            keys = [collision(i) for i in range(1, n + 1)]
            assert len(set(keys)) == n and 0 not in keys
            # With many values sharing a hash prefix the number of distinct
            # keys is small. Check both shared and deferred insertion.
            path = self.write("probe-" + str(n), dict(k=keys), "snappy", False, n)
            self.add(
                "probe-" + str(n),
                [path],
                "count(DISTINCT k) FROM t",
                [(n,)],
                old_limit=n > 4096,
                timed=True,
            )
        for key, n, chunks in (("fit", N, 1), ("producer", N + 1, 1), ("union", N + 1, 2)):
            files = []
            for i in range(chunks):
                k = list(range(i, n, chunks))
                m = k[:]
                if i == 0:
                    k.extend([None, 0, 1, 1])
                    m.extend([None, HIGH, 1, None])
                files.append(self.write(key + "-" + str(i), dict(k=k, m=m), "snappy", False, len(k)))
            sql = "k, count(DISTINCT m) n FROM t GROUP BY 1 ORDER BY n DESC,1"
            kwargs = dict(old_limit=n > N, timed=True)
            self.add(
                key, files, sql + " LIMIT 11", [(0, 2)] + [(i, 1) for i in range(1, 11)], "int", **kwargs
            )
            if key == "union":
                self.add(
                    "union-all",
                    files,
                    sql,
                    [(0, 2)] + [(i, 1) for i in range(1, n)] + [(None, 0)],
                    "int",
                    old_limit=True,
                )
        n = 28007
        text = [f"row-{i % 31:04d}-" + "x" * 1024 for i in range(n)]
        m = [i if i % 31 else None for i in range(n)]
        path = self.write("labels", dict(w=text, m=m), "snappy", True, n, data_page_size=4096)
        self.add(
            "label-pages",
            [path],
            "w, count(DISTINCT m) n FROM t GROUP BY 1 ORDER BY n DESC",
            [(text[i], len(range(i, n, 31)) if i else 0) for i in range(31)],
            "count",
            timed=True,
        )
        for extra in (0, 1):
            long = '"' * ((1 << 20) + extra)
            one = self.write(
                "key-width-" + str(extra),
                dict(w=[long, long, "x", "", None], k=[0, 0, 0, 0, 0]),
                "snappy",
                False,
                5,
            )
            self.add(
                "key-width-" + str(extra),
                [one],
                "count(DISTINCT w) FROM t",
                [(3,)],
                width_limit=bool(extra),
            )
            if not extra:
                self.add(
                    "max-output",
                    [one],
                    "w, count(*) n FROM t GROUP BY 1 ORDER BY n DESC",
                    [(long, 2), ("", 1), ("x", 1), (None, 1)],
                    "count",
                )

    def million(self):
        # Cross one entire default run. A second occurrence of a key is in
        # a different file. Half the measures repeat, half are genuinely new.
        import numpy as np

        n = (1 << 20) + 123
        rng = np.random.default_rng(37887)
        parts = []
        for i in range(2):
            seq = rng.permutation(n).astype(np.int64)
            keys = (seq - n // 2) * 1000000007
            m = seq if not i else seq + (seq % 2)
            parts.append(
                self.write("million-" + str(i), dict(k=keys, m=m), ("snappy", "zstd")[i], False, 32768)
            )
        self.add(
            "million",
            parts,
            "k, count(DISTINCT m) n FROM t GROUP BY 1 ORDER BY n DESC,1 LIMIT 10",
            [((i - n // 2) * 1000000007, 2) for i in range(1, 21, 2)],
            "int",
            timed=True,
            old_limit=True,
        )
        self.add("million-scalar", parts, "count(DISTINCT k) FROM t", [(n,)], timed=True)

    def save(self):
        self.mixed()
        self.boundaries()
        self.million()
        (self.root / "damaged.parquet").write_bytes(b"PAR1\0\0PAR1")
        (self.root / "external.json").write_text(
            json.dumps(dict(files=self.files, cases=self.cases), sort_keys=True, indent=2) + "\n"
        )
        print(f"{len(self.files)} inputs, {len(self.cases)} checked results", file=sys.stderr)


if __name__ == "__main__":
    Cases(Path(sys.argv[1])).save()
