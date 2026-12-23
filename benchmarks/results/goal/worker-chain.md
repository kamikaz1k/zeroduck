### worker-chain versus v39 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v39 | DuckDB | Candidate | vs v39 | vs DuckDB | Wins vs v39 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 40.80 | 64.55 | 29.44 | 1.37× | 2.10× | 12/12 | 12/12 |
| Q38 Title ranking | 17.62 | 35.23 | 13.34 | 1.30× | 2.52× | 12/12 | 12/12 |
| Q37 | 32.58 | 52.05 | 24.39 | 1.34× | 2.18× | 12/12 | 12/12 |
| Q38 | 15.94 | 31.19 | 11.69 | 1.34× | 2.68× | 11/12 | 12/12 |
| URL-dense-SNAPPY-group | 133.25 | 84.65 | 98.05 | 1.31× | 0.81× | 12/12 | 0/12 |
| Title-dense-SNAPPY-group | 104.56 | 89.55 | 87.87 | 1.19× | 1.00× | 10/12 | 6/12 |
| URL-sparse-SNAPPY-group | 35.48 | 34.14 | 28.43 | 1.24× | 1.19× | 12/12 | 12/12 |
| Title-sparse-SNAPPY-group | 44.05 | 47.43 | 35.32 | 1.22× | 1.32× | 12/12 | 12/12 |
| many-dense-SNAPPY-group | 94.97 | 47.56 | 85.68 | 1.11× | 0.53× | 11/12 | 2/12 |
| many-sparse-SNAPPY-group | 26.96 | 18.30 | 21.47 | 1.25× | 0.85× | 12/12 | 1/12 |
| spread-sparse-SNAPPY-group | 9.02 | 12.70 | 9.48 | 0.97× | 1.45× | 4/12 | 12/12 |

[worker-chain](worker-chain.csv)

