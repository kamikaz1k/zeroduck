"""Frozen distributed operator study. No engine, credentials or fixture dependencies."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Query:
    src: str
    op: int
    a: int
    b: int = 0
    k: int = 0
    other: str = ""

    @property
    def sources(self):
        return (self.src, self.other) if self.other else (self.src,)

    @property
    def sql(self):
        op = self.op & 15
        left = "value_count" if self.op & 16 else "cell_id"
        right = "value_count" if self.op & 32 else "cell_id"
        if op <= 3:
            field = {1: f"COUNT(DISTINCT {left})", 2: f"DISTINCT {left}", 3: left}[op]
            text = f"SELECT {field} FROM t WHERE feature_id={self.a}"
            if op != 1:
                text += " ORDER BY 1"
        else:
            if op in (8, 9):
                field = f"a.{left}"
            elif op in (10, 11):
                field = f"DISTINCT a.{left}"
            elif op in (12, 13):
                field = f"COUNT(DISTINCT a.{left})"
            else:
                field = "COUNT(*)" if op in (5, 7) else f"a.{left},COUNT(*) n"
            table = "u" if self.other else "t"
            text = (
                f"SELECT {field} FROM t a JOIN {table} b ON a.{left}=b.{right} "
                f"WHERE a.feature_id={self.a} AND b.feature_id={self.b}"
            )
            if op in (4, 6):
                text += " GROUP BY 1 ORDER BY 1"
            if op in (14, 15):
                text += " GROUP BY 1 ORDER BY 2 DESC,1"
            if op in (8, 9, 10, 11):
                text += " ORDER BY 1"
        return text + (f" LIMIT {self.k}" if self.k else "")

    @property
    def binding(self):
        return dict(op=self.op, left=self.a, right=self.b, limit=self.k)


TIMED = {
    "emulator": {
        "ndv": Query("million", 1, 1805),
        "order": Query("million", 3, 1805, k=20),
        "unique": Query("million", 2, 1805),
        "pair": Query("million", 5, 1805, 1805),
        "cross": Query("pin1", 4, 9, 7),
        "dimension": Query("million", 6, 1805, 7, other="pin2"),
    },
    "mirror": {
        "old": Query("cells-81", 1, 2085),
        "new": Query("cells-45", 1, 2085),
        "skew": Query("skew", 5, -7, 9),
        "skew-list": Query("skew", 4, -7, 9),
        "tables": Query("skew", 7, -7, 2085, other="cells-45"),
    },
}
EXTRA = {
    "emulator": {
        "ndv-null": Query("pin1", 1, 8),
        "ndv-empty": Query("pin1", 1, 123),
        "null-last": Query("pin1", 2, -2147483648),
        "unique-empty": Query("pin1", 2, 123),
        "emit-null": Query("pin1", 3, 8),
        "order-all": Query("pin1", 3, -2147483648),
        "tie-limit": Query("pin1", 3, 7, k=38),
        "join-null": Query("pin1", 4, 8, 8),
        "join-empty": Query("pin1", 5, 7, 123),
        "join-signed": Query("pin1", 4, -2147483648, -2147483648),
        "join-dup": Query("pin1", 4, 7, 7),
        "new-pin": Query("pin2", 4, 7, 7),
        "old-right": Query("pin2", 6, 7, 7, other="pin1"),
        "other-empty": Query("pin1", 7, 123, 7, other="pin2"),
        "other-null": Query("pin1", 6, 8, 8, other="pin2"),
        "two-limit": Query("pin2", 6, 7, 1805, 3, other="million"),
        "join-limit": Query("pin1", 4, 9, 7, 3),
        "many-groups": Query("pin1", 4, 10, 10),
        "spill-order": Query("pin1", 3, 10),
        "spill-null": Query("pin1", 2, 10, k=50),
    },
    "mirror": {
        "two-versions": Query("cells-81", 7, 2085, 2085, other="cells-45"),
        "overlap": Query("cells-45", 5, 2085, 16383),
        "skew-top": Query("skew", 4, -7, 9, 15),
        "no-selection": Query("cells-45", 1, -1),
        "no-right": Query("cells-45", 5, 2085, -1),
        "both-empty": Query("cells-45", 4, -1, -1),
        "rejoin": Query("cells-45", 4, 2085, 2085, k=10),
    },
}
FANS = (2, 4)
ENGINES = ("zero", "duckdb")
REPEATS = 20
LINK_REPEATS = 5
LINK_DELAY_MS = 25
LINK_MIB_S = 32
FAULTS = ("map", "owner")


def checks(target):
    for name in EXTRA[target]:
        yield (
            name,
            None,
            8 if name.startswith("spill-") or name == "many-groups" else 8192,
        )
    if target == "emulator":
        yield "old-right", "right-map", 8192
        for fault in FAULTS:
            yield "cross", fault, 8192
            yield "old-right", fault, 8192
