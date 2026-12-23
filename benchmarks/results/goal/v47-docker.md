### v47 versus v32 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v32 | DuckDB | Candidate | vs v32 | vs DuckDB | Wins vs v32 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 96.07 | 187.99 | 44.42 | 2.42× | 2.67× | 12/12 | 12/12 |
| Hits regions | 19.54 | 23.51 | 15.43 | 1.33× | 1.63× | 11/12 | 11/12 |
| SF10 lineitem | 303.77 | 498.77 | 82.72 | 2.21× | 4.32× | 9/12 | 12/12 |
| Q2 count | 87.40 | 119.70 | 49.65 | 2.15× | 2.88× | 11/12 | 12/12 |
| Q8 grouped count | 53.89 | 66.93 | 23.87 | 1.98× | 3.09× | 11/12 | 12/12 |
| URL nonempty | 103.51 | 179.61 | 19.17 | 5.53× | 8.07× | 12/12 | 12/12 |
| Title nonempty | 109.45 | 203.43 | 47.76 | 2.26× | 4.32× | 12/12 | 12/12 |
| Model nonempty | 6.85 | 12.73 | 3.42 | 2.20× | 4.35× | 12/12 | 12/12 |
| Q37 URL ranking | 123.41 | 132.41 | 62.04 | 2.21× | 2.33× | 12/12 | 12/12 |
| Q38 Title ranking | 84.73 | 89.89 | 31.31 | 2.54× | 2.40× | 11/12 | 11/12 |
| Q5 distinct users | 711.27 | 1019.01 | 281.04 | 2.56× | 2.74× | 11/12 | 11/12 |
| Q6 distinct phrases | 1638.69 | 1367.69 | 788.07 | 1.79× | 1.21× | 9/12 | 9/12 |
| Q13 phrase ranking | 1457.39 | 1409.99 | 568.24 | 1.97× | 1.95× | 10/12 | 9/12 |
| Q21 URL contains | 8781.06 | 9404.06 | 7155.56 | 1.26× | 1.71× | 8/12 | 9/12 |

The geometric mean against DuckDB was **2.77×** (1.25× for v32). The candidate won 14 of 14 paired medians and reached 2× on 10. The ratio of summed per-query medians was 1.60× (14,715.7 ms for DuckDB and 9,172.7 ms for the candidate).

[v47-docker-a](v47-docker-a.csv) · [v47-docker-b](v47-docker-b.csv)

