### v45 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v45 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 37.48 | 13.90 | 2.61× | 20/20 |
| Hits regions | 12.30 | 7.95 | 1.72× | 16/20 |
| SF10 lineitem | 139.15 | 52.07 | 2.75× | 20/20 |
| Q2 count | 38.91 | 5.32 | 7.50× | 20/20 |
| Q8 grouped count | 37.26 | 4.58 | 7.75× | 20/20 |
| URL nonempty | 65.82 | 12.21 | 5.00× | 20/20 |
| Title nonempty | 109.55 | 45.33 | 2.44× | 20/20 |
| Model nonempty | 6.47 | 1.46 | 4.86× | 20/20 |
| Q37 URL ranking | 60.70 | 31.50 | 1.96× | 20/20 |
| Q38 Title ranking | 36.83 | 13.93 | 2.54× | 20/20 |
| Q5 distinct users | 356.25 | 132.42 | 2.66× | 20/20 |
| Q6 distinct phrases | 510.54 | 431.02 | 1.16× | 15/20 |
| Q13 phrase ranking | 450.70 | 432.49 | 1.14× | 12/20 |
| Q21 URL contains | 1361.51 | 484.87 | 2.91× | 20/20 |

The geometric mean against DuckDB was **2.84×**. The candidate won 14 of 14 paired medians and reached 2× on 10. The ratio of summed per-query medians was 1.93× (3,223.5 ms for DuckDB and 1,669.1 ms for the candidate).

[v45-direct-a](v45-direct-a.csv) · [v45-direct-b](v45-direct-b.csv)

