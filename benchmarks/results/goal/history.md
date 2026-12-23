# Replaying the archived readers

[Dashboard](../../../PROGRESS.html) · [Build milestones](../../milestones.tsv) · [Replay driver](../../vm/retrospective.py) · [Query definitions](../../vm/scan_cases.sh)

The first measurement predates the table CLI. The log includes five
milestones before v1. Dates use the original artifact times rounded down
to the minute. They indicate when a file was saved. The performance
points on the history charts were **remeasured on December 22–23 UTC**.
The latest headline scores still use the original 14 and 18 queries.

## Matched taxi query

All 44 eligible readers from v1 through v45 returned the same three
integers as DuckDB on every run. v6 has a known decoder workspace overlap
and remains excluded. v15 comes from `experiments/byte-v15.hex`. Other
archived programs come from `engine/table-vN.hex`. v1 and v2 ran serially.
Starting at v3, the reader could launch eight workers. DuckDB 2.0.1 used
eight threads throughout.

```sql
SELECT count(*), sum(cents), count(cents)
FROM read_parquet('taxi/*.parquet')
WHERE PULocationID < 100
```

The twelve NYC taxi projections gave `6805040,12578090197,6805040`.
This compact result omits the minimum, maximum and exact average present
in the regular panel’s taxi query. Both engines used local files, one
monotonic timer and the same CPU budget in the Apple guest. Each
version started a new resident DuckDB session. After a separate warmup,
eight pairs rotated engine order in each direction. Each point is the
median of 16 DuckDB-to-reader time ratios. Individual times are medians
in milliseconds. The host was recovering from other workloads. Use
the corresponding host load files and interpret small changes cautiously.

[Forward raw runs](history-taxi/a.txt) · [Reverse raw runs](history-taxi/b.txt) · [Forward load](history-taxi/a-load.csv) · [Reverse load](history-taxi/b-load.csv)

To audit or reproduce the comparison, run the following at the project
root with the staged persistent guest. Use a fresh output directory to
preserve the recorded run.

```sh
.venv/bin/python benchmarks/vm/retrospective.py taxi benchmarks/results/goal/history-taxi --verify-only
.venv/bin/python benchmarks/vm/retrospective.py taxi .build/history-taxi-repeat --rounds 8
```

The audit checks the executable against the hand-authored file, DuckDB
and timer digests, exact output fingerprints, engine rotation, warmup
exclusion and both directions. The benchmark runs outside the query engine.

## ClickBench on shards 0–7

v20 added exact distinct. From there through v45 every archived reader
matched all three reference results in both directions. We measured four
pairs in each direction for each query and build, or 624 paired timings
after warmup. For each version the first direction ran Q5, Q6, Q13. The
second direction reversed both version and query order. These are smaller
inputs than the headline panels, which use all 100 shards.

| Build | Q5 distinct users | Q6 distinct phrases | Q13 top ten nonempty phrases |
|---|---:|---:|---:|
| v20 | 0.73× | 0.33× | 0.34× |
| v32 | 0.62× | 0.41× | 0.40× |
| v36 | 0.81× | 0.65× | 0.68× |
| v37 | 2.00× | 0.68× | 0.67× |
| v42 | 2.47× | 1.17× | 1.13× |
| v45 | 2.83× | 1.01× | 1.23× |

Each value is the median paired DuckDB time divided by reader time.
On Q5 the largest step coincides with v37’s partitioned integer sets.
Small changes on the phrase queries are less conclusive. For example,
the v45 Q6 median was 41.93 ms to DuckDB’s 46.21 ms, while the median
of the eight paired ratios was 1.01×. The two statistics can differ.

[Forward runs](history-click8/a.txt) · [Reverse runs](history-click8/b.txt) · [Forward load](history-click8/a-load.csv) · [Reverse load](history-click8/b-load.csv)

```sh
.venv/bin/python benchmarks/vm/retrospective.py click8 benchmarks/results/goal/history-click8 --verify-only
.venv/bin/python benchmarks/vm/retrospective.py click8 .build/history-click8-repeat --rounds 4
```

## Full ClickBench input

On December 23 UTC we ran 16 preselected builds on all 100 original
shards, 99,997,497 rows. Each row uses a separate stock DuckDB
session per build and direction. Q5, Q6 and Q13 ran in that order
from v20 to v45 and in reverse order from v45 to v20. The first
execution of each engine and query was a warmup. All 384 subsequent
pairs matched the three reference digests in both directions. This
is a sampled trend, separate from the complete smaller-input history.

Cells show median paired speedup and the median ZeroLang time. All
eight pairs contribute, including the slow ones. A value above 1×
favors ZeroLang.

| Build | Q5 users | Q6 phrases | Q13 phrase ranking |
|---|---:|---:|---:|
| v20 | 0.44× (835.5 ms) | 0.45× (1096.9 ms) | 0.44× (1040.8 ms) |
| v22 | 0.40× (954.5 ms) | 0.47× (1012.5 ms) | 0.48× (1148.7 ms) |
| v24 | 0.81× (438.0 ms) | 0.48× (863.8 ms) | 0.54× (831.9 ms) |
| v26 | 0.71× (430.8 ms) | 0.52× (741.6 ms) | 0.52× (914.7 ms) |
| v28 | 0.77× (414.5 ms) | 0.61× (710.8 ms) | 0.62× (681.6 ms) |
| v30 | 0.78× (435.2 ms) | 0.71× (591.1 ms) | 0.72× (596.5 ms) |
| v31 | 0.72× (453.0 ms) | 0.67× (591.8 ms) | 0.65× (647.7 ms) |
| v32 | 0.74× (403.3 ms) | 0.70× (542.5 ms) | 0.67× (610.2 ms) |
| v34 | 1.45× (218.1 ms) | 0.93× (421.3 ms) | 0.84× (588.9 ms) |
| v36 | 1.47× (195.3 ms) | 1.18× (344.3 ms) | 1.10× (347.0 ms) |
| v37 | 2.79× (113.2 ms) | 1.36× (332.5 ms) | 1.12× (394.3 ms) |
| v38 | 2.57× (114.8 ms) | 1.38× (289.0 ms) | 1.28× (343.3 ms) |
| v40 | 2.26× (148.4 ms) | 1.40× (284.4 ms) | 1.13× (354.4 ms) |
| v42 | 2.77× (112.4 ms) | 1.21× (289.5 ms) | 1.15× (321.7 ms) |
| v44 | 2.94× (100.9 ms) | 1.42× (270.4 ms) | 1.14× (344.8 ms) |
| v45 | 3.46× (115.0 ms) | 1.24× (309.1 ms) | 1.17× (315.1 ms) |

Host load, including the guest, ranged from 13.26 to 16.22
in the forward direction and 10.86 to 24.2 in reverse.
The earlier interrupted attempt under much higher load contributed no
timings. A point on this chart describes the archived executable on
the current VM, even for releases originally tested elsewhere.

[Forward runs](history-full100/a.txt) · [Reverse runs](history-full100/b.txt) · [Forward load](history-full100/a-load.csv) · [Reverse load](history-full100/b-load.csv)

```sh
.venv/bin/python benchmarks/vm/retrospective.py full100 benchmarks/results/goal/history-full100 --verify-only
.venv/bin/python benchmarks/vm/retrospective.py full100 .build/history-full100-repeat --rounds 4
```

## Continuing the timeline

Each new release replays all seven queries with six measured pairs in
each order. This adds an independent point on each historical line. All
times in parentheses are median reader milliseconds. A ratio uses the
paired DuckDB timings of that release. For simultaneous comparisons
between releases use the separate three-engine runs.

| Build | Taxi | Q5 · 8 | Q6 · 8 | Q13 · 8 | Q5 · 100 | Q6 · 100 | Q13 · 100 |
|---|---:|---:|---:|---:|---:|---:|---:|
| v46 | 2.76× (10.0 ms) | 2.55× (9.2 ms) | 1.28× (34.2 ms) | 1.30× (34.0 ms) | 3.29× (127.8 ms) | 1.63× (234.0 ms) | 1.28× (360.4 ms) |
| v47 | 2.80× (10.8 ms) | 2.50× (9.5 ms) | 1.30× (29.5 ms) | 1.22× (32.4 ms) | 2.75× (115.0 ms) | 1.41× (280.4 ms) | 1.47× (254.3 ms) |

For v46 the one-minute Mac load ranged from 11.99 to 15.89. Q13 showed
considerable variation across rounds, from 277 to 853 ms for the reader.

[Forward v46](history-release46/a.txt) · [Reverse v46](history-release46/b.txt) · [Forward load](history-release46/a-load.csv) · [Reverse load](history-release46/b-load.csv)

```sh
.venv/bin/python benchmarks/vm/retrospective.py release46 benchmarks/results/goal/history-release46 --verify-only
.venv/bin/python benchmarks/vm/retrospective.py release46 .build/history-release46-repeat --rounds 6
```

For v47 the one-minute Mac load ranged from 9.19 to 12.15. The Q5
reader median improved from 127.8 to 115.0 ms even as its ratio fell
from 3.29× to 2.75×. DuckDB's own timings moved. Use the time view
and the paired comparison together when interpreting a release.

[Forward v47](history-release47/a.txt) · [Reverse v47](history-release47/b.txt) · [Forward load](history-release47/a-load.csv) · [Reverse load](history-release47/b-load.csv)

```sh
.venv/bin/python benchmarks/vm/retrospective.py release47 benchmarks/results/goal/history-release47 --verify-only
.venv/bin/python benchmarks/vm/retrospective.py release47 .build/history-release47-repeat --rounds 6
```

## Earlier grouped reports

The four reports first joined the 18-query panel in v43. To see when
their performance changed, replay the original commands on each reader
back to the first one supporting that query. Q9, Q11 and Q14 count
distinct users by region, nonempty phone model and nonempty search phrase.
Q15 ranks pairs of search engine and nonempty phrase. All four include
ten keys and their counts. The audit checks descending counts before
sorting tied outputs. A change in the keys selected at the limit fails.

Each build has four measured pairs per direction, with alternating engine
order. The second pass reverses the version and query order. One warmup
per direction and case is retained in the logs and left out of the scores.
The tables show the separate engine medians and the median of per-round
ratios, with the two directions also shown separately. A busy Mac,
changing guest reads and the relatively small samples can make a
single version look much better or worse. Check absolute times and both
orders before assigning a change to an implementation.

The [eight-shard DISTINCT replays](grouped8-replay.md) show v43 losing all
three paired medians and v44 winning all three. v44 introduced partitioned
grouped DISTINCT. Q9 dropped from 62.12 to 35.06 ms, Q11 from 24.32 to
12.65 ms and Q14 from 98.32 to 58.29 ms. For Q14 the ratio rose from
1.65× in v46 to 1.95× in v47, even though the reader took 46.17 and
47.19 ms. DuckDB moved from 74.95 to 100.08 ms in those samples.

The [eight-shard composite replays](composite8-replay.md) cover v27
through v47. Q15 moved from 143.85 to 46.28 ms. That makes v47 3.11×
as fast as v27. Paired speedup versus DuckDB rose from 0.40× to 1.29×.
v46 was the first build to beat DuckDB in both orders.

The [100-shard grouped DISTINCT sample](grouped100-replay.md) includes
16 fixed checkpoints, with 384 paired timings. All three ratios also
crossed 1× from v43 to v44 on the full data. From the first build to
v47, Q9 fell from 3,083 to 491 ms, Q11 from 223 to 57 ms and Q14 from
2,396 to 733 ms. The one-minute Mac load ranged from 25 to 114 during
this sample. The absolute times are sensitive to the host.

The [100-shard composite sample](composite100-replay.md) adds 112 pairs
over the 14 checkpoints starting at v27. Q15 went from 1,387 to 368 ms,
0.48× to 1.55× against DuckDB. DuckDB took 576 ms at v47, putting the
2× budget at 288 ms. This replay leaves an 80 ms gap. The separate
expanded run had a larger gap. Mac load ranged from 22 to 34 here.

```sh
for panel in grouped8 composite8 grouped100 composite100
do
    .venv/bin/python benchmarks/vm/retrospective.py "$panel" "benchmarks/results/goal/history-$panel" --verify-only
    .venv/bin/python benchmarks/vm/history_summary.py "$panel"
done
```

## Chained filters and ranking

The [Q37 and Q38 replays](filtered100-replay.md) cover all 19 builds from
v29 through v47 on the same 100 original files. In v33 the median URL
ranking went from 90.65 to 36.74 ms and Title went from 49.44 to
17.57 ms. v33 introduced page sharing and dictionary masks. With both
changes in one build, the replay cannot assign credit to just one.
Q37 reached 2.10× in v40 and 1.56× in v47. Check the separate
[three-engine result](balanced47.md) at 2.11× for v47 before interpreting
the dip. The replay and full panel have different run orders.

```sh
.venv/bin/python benchmarks/vm/retrospective.py filtered100 benchmarks/results/goal/history-filtered100 --verify-only
.venv/bin/python benchmarks/vm/history_summary.py filtered100
```

## Eligibility for the other nine queries

The extended aggregate syntax first ran in parallel in v3. The
[taxi](history-check-5.log), [regions](history-check-6.log) and
[lineitem](history-check-7.log) warmup checks used the original panel
commands. v6 remains excluded from these replays. The three-value taxi
comparison above has a different output and reaches back to v1.

The [count-only eligibility check](history-eligibility.log) tried each
unchanged command on compatible data from its earliest plausible build.
v10 could scan the wide input and v15 introduced string filters. Neither
could return the exact count-only CSV requested by these queries. All
six commands first matched in v18, which introduced the `*` measure.
Versions that rejected a command have no timings for it. Q2 and Q8
use the 100 original ClickBench shards, as does Q21. The three nonempty
string counts use eight projected Snappy shards.

```sh
benchmarks/vm/guests.sh apple bash /scripts/vm/history_eligibility.sh
```

The [three extended aggregates](measures-replay.md) start at v3,
the first version supporting the parallel command and the extended
output. In 1,056 checked pairs across 44 builds, taxi fell from
63.29 to 10.46 ms, regions from 15.66 to 4.13 ms and SF10 lineitem
from 183.33 to 44.90 ms. All three lost to DuckDB in v3 and cleared
2× in both orders in v47. The taxi result on the default history
view includes only three fields and starts at v1. Choose the extended
aggregate view for the release query including extrema and average.

[Advertising counts](advertising-replay.md) contribute 480 pairs and
[nonempty string counts](strings-replay.md) another 720. Both include
all 30 versions from v18 through v47. Q2 went from 18.87 ms to 4.04 ms
between v32 and v33 while DuckDB moved from 27.16 ms to 29.06 ms.
The URL projection reproduces a regression on the same current guest.
It went from 10.39 ms in v45 to 24.99 ms in v46 and back to 10.32 ms in
v47 after the statistics fix. DuckDB stayed between 48 and 52 ms for
the three medians. The Title query misses the 2× target at v47 by the
median of paired speedups (1.98×) even though it won all eight rounds.

## Completed query coverage

[Q21](substring-replay.md) brings the total to 5,912 measured pairs.
The URL search checks for the six bytes of `google` on all 100 original
shards. The 17 versions were selected before measuring. The replay’s
paired medians moved from 0.99× at v32 to 2.17× at v34. ZeroLang went
from 1,247 to 570 ms and DuckDB from 1,254 to 1,218 ms. Every sampled
version from v34 on reached at least 2× in each order. Latency fluctuated
across builds. For example, v40 at 456 ms and v47 at 545 ms both won
all eight pairs.

Each of the 18 release queries and eight additional inputs has a
separate history in [Both engines](../../../PROGRESS.html#progress).
Choose a row in Query results for its trend. Select Both engines to see
the two median times and their middle 50% ranges. A gap at v6 marks a
known layout error. The histories describe individual capabilities
at compatible versions. The original panel measurements include only
versions with every query in that panel.
