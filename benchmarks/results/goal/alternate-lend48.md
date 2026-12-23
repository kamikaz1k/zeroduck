# direct-lend, v47 and DuckDB on matched sequences of 14 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

These 14 additional queries read original shards 92–99, with 7,997,497 rows in total. The file contents overlap the full suite. These queries use different columns and combinations. Their results are separate from the original 14 and expanded 18. Both v47 schedules matched independent DuckDB answers before timing.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 1.891× | 586.3 | 961.1 | 1.639× | +105.8 | 1.686× | 0/12 | +99.9 |
| A | All | direct-lend | 1.926× | 584.2 | 961.1 | 1.645× | +103.6 | 1.573× | 1/12 | +135.1 |
| B | All | v47 | 1.927× | 615.8 | 1000.2 | 1.624× | +115.7 | 1.682× | 0/12 | +101.4 |
| B | All | direct-lend | 1.986× | 546.2 | 1000.2 | 1.831× | +46.1 | 1.844× | 3/12 | +49.0 |
| Both | All | v47 | 1.908× | 588.3 | 979.6 | 1.665× | +98.5 | 1.682× | 0/24 | +100.8 |
| Both | All | direct-lend | 1.961× | 554.8 | 979.6 | 1.766× | +65.0 | 1.711× | 4/24 | +79.9 |

## Paired change from v47

direct-lend won 13 of 24 passes, with a median ratio of 1.022× and a paired time saving of +11.1 ms. 4 passes crossed 2× in the favorable direction and 0 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 19.37 | 39.01 | 18.58 | 1.011× | 1.024× | 1.011× | 2.120× | 12/24 | -0.92 |
| Users by agent | 19.39 | 37.80 | 18.44 | 1.093× | 0.982× | 1.049× | 2.016× | 14/24 | -0.46 |
| Users by language | 22.34 | 44.88 | 19.80 | 1.131× | 0.946× | 1.068× | 2.265× | 14/24 | -2.64 |
| Users by campaign source | 9.10 | 12.86 | 8.65 | 1.025× | 0.979× | 0.995× | 1.380× | 12/24 | +2.22 |
| Top titles by users | 137.46 | 282.10 | 134.24 | 0.992× | 1.022× | 1.005× | 2.144× | 13/24 | -6.81 |
| Country and OS | 22.00 | 23.97 | 21.05 | 0.969× | 1.172× | 1.082× | 1.183× | 14/24 | +9.06 |
| Minor version and OS | 26.06 | 24.59 | 26.86 | 1.040× | 0.837× | 0.987× | 1.007× | 11/24 | +14.56 |
| Original URL and search engine | 115.58 | 105.00 | 100.88 | 0.996× | 1.163× | 1.080× | 1.024× | 13/24 | +48.38 |
| Distinct original URLs | 77.12 | 97.49 | 74.74 | 0.827× | 1.425× | 1.106× | 1.307× | 14/24 | +26.00 |
| Distinct titles | 91.12 | 135.74 | 81.61 | 0.999× | 1.315× | 1.053× | 1.553× | 14/24 | +13.74 |
| Distinct campaigns | 1.89 | 7.06 | 1.94 | 0.920× | 0.985× | 0.927× | 3.640× | 9/24 | -1.59 |
| Distinct client addresses | 10.20 | 32.57 | 10.50 | 0.898× | 1.151× | 0.940× | 3.055× | 10/24 | -5.79 |
| Referer contains www. | 31.04 | 109.37 | 31.64 | 0.980× | 1.003× | 0.980× | 3.363× | 10/24 | -23.04 |
| Original URL starts with https:// | 5.57 | 27.10 | 5.83 | 1.016× | 1.045× | 1.016× | 4.688× | 13/24 | -7.71 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 582.5 | 1032.3 | 612.4 | 0.951× | 1.686× | +96.2 | 3.70 / 6.75 / 3.80 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 533.4 | 1061.6 | 831.0 | 0.642× | 1.277× | +300.2 | 3.30 / 7.06 / 5.53 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 594.0 | 944.1 | 646.0 | 0.920× | 1.462× | +173.9 | 3.67 / 6.37 / 4.08 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 750.6 | 1002.2 | 1117.2 | 0.672× | 0.897× | +616.1 | 4.75 / 6.61 / 7.75 | 0.0 / 6.8 / 0.0 |
| A5 | 210 | 538.0 | 1014.2 | 602.1 | 0.893× | 1.684× | +95.0 | 3.33 / 6.76 / 3.91 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 2558.6 | 956.2 | 562.1 | 4.552× | 1.701× | +84.0 | 17.35 / 6.54 / 3.62 | 0.0 / 0.0 / 0.0 |
| A7 | 120 | 633.3 | 1088.2 | 798.9 | 0.793× | 1.362× | +254.8 | 3.98 / 7.22 / 5.25 | 0.0 / 0.0 / 0.0 |
| A8 | 201 | 593.9 | 931.4 | 790.6 | 0.751× | 1.178× | +324.9 | 3.78 / 6.36 / 5.02 | 0.0 / 0.0 / 0.0 |
| A9 | 012 | 531.9 | 935.8 | 534.0 | 0.996× | 1.752× | +66.1 | 3.27 / 6.25 / 3.44 | 0.0 / 0.0 / 0.0 |
| A10 | 021 | 562.8 | 930.9 | 494.3 | 1.138× | 1.883× | +28.9 | 3.56 / 6.14 / 3.16 | 0.0 / 0.0 / 0.0 |
| A11 | 210 | 725.0 | 1245.0 | 511.4 | 1.418× | 2.435× | -111.1 | 4.37 / 8.28 / 3.29 | 0.0 / 0.0 / 0.0 |
| A12 | 102 | 724.1 | 965.0 | 685.5 | 1.056× | 1.408× | +203.0 | 4.65 / 6.42 / 4.46 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 529.6 | 975.8 | 512.5 | 1.033× | 1.904× | +24.6 | 3.35 / 6.42 / 3.31 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 646.4 | 1124.2 | 561.0 | 1.152× | 2.004× | -1.1 | 3.61 / 7.31 / 3.59 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 618.7 | 1023.2 | 535.5 | 1.155× | 1.911× | +23.9 | 3.85 / 6.88 / 3.38 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 700.2 | 978.6 | 550.5 | 1.272× | 1.778× | +61.2 | 4.46 / 6.32 / 3.52 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 1377.8 | 1180.3 | 510.1 | 2.701× | 2.314× | -80.0 | 9.19 / 7.94 / 3.28 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 717.0 | 1226.3 | 513.8 | 1.395× | 2.387× | -99.4 | 4.54 / 8.25 / 3.23 | 0.0 / 6.0 / 0.0 |
| B7 | 021 | 655.9 | 1239.4 | 668.1 | 0.982× | 1.855× | +48.4 | 4.14 / 8.27 / 4.26 | 0.0 / 0.0 / 0.0 |
| B8 | 210 | 513.0 | 934.1 | 542.8 | 0.945× | 1.721× | +75.8 | 3.21 / 5.99 / 3.46 | 0.0 / 0.0 / 0.0 |
| B9 | 102 | 529.6 | 860.9 | 524.4 | 1.010× | 1.642× | +94.0 | 3.21 / 5.72 / 3.38 | 0.0 / 0.0 / 0.0 |
| B10 | 120 | 555.3 | 1037.3 | 1343.2 | 0.413× | 0.772× | +824.5 | 3.44 / 6.97 / 9.26 | 0.0 / 0.0 / 0.0 |
| B11 | 201 | 2369.2 | 1786.9 | 1073.7 | 2.207× | 1.664× | +180.2 | 16.26 / 12.14 / 6.95 | 0.0 / 0.0 / 0.0 |
| B12 | 012 | 883.9 | 1094.4 | 596.9 | 1.481× | 1.833× | +49.7 | 5.55 / 7.30 / 3.71 | 0.0 / 3.7 / 0.0 |

[Forward](alternate-lend48-a.csv) · [Reverse](alternate-lend48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [alternate-lend48-a-load](alternate-lend48-a-load.csv) | 156 | 0 | 1,000 | 6 | 22,284 | 22,802 | [Before](alternate-lend48-a-load-start.txt) · [After](alternate-lend48-a-load-end.txt) |
| [alternate-lend48-b-load](alternate-lend48-b-load.csv) | 70 | 0 | 722 | 7 | 28,800 | 29,704 | [Before](alternate-lend48-b-load-start.txt) · [After](alternate-lend48-b-load-end.txt) |
