"""Recalculate the SQL thread from the CSVs with Python 3.10+ and no dependencies."""
import csv
from collections import Counter, defaultdict
from math import isclose
from pathlib import Path
from statistics import geometric_mean, median

HERE = Path(__file__).resolve().parent
DATA = HERE/"data" if (HERE/"data").is_dir() else HERE.parent/"benchmarks/results/sql"


def read(name):
    with (DATA/(name+".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def repeated(n, campaigns):
    queries = read("queries" if n == 18 else "other")
    pairs = read("pairs" if n == 18 else "other-pairs")
    samples = defaultdict(dict)
    assert len(queries) == len({q["case"] for q in queries}) == n
    assert len(pairs) == n*16*campaigns
    expected = {(i, d, t) for i in range(1, campaigns+1)
                for d in ("forward","reverse") for t in range(1,9)}
    for row in pairs:
        d, t = row["direction"], int(row["trial"])
        prefix = "archive-pairs-" if n == 18 else "other-pairs-"
        assert row["run"].startswith(prefix) and row["run"].endswith(d)
        c = int(row["run"].removeprefix(prefix).split("-")[0]) if n == 18 else 1
        assert row["order"] == ("duck sql" if t%2 else "sql duck")
        pair = int(row["sql"]),int(row["duck"])
        assert min(pair)>0
        case = samples[row["case"]]
        assert (c,d,t) not in case
        case[c,d,t] = pair
    ratios = []
    z = d = wins = 0
    for row in queries:
        bag = samples[row["case"]]
        assert set(bag) == expected
        pairs_for_query = bag.values()
        a,b = map(median,zip(*pairs_for_query))
        speed = median(y/x for x,y in pairs_for_query)
        w = sum(y>x for x,y in pairs_for_query)
        for key, val in dict(z=a/1000, d=b/1000, r=speed, wins=w, pairs=len(bag)).items():
            assert isclose(float(row[key]), val, abs_tol=1e-7)
        ratios.append(speed)
        z += a
        d += b
        wins += w
    raw = sum(int(p["duck"]) for p in pairs)/sum(int(p["sql"]) for p in pairs)
    print(f"{n} queries / {len(pairs)} pairs. {wins} wins. {sum(v>=2 for v in ratios)} queries at 2×.")
    print(f"  {z/1e6:.3f} s vs {d/1e6:.3f} s. Summed {d/z:.3f}×, geometric {geometric_mean(ratios):.3f}×, total {raw:.3f}×")
    if n == 18:
        a,b = map(median,zip(*samples["google100"].values()))
        print(f"  Q21 saved {(b-a)/1000:.1f} ms, {(b-a)/(d-z):.1%} of time saved. Without Q21 {(d-b)/(z-a):.3f}×.")


def lists(filename,n,engines):
    rows = read(filename)
    assert len(rows) == len({(r["run"],r["trial"]) for r in rows}) == n
    counts = Counter(r["order"] for r in rows)
    assert len(counts) == engines and set(counts.values()) == {n//engines}
    values = []
    for r in rows:
        z,d = float(r["z"]),float(r["d"])
        assert min(z,d)>0 and isclose(float(r["r"]),d/z,abs_tol=1e-7)
        values.append(d/z)
    print(f"{filename} / {n} pairs. Median {median(values):.3f}×. {sum(v>=2 for v in values)} reached 2×.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions enabled")
    repeated(18,3)
    repeated(14,1)
    lists("lists",12,2)
    lists("release-lists",12,6)
    lists("other-lists",16,2)
