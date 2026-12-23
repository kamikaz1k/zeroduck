"""Validate the archived paired runs and report medians in milliseconds."""
from collections import defaultdict
import csv
from decimal import Decimal
from pathlib import Path
from statistics import median

root = Path(__file__).parent / "results/null_matrix"
samples = defaultdict(dict)
answers = {}
with (root / "runs.csv").open() as stream:
    for r in csv.DictReader(stream):
        key = (int(r["rows"]), r["layout"])
        run = int(r["run"])
        answer = (r["matches"], r["total"], r["defined"])
        if answers.setdefault(key, answer) != answer:
            raise ValueError(f"Result mismatch for {key}")
        times = samples[key, r["engine"]]
        if run in times:
            raise ValueError(f"Duplicate run {key} {run}")
        times[run] = (Decimal(r["end"]) - Decimal(r["start"])) * 1000

key = None
for line in (root / "runs.log").read_text().splitlines():
    if line.startswith("resident "):
        _, layout, size = line.split()
        key = (int(size), layout)
    elif line.startswith("Run Time"):
        times = samples[key, "duckdb"]
        times[len(times)] = Decimal(line.split()[4]) * 1000
    elif key and line and line[0].isdigit() and "," in line:
        if tuple(line.split(",")) != answers[key][:2]:
            raise ValueError(f"DuckDB mismatch for {key}")

print("Rows Layout Original Scalar NEON DuckDB-1t NEON-wins-vs-original")
for size in (10_000_000, 100_000_000):
    for layout in ("present", "id", "amount", "both"):
        key = size, layout
        medians = []
        for engine in ("v1", "scalar", "orders", "duckdb"):
            times = samples[key, engine]
            if set(times) != set(range(7)) or min(times.values()) <= 0:
                raise SystemExit(f"Incomplete or invalid run for {key} {engine}")
            medians.append(f"{median(times[i] for i in range(1,7)):.2f}")
        wins = sum(samples[key,"orders"][i] < samples[key,"v1"][i] for i in range(1,7))
        print(size, layout, *medians, f"{wins}/6")
