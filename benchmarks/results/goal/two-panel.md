### snap-two versus v32 and DuckDB

Warm medians in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

| Case | v32 | DuckDB | Candidate | vs v32 | vs DuckDB | Wins vs v32 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 25.49 | 29.78 | 12.97 | 2.10× | 2.37× | 6/6 | 6/6 |
| Hits regions | 7.30 | 8.88 | 5.57 | 1.32× | 1.61× | 6/6 | 6/6 |
| SF10 lineitem | 122.72 | 144.00 | 77.82 | 1.57× | 1.87× | 6/6 | 6/6 |
| Q2 count | 19.53 | 27.56 | 3.79 | 5.21× | 7.38× | 6/6 | 6/6 |
| Q8 grouped count | 41.94 | 46.33 | 8.43 | 5.04× | 7.46× | 6/6 | 6/6 |
| URL nonempty | 62.73 | 65.88 | 50.55 | 1.32× | 1.51× | 4/6 | 5/6 |
| Title nonempty | 87.40 | 79.26 | 79.42 | 1.12× | 1.05× | 5/6 | 4/6 |
| Model nonempty | 2.74 | 3.99 | 2.91 | 0.98× | 1.50× | 3/6 | 6/6 |
| Q37 URL ranking | 98.61 | 58.15 | 36.99 | 2.63× | 1.50× | 6/6 | 6/6 |
| Q38 Title ranking | 51.67 | 35.34 | 19.07 | 2.68× | 1.90× | 6/6 | 6/6 |
| Q5 distinct users | 443.79 | 408.14 | 218.03 | 2.12× | 1.56× | 5/6 | 5/6 |
| Q6 distinct phrases | 887.38 | 665.80 | 860.42 | 0.75× | 0.93× | 2/6 | 2/6 |
| Q13 phrase ranking | 667.40 | 433.36 | 522.50 | 1.12× | 0.79× | 6/6 | 1/6 |
| Q21 URL contains | 1869.71 | 1894.21 | 961.48 | 2.17× | 2.09× | 6/6 | 6/6 |

The geometric mean against DuckDB was **1.87×** (0.99× for v32). The candidate won 12 of 14 paired medians and reached 2× on 4. The ratio of summed per-query medians was 1.36× (3,900.7 ms for DuckDB and 2,860.0 ms for the candidate).

[two-panel](two-panel.csv)

