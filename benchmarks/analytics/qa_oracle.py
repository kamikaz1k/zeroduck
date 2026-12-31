"""Test-only CSV/SQL comparisons. Keep NULL distinct from the empty string."""

import csv
import io
import math
import re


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
            v = (float if t == "DOUBLE" else int)(s)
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
        [
            None
            if v == "__NULL__"
            else (float if t == "DOUBLE" else str if t == "VARCHAR" else int)(v)
            for t, v in zip(types, r, strict=True)
        ]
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
