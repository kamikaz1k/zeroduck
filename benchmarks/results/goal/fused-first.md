### fused35 versus v32 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

| Case | v32 | DuckDB | Candidate | vs v32 | vs DuckDB | Wins vs v32 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 25.09 | 28.34 | 12.94 | 1.93× | 2.20× | 6/6 | 6/6 |
| Hits regions | 6.64 | 8.63 | 4.15 | 1.61× | 2.05× | 6/6 | 6/6 |
| SF10 lineitem | 129.10 | 208.30 | 86.19 | 1.64× | 1.91× | 4/6 | 5/6 |
| Q2 count | 27.96 | 32.69 | 4.50 | 6.26× | 7.13× | 6/6 | 6/6 |
| Q8 grouped count | 19.51 | 30.83 | 3.58 | 5.56× | 8.83× | 6/6 | 6/6 |
| URL nonempty | 54.86 | 63.94 | 38.50 | 1.50× | 1.65× | 6/6 | 6/6 |
| Title nonempty | 97.12 | 92.26 | 79.67 | 1.31× | 1.36× | 6/6 | 5/6 |
| Model nonempty | 7.88 | 11.10 | 2.06 | 3.75× | 6.48× | 6/6 | 6/6 |
| Q37 URL ranking | 121.93 | 75.25 | 53.53 | 2.18× | 1.58× | 6/6 | 6/6 |
| Q38 Title ranking | 56.68 | 38.50 | 22.44 | 2.69× | 1.90× | 6/6 | 6/6 |
| Q5 distinct users | 530.24 | 426.09 | 232.68 | 1.95× | 1.86× | 6/6 | 5/6 |
| Q6 distinct phrases | 615.13 | 408.71 | 556.96 | 1.36× | 0.85× | 4/6 | 2/6 |
| Q13 phrase ranking | 745.34 | 549.71 | 560.59 | 1.43× | 0.90× | 5/6 | 1/6 |
| Q21 URL contains | 1232.49 | 1434.59 | 594.89 | 2.13× | 2.53× | 6/6 | 6/6 |

The geometric mean against DuckDB was **2.25×** (1.01× for v32). The candidate won 12 of 14 paired medians and reached 2× on 6. The ratio of summed per-query medians was 1.51× (3,409.0 ms for DuckDB and 2,252.7 ms for the candidate).

[fused-first](fused-first.csv)

