"""Recompute the public figures from Git alone. Run with Python 3.10+."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import geometric_mean, median, quantiles
import argparse
import csv
import io
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "benchmarks/results/goal"
sys.path.insert(0, str(ROOT / "benchmarks/vm"))
from goal_io import usage
from goal_report import EXPANDED, load
from paired_lists import ALTERNATE, ORDERS, alternate_oracle
from release_pool import release_code
from workload_sweep import DUCK, TIMER, V47

CAMPAIGNS = ("v47", "v47-repeat", "v47-third")
CONTROLS = {
    "expanded": ("controllists47", "directlists48", "freshlists47", "main-lend48",
                 "main-lent48", "prefetchagain48", "prefetchlists48"),
    "other": ("alternate-again48", "alternate-control47", "alternate-counter48",
              "alternate-direct-list48", "alternate-lend48", "alternate-lent48",
              "alternate-prefetch-list48", "alternate-quiet48", "alternate-sign48"),
}
FULL = tuple(k for k in EXPANDED if k not in
             ("taxi", "regions", "lineitem", "URL", "Title", "MobilePhoneModel"))


def record_csv(rows):
    buf = io.StringIO()
    out = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    return buf.getvalue()


def emit(name, contents, write):
    path = HERE / name
    if write:
        path.write_text(contents, encoding="utf-8")
    elif path.read_text(encoding="utf-8") != contents:
        raise ValueError(f"Stale {name}. Inspect the evidence before regenerating.")


def read_file(path, keys, rounds, signatures, trial=None, side="a"):
    # The original validators match timings to the logged counters, warmups,
    # cases, signatures and seats. Rebuild the pairs directly in integer us.
    data, answers, digests = load(path, trial or "table", direct=trial is None)
    assert digests == (V47, DUCK, signatures.get(trial, V47), TIMER)
    order = list(keys)[::1 if side == "a" else -1]
    assert list(data) == order and all(len(v) == rounds for v in data.values())
    participants = ["table", "duck"]
    if trial:
        participants.append(trial)
        schedule = [(i, pos, participants[int(n)], key)
                    for i in range(1, rounds + 1)
                    for pos, n in enumerate(ORDERS[side][(i - 1) % 6]) for key in order]
    else:
        schedule = [(i, pos, participants[(pos + i) % 2], key)
                    for key in order for i in range(1, rounds + 1) for pos in (0, 1)]
    runs = [defaultdict(dict) for _ in range(rounds)]
    for row, exp in zip(usage(path), schedule, strict=True):
        i, pos, exe, key = exp
        assert (int(row["round"]), int(row["position"]), row["engine"], row["case"]) == exp
        runs[i-1][key][exe] = int(row["us"])
    return answers, [{k: (r[k]["table"], r[k]["duck"]) for k in keys} for r in runs]


def repeated():
    runs = {}
    reference = signature = None
    for tag in CAMPAIGNS:
        manifest = (DATA / f"{tag}-expanded-drivers.sha256").read_text()
        code = release_code(DATA / f"{tag}-drivers", manifest, EXPANDED)
        assert signature is None or code == signature
        signature = code
        runs[tag] = []
        for side in "ab":
            path = DATA / f"{tag}-expanded-{side}.csv"
            answers, rounds = read_file(path, EXPANDED, 8, {}, side=side)
            assert reference is None or answers == reference
            reference = answers
            runs[tag].extend(rounds)
    return runs, reference


def paired_rows(campaigns):
    pairs = []
    # read_file already checked this exact schedule against the raw logs.
    for tag, rounds in campaigns.items():
        assert len(rounds) == 16
        for i, side in enumerate("ab"):
            for key in list(EXPANDED)[::1 if i == 0 else -1]:
                for n, run in enumerate(rounds[i*8:(i+1)*8], 1):
                    z, d = run[key]
                    pairs.append(dict(campaign=tag, order=side, case=key, round=n,
                                      first="duckdb" if n % 2 else "zeroduck",
                                      zeroduck_us=z, duckdb_us=d))
    return pairs


def controls(group, reference):
    answers = reference if group == "expanded" else alternate_oracle(DATA / "alternate47.log")
    rows = []
    for tag in CONTROLS[group]:
        for line in (DATA / (tag + "-evidence.sha256")).read_text().splitlines():
            digest, name = line.split()
            assert sha256((ROOT / name).read_bytes()).hexdigest() == digest, name
        trial, count, *keys = (DATA / (tag + "-config.txt")).read_text().split()
        assert keys == list(EXPANDED if group == "expanded" else ALTERNATE)
        digests = {Path(f).name: d for d, f in (line.split() for line in
                   (DATA / (tag + "-drivers.sha256")).read_text().splitlines())}
        for side in "ab":
            path = DATA / f"{tag}-{side}.csv"
            result, runs = read_file(path, keys, int(count), digests, trial, side)
            assert result == answers
            for i, run in enumerate(runs, 1):
                # Exactly one control per round. The trial is excluded even
                # when the two reader executables have identical hashes.
                z, d = map(sum, zip(*run.values()))
                rows.append(dict(workload=group, study=tag, order=side, round=i,
                                 zeroduck_us=z, duckdb_us=d, speedup=round(d/z, 6)))
    ratios = [r["duckdb_us"]/r["zeroduck_us"] for r in rows]
    q1, q2, q3 = quantiles(ratios, n=4, method="inclusive")
    return rows, dict(queries=len(answers), passes=len(rows), at_least_2x=sum(x >= 2 for x in ratios),
                      median=round(q2, 6), q1=round(q1, 6), q3=round(q3, 6))


def per_query(runs):
    rows = []
    for k, label in EXPANDED.items():
        pairs = [r[k] for r in runs]
        z, d = map(median, zip(*pairs))
        ratios = [b/a for a, b in pairs]
        rows.append(dict(case=k, label=label, pairs=len(ratios), zeroduck_ms=z/1000,
                         duckdb_ms=d/1000, median_paired=median(ratios),
                         wins=sum(x > 1 for x in ratios), saved_ms=(d-z)/1000))
    return rows


def score(rows):
    z, d = [sum(r[k] for r in rows) for k in ("zeroduck_ms", "duckdb_ms")]
    ratios = [r["median_paired"] for r in rows]
    return dict(queries=len(rows), pairs=sum(r["pairs"] for r in rows),
                pair_wins=sum(r["wins"] for r in rows), median_wins=sum(x > 1 for x in ratios),
                at_least_2x=sum(x >= 2 for x in ratios), geometric=round(geometric_mean(ratios), 6),
                summed=round(d/z, 6), zeroduck_ms=round(z, 4), duckdb_ms=round(d, 4),
                elapsed_reduction_pct=round(100*(1-z/d), 3))


def compute():
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    campaigns, answers = repeated()
    rows = per_query([r for group in campaigns.values() for r in group])
    pooled = score(rows)
    assert pooled["pairs"] == 864 and all(r["pairs"] == 48 for r in rows)
    metrics = dict(repeated=pooled, campaigns={k: score(per_query(v)) for k, v in campaigns.items()},
                   original_shards_only=score([r for r in rows if r["case"] in FULL]))
    # Each 8-round direction starts DuckDB-first, after a ZeroDuck-first warmup.
    metrics["by_first_engine"] = {}
    for start, name in enumerate(("duckdb", "zeroduck")):
        metrics["by_first_engine"][name] = dict(
            pooled=score(per_query([r for runs in campaigns.values() for r in runs[start::2]])),
            summed_by_campaign={tag: score(per_query(runs[start::2]))["summed"]
                                for tag, runs in campaigns.items()})
    saved = pooled["duckdb_ms"] - pooled["zeroduck_ms"]
    for r in rows:
        r["share_saved_pct"] = round(100*r["saved_ms"]/saved, 4)
        r["summed_without"] = score([o for o in rows if o is not r])["summed"]
    for r in rows:
        r["median_paired"] = round(r["median_paired"], 6)
        r["answer_sha256"] = answers[r["case"]]
    passes = []
    metrics["back_to_back"] = {}
    for group, count in (("expanded", 168), ("other", 204)):
        totals, summary = controls(group, answers)
        assert len(totals) == count
        metrics["back_to_back"][group] = summary
        passes.extend(totals)
    return metrics, rows, paired_rows(campaigns), passes


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true", help="refresh tracked figures data")
    args = ap.parse_args()
    metrics, rows, pairs, passes = compute()
    emit("metrics.json", json.dumps(metrics, indent=2) + "\n", args.write)
    emit("queries.csv", record_csv(rows), args.write)
    emit("pairs.csv", record_csv(pairs), args.write)
    emit("passes.csv", record_csv(passes), args.write)
    print("Checked 864 interleaved pairs and 372 complete passes.")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
