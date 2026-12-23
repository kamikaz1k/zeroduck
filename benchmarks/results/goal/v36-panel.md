### v36 versus v32 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v32 | DuckDB | Candidate | vs v32 | vs DuckDB | Wins vs v32 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 25.25 | 28.66 | 13.04 | 1.95× | 2.20× | 6/6 | 6/6 |
| Hits regions | 6.70 | 8.02 | 4.21 | 1.62× | 1.95× | 6/6 | 6/6 |
| SF10 lineitem | 106.38 | 107.99 | 58.83 | 1.81× | 1.83× | 5/6 | 5/6 |
| Q2 count | 27.67 | 39.24 | 5.09 | 5.19× | 7.41× | 6/6 | 6/6 |
| Q8 grouped count | 16.11 | 26.47 | 3.00 | 5.36× | 8.86× | 6/6 | 6/6 |
| URL nonempty | 47.52 | 52.22 | 29.06 | 1.66× | 1.80× | 6/6 | 6/6 |
| Title nonempty | 87.16 | 76.97 | 71.98 | 1.23× | 1.08× | 6/6 | 4/6 |
| Model nonempty | 2.43 | 3.65 | 1.02 | 2.40× | 3.45× | 6/6 | 6/6 |
| Q37 URL ranking | 89.91 | 52.99 | 32.70 | 2.78× | 1.63× | 6/6 | 6/6 |
| Q38 Title ranking | 46.25 | 33.14 | 16.10 | 2.87× | 2.06× | 6/6 | 6/6 |
| Q5 distinct users | 414.93 | 354.39 | 258.79 | 1.79× | 1.55× | 6/6 | 6/6 |
| Q6 distinct phrases | 580.62 | 440.92 | 315.09 | 1.70× | 1.30× | 6/6 | 5/6 |
| Q13 phrase ranking | 540.10 | 396.52 | 365.77 | 1.56× | 1.14× | 6/6 | 4/6 |
| Q21 URL contains | 1145.79 | 1220.94 | 432.86 | 2.56× | 2.79× | 6/6 | 6/6 |

The geometric mean against DuckDB was **2.23×** (0.99× for v32). The candidate won 14 of 14 paired medians and reached 2× on 6. The ratio of summed per-query medians was 1.77× (2,842.1 ms for DuckDB and 1,607.5 ms for the candidate).

[v36-panel](v36-panel.csv)

