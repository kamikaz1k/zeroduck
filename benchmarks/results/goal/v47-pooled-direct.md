Pooled 3 complete v47 campaigns for Core 14. [All runs and host load](v47-pooled.md)

### v47 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v47 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 48.36 | 17.70 | 2.67× | 60/60 |
| Hits regions | 11.82 | 6.13 | 1.95× | 58/60 |
| SF10 lineitem | 144.83 | 55.14 | 2.66× | 60/60 |
| Q2 count | 34.64 | 4.81 | 7.54× | 60/60 |
| Q8 grouped count | 41.17 | 4.25 | 9.12× | 60/60 |
| URL nonempty | 72.81 | 13.11 | 5.38× | 59/60 |
| Title nonempty | 113.27 | 50.18 | 2.16× | 58/60 |
| Model nonempty | 5.43 | 1.30 | 4.11× | 60/60 |
| Q37 URL ranking | 66.50 | 30.50 | 2.02× | 56/60 |
| Q38 Title ranking | 39.23 | 14.57 | 2.64× | 60/60 |
| Q5 distinct users | 404.33 | 138.87 | 2.66× | 54/60 |
| Q6 distinct phrases | 613.77 | 431.47 | 1.37× | 45/60 |
| Q13 phrase ranking | 611.48 | 410.55 | 1.55× | 49/60 |
| Q21 URL contains | 1820.95 | 538.78 | 3.24× | 58/60 |

The geometric mean against DuckDB was **2.98×**. The candidate won 14 of 14 paired medians and reached 2× on 11. The ratio of summed per-query medians was 2.35× (4,028.6 ms for DuckDB and 1,717.4 ms for the candidate).

[v47-direct-a](v47-direct-a.csv) · [v47-direct-b](v47-direct-b.csv) · [v47-repeat-direct-a](v47-repeat-direct-a.csv) · [v47-repeat-direct-b](v47-repeat-direct-b.csv) · [v47-third-direct-a](v47-third-direct-a.csv) · [v47-third-direct-b](v47-third-direct-b.csv)

