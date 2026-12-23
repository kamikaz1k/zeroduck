### snap-portable versus v35 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v35 | DuckDB | Candidate | vs v35 | vs DuckDB | Wins vs v35 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 31.63 | 47.69 | 28.18 | 1.10× | 1.68× | 5/8 | 8/8 |
| Title nonempty | 63.03 | 87.15 | 64.91 | 0.99× | 1.28× | 3/8 | 8/8 |
| find-url | 40.19 | 115.95 | 38.40 | 1.03× | 2.94× | 6/8 | 8/8 |
| URL-dense-SNAPPY-count | 18.60 | 29.63 | 19.35 | 0.98× | 1.55× | 2/8 | 8/8 |
| Title-dense-SNAPPY-count | 30.24 | 41.64 | 30.37 | 0.99× | 1.38× | 4/8 | 8/8 |
| many-dense-SNAPPY-count | 12.98 | 18.45 | 12.05 | 1.12× | 1.88× | 6/8 | 8/8 |
| spread-sparse-SNAPPY-count | 10.14 | 9.91 | 8.33 | 1.00× | 1.12× | 4/8 | 4/8 |
| Q37 URL ranking | 34.57 | 53.55 | 33.90 | 0.99× | 1.58× | 3/8 | 8/8 |
| Q38 Title ranking | 16.66 | 32.31 | 17.04 | 0.97× | 1.91× | 3/8 | 8/8 |
| Model nonempty | 1.39 | 4.08 | 1.40 | 0.99× | 2.93× | 4/8 | 8/8 |
| find-common | 28.68 | 85.64 | 30.33 | 0.96× | 2.81× | 2/8 | 8/8 |
| find-utf8 | 76.83 | 589.04 | 76.78 | 1.00× | 7.56× | 2/8 | 8/8 |
| users8 | 30.19 | 23.49 | 30.26 | 1.03× | 0.81× | 5/8 | 1/8 |
| SF10 lineitem | 59.46 | 118.38 | 68.03 | 1.00× | 1.72× | 3/8 | 8/8 |
| Q21 URL contains | 426.43 | 1125.95 | 517.78 | 0.91× | 2.36× | 2/8 | 8/8 |

[sn-transfers](sn-transfers.csv)

