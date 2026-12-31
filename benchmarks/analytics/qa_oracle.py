"""Test-only CSV/SQL comparisons. Keep NULL distinct from the empty string."""

import csv
import io
import math
import re
from datetime import date
from decimal import Decimal


def scalar(value, kind):
    if value is None:
        return None
    if kind.startswith("DECIMAL("):
        # Keep exact cells JSON-safe without ever converting via binary float.
        scale = int(kind.split(",")[1][:-1])
        number = Decimal(value)
        assert number.is_finite()
        fixed = f"{number:.{scale}f}"
        assert Decimal(fixed) == number, (value, kind)
        return fixed
    if kind == "DATE":
        return date.fromisoformat(str(value)).isoformat()
    return (float if kind == "DOUBLE" else str if kind == "VARCHAR" else int)(value)


def reference(db, sql):
    """The full original statement against the unmodified input to DuckDB."""
    src = db.execute(sql)
    kinds = [str(t[1]) for t in src.description]
    rows = [[scalar(v, t) for v, t in zip(row, kinds, strict=True)] for row in src.fetchall()]
    return {"sql": sql, "types": kinds, "rows": rows}


def parse(data, types):
    # ZeroDuck always quotes text. An unquoted empty field is NULL.
    cells, rows, i = [], [], 0
    raw = data.decode("utf-8")
    while i < len(raw):
        match = re.compile(r'("(?:""|[^"])*"|[^",\n]*)(,|\n)').match(raw, i)
        assert match, (i, raw[i : i + 24])
        s = match[1]
        t = types[len(cells)]
        if not s:
            v = None
        elif t == "VARCHAR":
            assert s[0] == s[-1] == '"'
            v = s[1:-1].replace('""', '"')
        else:
            v = scalar(s, t)
        cells.append(v)
        if match[2] == "\n":
            assert len(cells) == len(types)
            rows.append(cells)
            cells = []
        i = match.end()
    assert not cells
    return rows


def duck(data, types):
    # Test-side control emits a unique NULL sentinel absent from the fixture.
    return [
        [None if v == "__NULL__" else scalar(v, t) for t, v in zip(types, r, strict=True)]
        for r in csv.reader(io.StringIO(data.decode(), newline=""))
    ]


def compare(rows, case):
    key = lambda row: [(v is None, v) for v in row]
    expected = case["rows"]
    if "order by" not in case["sql"].lower():
        expected, rows = sorted(expected, key=key), sorted(rows, key=key)
    assert len(rows) == len(expected), (case["sql"], len(rows), len(expected))
    for i, (out, ref) in enumerate(zip(rows, expected, strict=True)):
        for actual, value in zip(out, ref, strict=True):
            match = actual == value
            if not match and isinstance(value, float) and actual is not None:
                match = math.isclose(actual, value, rel_tol=1e-14, abs_tol=1e-15)
            assert match, (case["sql"], i, out, ref)
    return len(rows)


def witness(answer, oracle):
    """Compare all exact cells by hash and each average by value.

    Ordered queries preserve sequence. Other comparisons normalize order
    using the typed row, so raw CSV quoting and concurrent arrival order
    do not affect the witness. No input identifiers are published.
    """
    from r2_pages import digest, encode

    if "order by" not in oracle["sql"].lower():
        answer = sorted(answer, key=lambda row: [(x is None, x) for x in row])
    averages = []
    exact = []
    for row in answer:
        values = []
        for value, dtype in zip(row, oracle["types"], strict=True):
            if dtype == "DOUBLE" and value is not None:
                averages.append(value)
                value = "<avg>"
            values.append(value)
        exact.append(values)
    return {"exact": digest(encode(exact)), "averages": averages, "result_rows": len(answer)}
