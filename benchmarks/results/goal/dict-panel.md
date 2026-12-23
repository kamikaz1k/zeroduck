### snap-dict versus v32 and DuckDB

Warm medians in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

| Case | v32 | DuckDB | Candidate | vs v32 | vs DuckDB | Wins vs v32 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 25.12 | 28.45 | 13.02 | 1.96× | 2.26× | 6/6 | 6/6 |
| Hits regions | 6.77 | 8.35 | 4.97 | 1.44× | 1.69× | 6/6 | 6/6 |
| SF10 lineitem | 108.00 | 118.35 | 59.37 | 1.82× | 1.94× | 6/6 | 6/6 |
| Q2 count | 18.92 | 25.03 | 3.63 | 5.47× | 7.01× | 6/6 | 6/6 |
| Q8 grouped count | 16.76 | 26.87 | 2.91 | 5.71× | 9.26× | 6/6 | 6/6 |
| URL nonempty | 46.14 | 46.20 | 29.96 | 1.54× | 1.55× | 6/6 | 6/6 |
| Title nonempty | 87.66 | 78.26 | 68.98 | 1.28× | 1.13× | 6/6 | 5/6 |
| Model nonempty | 2.33 | 3.66 | 2.33 | 1.00× | 1.57× | 3/6 | 6/6 |
| Q37 URL ranking | 94.53 | 55.46 | 33.67 | 2.79× | 1.68× | 6/6 | 6/6 |
| Q38 Title ranking | 48.25 | 35.64 | 18.33 | 2.60× | 2.00× | 6/6 | 6/6 |
| Q5 distinct users | 412.28 | 392.66 | 208.32 | 2.20× | 1.71× | 6/6 | 6/6 |
| Q6 distinct phrases | 528.23 | 463.39 | 502.95 | 1.13× | 0.90× | 4/6 | 1/6 |
| Q13 phrase ranking | 650.56 | 470.69 | 536.76 | 1.18× | 0.89× | 6/6 | 2/6 |
| Q21 URL contains | 1897.04 | 1752.13 | 1275.26 | 1.37× | 1.33× | 6/6 | 6/6 |

The geometric mean against DuckDB was **1.90×** (1.00× for v32). The candidate won 12 of 14 paired medians and reached 2× on 3. The ratio of summed per-query medians was 1.27× (3,505.2 ms for DuckDB and 2,760.5 ms for the candidate).

[dict-panel](dict-panel.csv)

