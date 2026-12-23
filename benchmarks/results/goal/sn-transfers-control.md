### snap-portable versus v35 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v35 | DuckDB | Candidate | vs v35 | vs DuckDB | Wins vs v35 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| URL nonempty | 139.10 | 106.26 | 31.25 | 4.33× | 3.32× | 7/8 | 7/8 |
| Title nonempty | 314.08 | 172.30 | 79.12 | 4.04× | 2.31× | 8/8 | 8/8 |
| find-url | 162.44 | 205.43 | 54.87 | 3.13× | 3.76× | 8/8 | 8/8 |
| URL-dense-SNAPPY-count | 70.41 | 66.34 | 23.54 | 3.12× | 2.72× | 8/8 | 8/8 |
| Title-dense-SNAPPY-count | 119.20 | 88.52 | 33.64 | 3.61× | 2.79× | 8/8 | 8/8 |
| many-dense-SNAPPY-count | 29.77 | 28.20 | 15.75 | 1.83× | 1.72× | 8/8 | 8/8 |
| spread-sparse-SNAPPY-count | 16.23 | 16.66 | 12.07 | 1.36× | 1.34× | 8/8 | 8/8 |
| Q37 URL ranking | 161.94 | 119.11 | 141.43 | 1.09× | 0.83× | 6/8 | 2/8 |
| Q38 Title ranking | 61.97 | 67.22 | 57.13 | 1.00× | 1.08× | 4/8 | 7/8 |
| Model nonempty | 1.54 | 5.11 | 1.36 | 1.16× | 3.93× | 8/8 | 8/8 |
| find-common | 136.11 | 162.08 | 37.99 | 3.86× | 4.13× | 8/8 | 8/8 |
| find-utf8 | 321.86 | 726.67 | 85.19 | 3.77× | 9.06× | 8/8 | 8/8 |
| users8 | 99.98 | 40.78 | 100.86 | 0.98× | 0.40× | 2/8 | 0/8 |
| SF10 lineitem | 71.96 | 258.08 | 83.58 | 0.96× | 3.07× | 3/8 | 8/8 |

[sn-transfers-control](sn-transfers-control.csv)

