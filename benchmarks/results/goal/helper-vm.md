### helper-vm versus v39 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v39 | DuckDB | Candidate | vs v39 | vs DuckDB | Wins vs v39 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 40.84 | 61.95 | 35.85 | 1.14× | 1.80× | 11/12 | 11/12 |
| Q38 Title ranking | 16.84 | 35.19 | 15.16 | 1.16× | 2.30× | 11/12 | 12/12 |
| Q37 | 34.45 | 52.60 | 30.23 | 1.21× | 1.79× | 9/12 | 11/12 |
| Q38 | 16.04 | 29.31 | 13.28 | 1.22× | 2.18× | 12/12 | 12/12 |
| URL-dense-SNAPPY-group | 121.57 | 80.51 | 123.56 | 1.01× | 0.65× | 6/12 | 1/12 |
| Title-dense-SNAPPY-group | 103.37 | 90.43 | 103.19 | 1.01× | 0.89× | 7/12 | 1/12 |
| URL-sparse-SNAPPY-group | 39.65 | 40.91 | 38.58 | 1.06× | 1.06× | 9/12 | 8/12 |
| Title-sparse-SNAPPY-group | 42.92 | 48.24 | 45.48 | 1.01× | 1.13× | 6/12 | 10/12 |
| many-dense-SNAPPY-group | 94.45 | 44.49 | 95.98 | 0.99× | 0.46× | 4/12 | 0/12 |
| many-sparse-SNAPPY-group | 31.00 | 21.55 | 31.40 | 0.98× | 0.66× | 5/12 | 0/12 |
| spread-sparse-SNAPPY-group | 8.56 | 11.88 | 8.58 | 0.99× | 1.43× | 6/12 | 12/12 |

[helper-vm](helper-vm.csv)

