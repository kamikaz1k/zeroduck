### v37 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | DuckDB | v37 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 31.73 | 13.75 | 2.29× | 20/20 |
| Hits regions | 10.49 | 5.76 | 1.87× | 19/20 |
| SF10 lineitem | 121.61 | 67.95 | 1.85× | 20/20 |
| Q2 count | 27.02 | 3.71 | 7.45× | 20/20 |
| Q8 grouped count | 31.81 | 3.49 | 9.10× | 20/20 |
| URL nonempty | 45.51 | 27.14 | 1.68× | 20/20 |
| Title nonempty | 79.52 | 64.38 | 1.23× | 20/20 |
| Model nonempty | 5.33 | 1.33 | 3.72× | 20/20 |
| Q37 URL ranking | 54.89 | 34.81 | 1.56× | 20/20 |
| Q38 Title ranking | 32.88 | 16.56 | 1.95× | 20/20 |
| Q5 distinct users | 306.03 | 108.41 | 2.83× | 19/20 |
| Q6 distinct phrases | 398.73 | 304.86 | 1.24× | 16/20 |
| Q13 phrase ranking | 392.16 | 344.60 | 1.12× | 14/20 |
| Q21 URL contains | 1220.37 | 443.67 | 2.69× | 20/20 |

The geometric mean against DuckDB was **2.32×**. The candidate won 14 of 14 paired medians and reached 2× on 6. The ratio of summed per-query medians was 1.91× (2,758.1 ms for DuckDB and 1,440.4 ms for the candidate).

[v37-a](v37-a.csv) · [v37-b](v37-b.csv)

