### v47 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v47 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 88.20 | 40.46 | 2.60× | 8/8 |
| Hits regions | 19.46 | 16.47 | 2.03× | 7/8 |
| SF10 lineitem | 204.19 | 68.70 | 3.00× | 8/8 |
| Q2 count | 107.45 | 36.85 | 2.41× | 8/8 |
| Q8 grouped count | 132.92 | 39.94 | 4.27× | 8/8 |
| URL nonempty | 154.15 | 23.94 | 6.51× | 8/8 |
| Title nonempty | 184.21 | 112.91 | 2.03× | 7/8 |
| Model nonempty | 7.64 | 1.95 | 4.10× | 7/8 |
| Q37 URL ranking | 132.54 | 63.17 | 2.08× | 8/8 |
| Q38 Title ranking | 98.23 | 55.94 | 1.65× | 7/8 |
| Q5 distinct users | 1108.15 | 460.58 | 2.32× | 8/8 |
| Q6 distinct phrases | 1071.61 | 925.99 | 0.99× | 4/8 |
| Q13 phrase ranking | 1302.93 | 931.56 | 1.36× | 6/8 |
| Q21 URL contains | 2855.24 | 2482.95 | 1.33× | 5/8 |

The geometric mean against DuckDB was **2.31×**. The candidate won 13 of 14 paired medians and reached 2× on 10. The ratio of summed per-query medians was 1.42× (7,466.9 ms for DuckDB and 5,261.4 ms for the candidate).

[v47-mounted-a](v47-mounted-a.csv) · [v47-mounted-b](v47-mounted-b.csv)

