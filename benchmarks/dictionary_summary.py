"""Check the paired dictionary benchmark and summarize warm medians."""
import csv
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

root = Path(__file__).parent / "results/dictionary"
times = defaultdict(dict)
answers = {}
with (root / "runs.csv").open() as f:
    for r in csv.DictReader(f):
        size, encoding, run = int(r["rows"]), r["encoding"], int(r["run"])
        triple = r["matches"], r["total"], r["defined"]
        if answers.setdefault(size, triple) != triple:
            raise ValueError(f"Encoding or trial mismatch at {size}")
        series = times[size, encoding, "orders"]
        if run in series:
            raise ValueError("Duplicate trial")
        series[run] = (Decimal(r["end"]) - Decimal(r["start"])) * 1000
sizes = {}
resident = False
for line in (root / "runs.log").read_text().splitlines():
    if line.startswith("rows="):
        size, enc, count = [v.split("=")[1] for v in line.split()]
        sizes[int(size), enc] = int(count)
        resident = False
    elif line.startswith("resident "):
        _, size, enc = line.split()
        series = times[int(size), enc, "duckdb"]
        resident = True
    elif resident and line.startswith("Run Time"):
        series[len(series)] = Decimal(line.split()[4]) * 1000
    elif resident and line and line[0].isdigit() and "," in line:
        if tuple(line.split(",")) != answers[int(size)][:2]:
            raise ValueError(f"DuckDB mismatch at {size}")
for size in (10_000_000, 100_000_000):
    for enc in ("plain", "dictionary"):
        print(size, enc, sizes[size, enc], "bytes")
        for engine in ("orders", "duckdb"):
            series = times[size, enc, engine]
            if set(series) != set(range(7)) or min(series.values()) <= 0:
                raise ValueError(f"Invalid or incomplete series: {size} {enc} {engine}")
            measured = [series[i] for i in range(1, 7)]
            print(f"  {engine}: {median(measured):.2f} ms ({min(measured):.2f}–{max(measured):.2f})")
