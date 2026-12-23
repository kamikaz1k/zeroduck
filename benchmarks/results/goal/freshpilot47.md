# channel-fresh, v47 and DuckDB on matched sequences of 6 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

The session launches on the first query of each pass and shuts down on the last. Both costs and the request and response transfers are timed. The session releases its query mappings before each reply. The v47 control runs in a separate process for every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 3.344× | 111.9 | 341.1 | 3.047× | -58.6 | 2.913× | 6/6 | -50.2 |
| A | All | channel-fresh | 3.625× | 108.2 | 341.1 | 3.151× | -62.3 | 3.188× | 6/6 | -63.1 |
| B | All | v47 | 3.112× | 118.7 | 322.7 | 2.719× | -42.7 | 2.749× | 5/6 | -39.9 |
| B | All | channel-fresh | 3.104× | 122.7 | 322.7 | 2.631× | -38.7 | 2.628× | 5/6 | -35.3 |
| Both | All | v47 | 3.143× | 112.4 | 329.3 | 2.930× | -52.3 | 2.913× | 11/12 | -50.2 |
| Both | All | channel-fresh | 3.380× | 114.2 | 329.3 | 2.884× | -50.4 | 3.084× | 11/12 | -56.3 |

## Paired change from v47

channel-fresh won 7 of 12 passes, with a median ratio of 1.032× and a paired time saving of +3.8 ms. 1 passes crossed 2× in the favorable direction and 1 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 11.82 | 38.68 | 12.01 | 1.098× | 0.969× | 0.996× | 3.511× | 6/12 | -7.33 |
| Hits regions | 4.65 | 10.47 | 4.32 | 1.129× | 1.082× | 1.082× | 2.436× | 8/12 | -0.92 |
| Q8 grouped count | 3.49 | 31.48 | 3.70 | 1.027× | 0.948× | 0.948× | 9.378× | 6/12 | -12.04 |
| Q37 URL ranking | 26.86 | 60.74 | 28.26 | 0.980× | 0.976× | 0.980× | 2.274× | 6/12 | -2.11 |
| Q38 Title ranking | 13.54 | 37.03 | 13.19 | 1.015× | 0.981× | 0.983× | 2.846× | 6/12 | -5.32 |
| Q11 distinct users by model | 52.01 | 150.88 | 52.71 | 1.072× | 0.991× | 1.051× | 2.874× | 7/12 | -22.73 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 105.9 | 309.1 | 103.5 | 1.023× | 2.986× | -51.1 | 0.67 / 1.93 / 0.65 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 103.7 | 515.9 | 110.7 | 0.937× | 4.662× | -147.3 | 0.65 / 3.08 / 0.69 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 114.2 | 331.9 | 104.3 | 1.095× | 3.182× | -61.6 | 0.72 / 2.15 / 0.65 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 107.9 | 337.9 | 149.9 | 0.720× | 2.254× | -19.0 | 0.69 / 2.15 / 0.96 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 166.7 | 345.8 | 108.3 | 1.539× | 3.194× | -64.6 | 1.07 / 2.24 / 0.67 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 141.9 | 370.0 | 112.4 | 1.263× | 3.293× | -72.6 | 0.90 / 2.39 / 0.71 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 125.4 | 891.3 | 128.0 | 0.980× | 6.964× | -317.7 | 0.82 / 5.63 / 0.81 | 0.0 / 1.2 / 0.0 |
| B2 | 210 | 106.6 | 320.0 | 189.7 | 0.562× | 1.687× | +29.7 | 0.67 / 2.03 / 1.22 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 131.0 | 290.6 | 110.8 | 1.182× | 2.622× | -34.5 | 0.85 / 1.81 / 0.70 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 106.9 | 266.6 | 117.3 | 0.911× | 2.273× | -16.0 | 0.67 / 1.66 / 0.73 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 156.8 | 299.5 | 113.7 | 1.379× | 2.634× | -36.1 | 1.03 / 1.95 / 0.71 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 130.7 | 431.0 | 125.5 | 1.041× | 3.434× | -90.0 | 0.79 / 2.77 / 0.79 | 0.0 / 0.0 / 0.0 |

[Forward](freshpilot47-a.csv) · [Reverse](freshpilot47-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [freshpilot47-a-load](freshpilot47-a-load.csv) | 5 | 0 | 16 | 1 | 3,176 | 2,830 | [Before](freshpilot47-a-load-start.txt) · [After](freshpilot47-a-load-end.txt) |
| [freshpilot47-b-load](freshpilot47-b-load.csv) | 21 | 0 | 318 | 1 | 2,732 | 4,383 | [Before](freshpilot47-b-load-start.txt) · [After](freshpilot47-b-load-end.txt) |
