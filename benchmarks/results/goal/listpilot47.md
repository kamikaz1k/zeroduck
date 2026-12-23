# control-copy, v47 and DuckDB on matched sequences of 6 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

The two ZeroLang executables are byte-identical. Their differences measure variation under this particular schedule.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 2.654× | 113.6 | 273.9 | 2.410× | -23.3 | 2.375× | 4/6 | -21.0 |
| A | All | control-copy | 2.861× | 116.8 | 273.9 | 2.344× | -20.1 | 2.493× | 5/6 | -26.8 |
| B | All | v47 | 3.085× | 115.7 | 297.4 | 2.571× | -33.0 | 2.652× | 6/6 | -36.4 |
| B | All | control-copy | 3.278× | 104.8 | 297.4 | 2.838× | -43.9 | 2.690× | 6/6 | -40.9 |
| Both | All | v47 | 2.862× | 113.0 | 280.8 | 2.485× | -27.4 | 2.455× | 10/12 | -24.9 |
| Both | All | control-copy | 2.983× | 111.1 | 280.8 | 2.528× | -29.3 | 2.552× | 11/12 | -31.1 |

## Paired change from v47

control-copy won 8 of 12 passes, with a median ratio of 1.065× and a paired time saving of +7.7 ms. 2 passes crossed 2× in the favorable direction and 1 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 12.32 | 31.62 | 11.09 | 1.041× | 1.271× | 1.161× | 2.772× | 11/12 | -4.72 |
| Hits regions | 4.47 | 9.27 | 4.10 | 1.307× | 1.024× | 1.109× | 2.154× | 10/12 | -0.54 |
| Q8 grouped count | 3.30 | 27.42 | 3.15 | 1.023× | 1.022× | 1.022× | 8.903× | 8/12 | -10.56 |
| Q37 URL ranking | 26.38 | 58.35 | 26.69 | 0.961× | 1.038× | 0.980× | 2.143× | 5/12 | -2.48 |
| Q38 Title ranking | 12.36 | 34.56 | 12.69 | 0.988× | 0.993× | 0.988× | 2.655× | 5/12 | -4.59 |
| Q11 distinct users by model | 54.17 | 119.61 | 53.37 | 0.936× | 1.135× | 1.019× | 2.328× | 6/12 | -6.44 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 109.5 | 277.2 | 139.3 | 0.786× | 1.990× | +0.7 | 0.69 / 1.75 / 0.91 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 321.7 | 322.8 | 127.4 | 2.525× | 2.534× | -34.0 | 2.25 / 2.09 / 0.80 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 230.4 | 384.0 | 128.1 | 1.798× | 2.998× | -63.9 | 1.40 / 2.39 / 0.83 | 0.0 / 85.3 / 0.0 |
| A4 | 021 | 112.5 | 271.7 | 110.5 | 1.018× | 2.457× | -25.3 | 0.69 / 1.67 / 0.70 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 104.6 | 270.2 | 106.8 | 0.979× | 2.529× | -28.3 | 0.64 / 1.69 / 0.66 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 111.3 | 260.0 | 118.7 | 0.938× | 2.191× | -11.3 | 0.69 / 1.64 / 0.72 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 123.9 | 265.0 | 99.8 | 1.241× | 2.654× | -32.6 | 0.81 / 1.67 / 0.63 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 114.4 | 321.5 | 102.2 | 1.120× | 3.147× | -58.6 | 0.71 / 1.91 / 0.63 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 118.8 | 350.0 | 104.8 | 1.134× | 3.340× | -70.2 | 0.76 / 2.19 / 0.66 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 107.0 | 267.0 | 103.9 | 1.030× | 2.571× | -29.6 | 0.67 / 1.66 / 0.65 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 164.9 | 332.4 | 150.0 | 1.099× | 2.216× | -16.2 | 1.08 / 2.11 / 0.98 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 106.9 | 369.2 | 135.5 | 0.789× | 2.726× | -49.1 | 0.67 / 2.33 / 0.88 | 0.0 / 0.0 / 0.0 |

[Forward](listpilot47-a.csv) · [Reverse](listpilot47-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [listpilot47-a-load](listpilot47-a-load.csv) | 2 | 0 | 521 | 0 | 3,070 | 3,415 | [Before](listpilot47-a-load-start.txt) · [After](listpilot47-a-load-end.txt) |
| [listpilot47-b-load](listpilot47-b-load.csv) | 2 | 0 | 8 | 1 | 3,020 | 2,755 | [Before](listpilot47-b-load-start.txt) · [After](listpilot47-b-load-end.txt) |
