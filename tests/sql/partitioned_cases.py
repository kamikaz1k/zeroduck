"""Independent sets of complete keys, null-aware groups and repeated files."""

import json
from pathlib import Path
import random
import sys

import pyarrow as pa

from external_cases import Cases, LOW, HIGH


def one_partition(n, owner):
    """Generate skew for the native scalar distributor, independent of its set oracle."""
    factor = 0x9E3779B1
    low_bits = {(i * factor) & 63: i for i in range(64)}
    keys = []
    for base in range(0, 64 * (2*n), 64):
        # Below 2^32 the initial xor leaves the key unchanged. Pick
        # the low six bits, then verify the full multiply and fold.
        v = base + low_bits[owner ^ ((base * factor >> 47) & 63)]
        mixed = v * factor
        if (mixed ^ (mixed >> 47)) & 63 == owner:
            keys.append(v)
            if len(keys) == n:
                return keys
    raise AssertionError("insufficient concentrated keys")


def main(folder):
    cases = Cases(folder)
    rng = random.Random(4332912)
    n = 99_893
    data = []
    for i in range(n):
        # NULL-only, NULL-key and zero groups, both signed extrema, and
        # values with the same low bits. No comparison solely on a hash.
        g = None if i % 97 == 1 else i % 401 - 200
        k = {0: LOW, 1: HIGH, 2: 0}.get(i % 521, (i - 41001) * 4294967296)
        if i % 13 == 3 or g == 199:
            k = None
        w = None if g is None else ("" if g == 0 else f"id{g}")
        data.append((k, g, w))
    repeated = data + data[175:18_932]
    rng.shuffle(repeated)
    files = []
    for name, rows, codec, page in (("sorted", data, "snappy", "1.0"),
                                     ("shuffled", repeated, "zstd", "2.0")):
        cols = {key: pa.array(vals) for key, vals in zip(("k", "g", "w"), zip(*rows))}
        files.append(cases.write(name, cols, codec, ["g", "w"], 8192, data_page_version=page,
                                 data_page_size=16384))
    for tag, paths in (("first", files[:1]), ("permuted", files[1:]),
                       ("mixed", files + files[:1]), ("many", files * 5)):
        cases.add(tag, paths, "count(DISTINCT k) FROM t",
                  [(len({k for k, _, _ in data if k is not None}),)])
        for field, index in (("g", 1), ("w", 2)):
            groups = {}
            for row in data:
                values = groups.setdefault(row[index], set())
                if row[0] is not None:
                    values.add(row[0])
            counts = [(key, len(v)) for key, v in groups.items()]
            label = field if field == "g" else "'0x'||hex(w)"
            if field == "w":
                counts = [(None if k is None else "0x" + k.encode().hex().upper(), v) for k, v in counts]
            cases.add(tag + "-" + field, paths, f"{label}, count(DISTINCT k) n FROM t GROUP BY {field}", counts)
            if field == "g":
                ranked = sorted(counts, key=lambda p: (-p[1], p[0] is None, p[0]))[:23]
                cases.add(tag + "-top", paths,
                          "g,count(DISTINCT k) n FROM t GROUP BY 1 ORDER BY n DESC,1 LIMIT 23",
                          ranked, order="int")
    # All physical values and dictionary remaps are independent of the nullable case.
    for kind, entries in (("unique", [(i-49_000)*1_000_000_007 for i in range(n)]),
                          ("repeated", [(i % 8)*1_000_000_007 for i in range(n)])):
        f = cases.write(kind, {"k": pa.array(entries)}, "snappy", False, 16384)
        cases.add(kind, [f, f], "count(DISTINCT k) FROM t", [(len(set(entries)),)])
    # A single bucket exhausts its production 8 MiB prefix and 8 MiB
    # payload allowance although the global quota has room. Include
    # keys that occur only once so a lost block can change the answer.
    chunk = 9 * (16384 - 256)
    keys = one_partition(2*chunk, 21)
    # The initial 256 values inform the strategy. Keep both inputs
    # identical as multisets and change only where the spread is visible.
    spread = list(range(256))
    expected = [(len(set(keys).union(spread)),)]
    for scattered_first, tag in ((False, "visible-skew"), (True, "skew")):
        paths = []
        for prefix, block in (("hot", keys[:chunk]), ("tail", keys[chunk:])):
            rows = []
            for pos in range(0, chunk, 16384 - len(spread)):
                hot = block[pos:pos+16384-len(spread)]
                rows.extend(spread+hot if scattered_first else hot+spread)
            paths.append(cases.write(tag+"-"+prefix, {"k": pa.array(rows)}, "snappy", False, 16384))
        cases.add(tag, paths[:1]*8 + paths[1:] + paths[:1]*9,
                  "count(DISTINCT k) FROM t", expected)
    (folder / "checks.json").write_text(json.dumps(dict(files=cases.files, cases=cases.cases)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
