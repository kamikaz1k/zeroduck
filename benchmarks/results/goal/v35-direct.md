### v35 versus DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

| Case | DuckDB | v35 | vs DuckDB | Wins vs DuckDB |
|---|---:|---:|---:|---:|
| NYC taxi | 43.18 | 16.73 | 2.25× | 10/10 |
| Hits regions | 10.91 | 6.88 | 1.67× | 10/10 |
| SF10 lineitem | 156.66 | 73.49 | 2.12× | 10/10 |
| Q2 count | 32.93 | 5.61 | 5.84× | 10/10 |
| Q8 grouped count | 39.39 | 4.24 | 9.04× | 10/10 |
| URL nonempty | 70.27 | 39.07 | 1.92× | 10/10 |
| Title nonempty | 158.18 | 123.49 | 1.56× | 9/10 |
| Model nonempty | 16.94 | 5.72 | 2.84× | 9/10 |
| Q37 URL ranking | 66.47 | 54.88 | 1.27× | 10/10 |
| Q38 Title ranking | 36.43 | 20.15 | 1.72× | 10/10 |
| Q5 distinct users | 483.36 | 295.50 | 1.64× | 10/10 |
| Q6 distinct phrases | 500.15 | 578.34 | 0.85× | 3/10 |
| Q13 phrase ranking | 470.72 | 632.62 | 0.77× | 1/10 |
| Q21 URL contains | 1538.85 | 526.35 | 2.75× | 10/10 |

The geometric mean against DuckDB was **2.05×**. The candidate won 12 of 14 paired medians and reached 2× on 6. The ratio of summed per-query medians was 1.52× (3,624.4 ms for DuckDB and 2,383.1 ms for the candidate).

[v35-direct](v35-direct.csv)

