### v46 versus v45 and DuckDB

Separate 18-query panel including four additional full reports. Each report checks descending counts and the full set of ten rows. Only the order among tied counts can vary.

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 12.50 | 35.04 | 12.39 | 1.01× | 2.70× | 8/12 | 12/12 |
| Hits regions | 4.23 | 9.48 | 4.23 | 0.99× | 2.14× | 6/12 | 12/12 |
| SF10 lineitem | 45.85 | 124.62 | 46.31 | 0.99× | 2.72× | 5/12 | 12/12 |
| Q2 count | 4.77 | 39.16 | 5.73 | 0.80× | 7.04× | 4/12 | 12/12 |
| Q8 grouped count | 4.93 | 51.39 | 4.99 | 0.99× | 9.39× | 5/12 | 12/12 |
| URL nonempty | 12.21 | 69.18 | 32.81 | 0.37× | 2.04× | 1/12 | 12/12 |
| Title nonempty | 43.54 | 113.47 | 53.22 | 0.78× | 1.79× | 0/12 | 12/12 |
| Model nonempty | 1.15 | 4.99 | 1.13 | 0.99× | 4.35× | 5/12 | 12/12 |
| Q37 URL ranking | 31.96 | 70.16 | 37.04 | 0.89× | 1.98× | 3/12 | 10/12 |
| Q38 Title ranking | 14.97 | 38.83 | 15.70 | 0.98× | 2.58× | 4/12 | 12/12 |
| Q5 distinct users | 132.69 | 516.54 | 168.67 | 0.90× | 2.76× | 5/12 | 12/12 |
| Q6 distinct phrases | 328.86 | 527.37 | 318.54 | 1.09× | 1.75× | 7/12 | 12/12 |
| Q13 phrase ranking | 495.54 | 675.17 | 387.12 | 1.10× | 1.57× | 7/12 | 9/12 |
| Q21 URL contains | 608.01 | 2178.35 | 682.59 | 0.80× | 2.88× | 5/12 | 12/12 |
| Q9 distinct users by region | 334.59 | 603.85 | 422.62 | 0.94× | 1.85× | 6/12 | 9/12 |
| Q11 distinct users by model | 91.74 | 183.26 | 74.90 | 1.16× | 2.29× | 9/12 | 12/12 |
| Q14 distinct users by phrase | 759.05 | 1457.24 | 626.44 | 1.05× | 2.42× | 6/12 | 12/12 |
| Q15 engine and phrase ranking | 671.70 | 1017.31 | 610.54 | 1.21× | 1.65× | 9/12 | 11/12 |

The geometric mean against DuckDB was **2.61×** (2.75× for v45). The candidate won 18 of 18 paired medians and reached 2× on 12. The ratio of summed per-query medians was 2.20× (7,715.4 ms for DuckDB and 3,505.0 ms for the candidate).

[paired46-a](paired46-a.csv) · [paired46-b](paired46-b.csv)

