### v42 versus v32 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v32 | DuckDB | Candidate | vs v32 | vs DuckDB | Wins vs v32 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 27.23 | 37.72 | 13.99 | 1.99× | 2.72× | 12/12 | 12/12 |
| Hits regions | 7.49 | 9.58 | 4.56 | 1.62× | 2.08× | 12/12 | 12/12 |
| SF10 lineitem | 110.64 | 118.02 | 45.41 | 2.44× | 2.61× | 12/12 | 12/12 |
| Q2 count | 22.92 | 30.02 | 3.96 | 5.55× | 7.09× | 12/12 | 12/12 |
| Q8 grouped count | 17.70 | 29.05 | 3.25 | 5.47× | 8.71× | 12/12 | 12/12 |
| URL nonempty | 61.32 | 56.85 | 11.30 | 4.71× | 4.72× | 12/12 | 12/12 |
| Title nonempty | 99.47 | 106.04 | 41.65 | 2.37× | 2.13× | 12/12 | 12/12 |
| Model nonempty | 3.38 | 4.76 | 1.16 | 2.91× | 4.20× | 12/12 | 12/12 |
| Q37 URL ranking | 92.85 | 54.46 | 25.69 | 3.60× | 2.09× | 12/12 | 12/12 |
| Q38 Title ranking | 49.38 | 35.21 | 12.52 | 3.83× | 2.64× | 12/12 | 12/12 |
| Q5 distinct users | 406.91 | 315.69 | 115.03 | 3.47× | 2.80× | 12/12 | 12/12 |
| Q6 distinct phrases | 593.40 | 430.34 | 291.73 | 1.91× | 1.48× | 12/12 | 12/12 |
| Q13 phrase ranking | 757.93 | 434.41 | 331.79 | 2.16× | 1.26× | 12/12 | 12/12 |
| Q21 URL contains | 1174.59 | 1426.54 | 437.12 | 2.71× | 2.97× | 11/12 | 12/12 |

The geometric mean against DuckDB was **2.92×** (0.98× for v32). The candidate won 14 of 14 paired medians and reached 2× on 12. The ratio of summed per-query medians was 2.31× (3,088.7 ms for DuckDB and 1,339.2 ms for the candidate).

[v42-apple-a](v42-apple-a.csv) · [v42-apple-b](v42-apple-b.csv)

