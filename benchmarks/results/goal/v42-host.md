### v42 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v42 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 32.98 | 11.61 | 2.80× | 8/8 |
| Hits regions | 9.67 | 4.69 | 2.12× | 8/8 |
| SF10 lineitem | 116.72 | 47.16 | 2.49× | 8/8 |
| Q2 count | 43.80 | 16.45 | 2.67× | 8/8 |
| Q8 grouped count | 54.99 | 20.41 | 2.77× | 8/8 |
| URL nonempty | 63.68 | 13.08 | 4.62× | 8/8 |
| Title nonempty | 86.34 | 52.84 | 1.81× | 8/8 |
| Model nonempty | 4.05 | 0.92 | 4.25× | 8/8 |
| Q37 URL ranking | 90.32 | 43.11 | 2.02× | 8/8 |
| Q38 Title ranking | 46.47 | 22.94 | 2.07× | 8/8 |
| Q5 distinct users | 387.61 | 211.67 | 1.85× | 8/8 |
| Q6 distinct phrases | 482.04 | 477.39 | 1.09× | 6/8 |
| Q13 phrase ranking | 561.78 | 477.47 | 1.21× | 6/8 |
| Q21 URL contains | 1498.28 | 939.58 | 1.52× | 7/8 |

The geometric mean against DuckDB was **2.19×**. The candidate won 14 of 14 paired medians and reached 2× on 9. The ratio of summed per-query medians was 1.49× (3,478.7 ms for DuckDB and 2,339.3 ms for the candidate).

[v42-host-a](v42-host-a.csv) · [v42-host-b](v42-host-b.csv)

