"""Check the chart arithmetic from the exported CSVs with just Python 3.10+."""
from collections import defaultdict
from pathlib import Path
from statistics import geometric_mean, median, quantiles
import csv
import json

HERE = Path(__file__).resolve().parent


def table(name):
    with (HERE / name).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def stats(rows):
    values = defaultdict(list)
    for p in rows:
        z, d = int(p["zeroduck_us"]), int(p["duckdb_us"])
        assert z > 0 and d > 0
        values[p["case"]].append((z, d))
    sums = [sum(median(v[i] for v in grp) for grp in values.values()) for i in (0, 1)]
    ratios = [median(d/z for z, d in grp) for grp in values.values()]
    z, d = sums
    return dict(queries=len(values), pairs=len(rows), pair_wins=sum(
        d > z for grp in values.values() for z, d in grp), median_wins=sum(x > 1 for x in ratios),
        at_least_2x=sum(x >= 2 for x in ratios), geometric=round(geometric_mean(ratios), 6),
        summed=round(d/z, 6), zeroduck_ms=z/1000, duckdb_ms=d/1000,
        elapsed_reduction_pct=round(100*(1-z/d), 3))


def main():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    saved = json.loads((HERE / "metrics.json").read_text())
    pairs, queries, passes = [table(x) for x in ("pairs.csv", "queries.csv", "passes.csv")]
    assert len(pairs) == 864 and len(queries) == 18 and len(passes) == 372
    assert len({q["case"] for q in queries}) == 18
    assert all(p["first"] == ("duckdb" if int(p["round"]) % 2 else "zeroduck") for p in pairs)
    all_rounds = {(tag, direction, str(n)) for tag in ("v47", "v47-repeat", "v47-third")
                  for direction in ("a", "b") for n in range(1, 9)}
    full = stats(pairs)
    assert full == saved["repeated"]
    print(f'18 repeated queries, {len(pairs)} pairs. Summed {full["summed"]:.3f}x, '
          f'geometric {full["geometric"]:.3f}x, {full["pair_wins"]} wins.')
    difference = full["duckdb_ms"] - full["zeroduck_ms"]
    for q in queries:
        case = q["case"]
        subset = [p for p in pairs if p["case"] == case]
        assert {(p["campaign"], p["order"], p["round"]) for p in subset} == all_rounds
        s = stats(subset)
        assert s["pairs"] == int(q["pairs"]) == 48 and s["pair_wins"] == int(q["wins"])
        assert all(s[k] == float(q[k]) for k in ("zeroduck_ms", "duckdb_ms"))
        assert s["geometric"] == float(q["median_paired"])
        gap = s["duckdb_ms"] - s["zeroduck_ms"]
        assert round(gap, 4) == float(q["saved_ms"])
        assert round(100*gap/difference, 4) == float(q["share_saved_pct"])
        assert stats([p for p in pairs if p["case"] != case])["summed"] == float(q["summed_without"])
    for tag, expected in saved["campaigns"].items():
        assert stats([p for p in pairs if p["campaign"] == tag]) == expected
    for name, order in saved["by_first_engine"].items():
        subset = [p for p in pairs if p["first"] == name]
        assert len(subset) == 432 and stats(subset) == order["pooled"]
        for tag, expected in order["summed_by_campaign"].items():
            assert stats([p for p in subset if p["campaign"] == tag])["summed"] == expected
        print(f'{name} first, summed {order["pooled"]["summed"]:.3f}x.')
    projections = {"taxi", "regions", "lineitem", "URL", "Title", "MobilePhoneModel"}
    assert stats([p for p in pairs if p["case"] not in projections]) == saved["original_shards_only"]
    assert len({(p["study"], p["order"], p["round"]) for p in passes}) == len(passes)
    for group, n in (("expanded", 168), ("other", 204)):
        subset = [p for p in passes if p["workload"] == group]
        ratios = [int(p["duckdb_us"])/int(p["zeroduck_us"]) for p in subset]
        assert len(ratios) == n and all(round(x, 6) == float(r["speedup"]) for x, r in zip(ratios, subset))
        q1, mid, q3 = quantiles(ratios, n=4, method="inclusive")
        above = sum(x >= 2 for x in ratios)
        assert saved["back_to_back"][group] == dict(queries=18 if group == "expanded" else 14,
            passes=n, at_least_2x=above, median=round(mid, 6), q1=round(q1, 6), q3=round(q3, 6))
        print(f'{group} lists, median {mid:.3f}x. {above}/{n} at least 2x, {sum(x < 1 for x in ratios)} below 1x.')


if __name__ == "__main__":
    main()
