"""Fixed S18 experiments. All requests are indexed. Counts are physical occurrences."""

from dataclasses import dataclass

from cases import Case
from relation_matrix import Query


@dataclass(frozen=True)
class Trial:
    src: str
    op: int = 1
    key: int = 7
    right: int = 0
    k: int = 0
    other: str = ""
    batch: int = 4
    window: int = 256
    fan: int = 4
    groups: int = 8192
    repeats: int = 1
    fault: str = ""
    compact: bool = True
    merge_all: bool = False
    reuse: bool = True

    @property
    def query(self):
        if self.op == 0:
            return Case(self.key, True, self.k)
        return Query(self.src, self.op, self.key, self.right, self.k, self.other)

    @property
    def sources(self):
        return (self.src, self.other) if self.other else (self.src,)


SUITES = {
    "edge": {
        "at-limit": Trial("4096"),
        "past-limit": Trial("4097", repeats=3),
        "original-wire": Trial("4097", repeats=3, compact=False),
        "past-both": Trial("4097", 7, right=7, other="4096", repeats=3),
        "many-tasks": Trial("4097", batch=1),
        "grouped": Trial("4097", op=0, k=10, fan=2),
    },
    "large": {"ten-thousand": Trial("40970")},
    "soak": {"hundred-thousand": Trial("409700")},
    "tree": {"large-runs": Trial("409700")},
    "emulator-merge": {
        "linear-merge": Trial(
            "million", 1, 1805, batch=1, window=1, repeats=5, merge_all=True
        ),
        "balanced-merge": Trial("million", 1, 1805, batch=1, window=1, repeats=5),
    },
    "emulator-joins": {
        "join-all": Trial("pin1", 8, 9, 7, batch=1, window=3, fan=2),
        "join-cross": Trial("pin2", 9, 7, 7, 200, "pin1", batch=1, window=1),
        "intersect": Trial("pin1", 10, 7, 9, batch=1, window=4),
        "intersect-cross": Trial("pin1", 11, 7, 7, 3, "pin2", batch=1, window=5),
        "count-signed": Trial("pin1", 12, -2147483648, -2147483648, batch=1, window=2),
        "count-empty": Trial("pin1", 13, 7, 123, other="pin2", batch=1, window=1),
        "empty-left": Trial("pin1", 11, 123, 7, other="pin2", batch=1, window=2),
        "dual-null": Trial("pin1", 9, 8, 8, other="pin2", batch=1, window=1),
        "shared-null": Trial("pin1", 12, 8, 8, batch=1, window=1),
        "shared-bag": Trial("pin1", 8, 7, 7, batch=1, window=1),
        "shared-order": Trial("pin1", 10, 10, 10, k=50, groups=8, batch=1, window=1),
        "many-count": Trial("million", 13, 1805, 7, other="pin2", batch=1, window=4),
        "many-top": Trial("million", 9, 1805, 7, 100, "pin2", batch=1, window=4),
        "many-unique": Trial("million", 10, 1805, 1805, batch=1, window=4),
        "fast": Trial("million", 1, 1805, batch=1, repeats=5),
        "checkpoint": Trial("million", 1, 1805, batch=1, window=4, repeats=5),
    },
    "emulator-rank": {
        "late-winner": Trial("pin1", 14, 7, 7, 1, batch=1, window=1, repeats=3),
        "held-out-rank": Trial("pin2", 14, 7, 7, 1, batch=1, window=2),
        "rank-ties": Trial(
            "pin1", 15, -2147483648, -2147483648, other="pin2", batch=1, window=4, fan=2
        ),
        "rank-empty": Trial("pin1", 14, 7, 123, batch=1, window=2),
        "rank-all-null": Trial("pin1", 14, 8, 8, batch=1, window=1),
        "rank-spill": Trial(
            "pin1", 15, 10, 10, other="pin2", groups=8, batch=1, window=1
        ),
        "rank-top": Trial("pin1", 14, 10, 10, 25, groups=8, batch=1, window=1),
        "rank-values": Trial("pin1", 14 + 48, 9, 9, 3, batch=1, window=4),
        "rank-two-columns": Trial("pin2", 15 + 16, 9, 9, 3, "pin1", batch=1, window=3),
        "rank-retry": Trial(
            "pin2", 15, 7, 7, 1, "pin1", batch=1, window=4, fault="owner"
        ),
        "rank-million": Trial("million", 14, 1805, 1805, 10, batch=1, repeats=5),
    },
    "emulator-columns": {
        "value-ndv": Trial("pin1", 1 + 16, 9, batch=1, window=2),
        "value-unique": Trial("pin1", 2 + 16, 9, batch=1, window=1, fan=2),
        "value-bag": Trial("pin1", 3 + 16, 9, batch=1, window=3),
        "all-null": Trial("pin1", 2 + 16, 8, batch=1, window=3),
        "value-empty": Trial("pin1", 1 + 16, 123, batch=1, window=1),
        "same-feature-mixed": Trial("pin1", 4 + 32, 7, 7, batch=1, window=4),
        "same-feature-swapped": Trial("pin1", 5 + 16, 7, 7, batch=1, window=4),
        "value-pairs": Trial("pin1", 5 + 48, 7, 7, batch=1, window=1),
        "value-matched": Trial("pin1", 8 + 48, 9, 9, k=100, batch=1, window=2),
        "value-mixed-null": Trial("pin1", 12 + 48, 8, 9, batch=1, window=4),
        "mixed-projected": Trial("pin1", 10 + 16, 9, 9, batch=1, window=1),
        "swapped-projected": Trial("pin1", 10 + 32, 9, 9, batch=1, window=1),
        "value-distinct": Trial("pin1", 11 + 48, 9, 9, other="pin2", batch=1, window=5),
        "value-cross": Trial("pin1", 6 + 16, 9, 7, other="pin2", batch=1, window=4),
        "value-signed": Trial(
            "pin2", 7 + 32, -2147483648, 9, other="pin1", batch=1, window=2
        ),
        "value-limit": Trial("pin2", 9 + 16, 7, 7, 15, "pin1", batch=1, window=4),
        "value-cross-null": Trial(
            "pin1", 13 + 48, 9, 8, other="pin2", batch=1, window=2
        ),
        "value-spill": Trial("pin1", 12 + 16, 10, 10, batch=1, window=1, groups=8),
        "value-fault": Trial(
            "pin1",
            13 + 16,
            9,
            9,
            other="pin2",
            batch=1,
            window=4,
            fault="forget-prefix",
        ),
    },
    "skew": {
        "skew-top": Trial("skew", 8, -7, 9, 50, batch=2, repeats=5),
        "staged-top": Trial("skew", 8, -7, 9, 50, batch=2, window=8, repeats=5),
        "skew-rank": Trial("skew", 14, -7, 9, 10, batch=2, window=8, repeats=5),
        "skew-unique": Trial("skew", 10, -7, 9, batch=2, window=8),
        "skew-count": Trial("skew", 12, -7, 9, batch=2, window=8),
        "lose-prefix": Trial(
            "skew", 4, -7, 9, 15, batch=2, window=8, fault="forget-prefix"
        ),
        "lose-tail": Trial("skew", 1, -7, batch=2, window=8, fault="forget-map"),
        "lose-group": Trial("skew", 0, -7, k=15, batch=2, window=4, fault="forget-map"),
        "retry-fold": Trial("skew", 3, -7, k=15, batch=2, window=4, fault="fold"),
        "retry-advance": Trial("skew", 5, -7, 9, batch=2, window=2, fault="advance"),
        "retry-map": Trial("skew", 8, -7, 9, 7, batch=2, window=4, fault="map"),
        "retry-side": Trial("skew", 12, -7, 9, batch=2, window=4, fault="right-map"),
        "retry-owner": Trial("skew", 10, -7, 9, 10, batch=2, window=4, fault="owner"),
    },
    # The two preselected features in "real" have disjoint cell IDs.
    # Preserve that negative case. Exercise actual ranked rows with the
    # same filters, the same snapshot and the existing skewed input.
    "matched": {
        "real-self-top": Trial(
            "cells-45", 14 + 48, 2085, 2085, 3, batch=2, window=8, repeats=5
        ),
        "real-two-top": Trial(
            "cells-45", 14 + 48, 2085, 16383, 10, batch=2, window=8, repeats=5
        ),
        "real-cross-top": Trial(
            "cells-45", 15, 2085, -7, 10, "skew", batch=2, window=8, repeats=5
        ),
    },
    "interfaces": {
        "network-packed": Trial("4097", window=1024),
        "network-fresh": Trial("4097", window=1024, reuse=False),
        "network-plain": Trial("4097", window=1024, compact=False),
        "network-eight": Trial("4097", window=1024, batch=8),
        "network-ranked": Trial("4097", 14, 7, 7, 10, window=256),
        "network-pins": Trial("4097", 15 + 32, 7, 7, 3, "4096", window=256),
        "network-grouped": Trial("4097", 0, 7, k=10, fan=2),
        "network-resume": Trial("4097", 0, 7, k=10, fan=2, fault="forget-map"),
        "network-selective": Trial("cells-45", 1, 2085, batch=2, repeats=3),
        "network-selective-fresh": Trial(
            "cells-45", 1, 2085, batch=2, repeats=3, reuse=False
        ),
        "network-selective-eight": Trial("cells-45", 1, 2085, batch=8, repeats=3),
        "network-skew": Trial("skew", 14, -7, 9, 10, batch=2, window=8, repeats=3),
    },
    "real": {
        "selective": Trial("cells-45", 1, 2085, batch=2, repeats=5),
        "real-joined": Trial("cells-45", 11, 2085, -7, 20, "skew", batch=2, repeats=5),
        "real-staged": Trial(
            "cells-45", 11, 2085, -7, 20, "skew", batch=2, window=8, repeats=5
        ),
        "real-values": Trial("cells-45", 2 + 16, 2085, batch=2, repeats=5),
        "real-value-join": Trial("cells-45", 12 + 48, 2085, 16383, batch=2, window=8),
        "real-ranked": Trial(
            "cells-45", 14, 2085, 16383, 10, batch=2, window=8, repeats=5
        ),
        "real-ndv": Trial("cells-45", 12, 2085, 16383, batch=2, window=8),
    },
}
ENGINES = ("zero", "duckdb")
OPTIONS = dict(data_mib=1024, reads=1_000_000, index_mib=256, index_gets=100_000)
TIMEOUT = 7200
METERED = ("interfaces", "tree")
