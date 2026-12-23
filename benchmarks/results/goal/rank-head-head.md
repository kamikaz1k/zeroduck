### rank-head versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q13 phrase ranking | 290.92 | 480.33 | 294.57 | 1.01× | 1.51× | 12/24 | 23/24 |
| Q37 URL ranking | 29.32 | 57.24 | 28.29 | 1.01× | 2.01× | 13/24 | 23/24 |
| Q38 Title ranking | 14.78 | 36.02 | 13.95 | 1.00× | 2.42× | 12/24 | 24/24 |
| top8 | 34.92 | 44.07 | 33.74 | 1.02× | 1.27× | 16/24 | 24/24 |
| self-hot-group | 14.87 | 23.13 | 14.90 | 1.00× | 1.46× | 12/24 | 24/24 |
| self-dict-group | 4.62 | 8.07 | 4.60 | 0.99× | 1.59× | 11/24 | 23/24 |
| self-spread-group | 14.88 | 21.01 | 15.26 | 0.95× | 1.53× | 9/24 | 24/24 |
| self-many-group | 54.62 | 49.34 | 56.71 | 1.00× | 0.87× | 12/24 | 5/24 |
| equal-none-border-group | 7.19 | 6.26 | 6.94 | 1.04× | 0.89× | 13/24 | 3/24 |
| equal-snappy-medium-group | 6.74 | 6.09 | 6.71 | 1.00× | 0.86× | 12/24 | 5/24 |
| equal-none-longer-group | 9.09 | 11.86 | 9.05 | 0.99× | 1.22× | 9/24 | 24/24 |
| short-be16-group | 6.07 | 4.96 | 6.08 | 0.99× | 0.79× | 10/24 | 1/24 |
| short-collisions-group | 3.79 | 3.28 | 3.88 | 1.00× | 0.84× | 11/24 | 1/24 |
| many-dense-SNAPPY-group | 85.33 | 47.67 | 86.50 | 0.95× | 0.58× | 10/24 | 1/24 |
| URL-sparse-SNAPPY-group | 30.56 | 36.12 | 30.14 | 1.03× | 1.22× | 14/24 | 22/24 |
| Title-dense-SNAPPY-group | 84.41 | 95.52 | 87.62 | 0.96× | 1.08× | 9/24 | 17/24 |
| large-17-group | 448.69 | 250.68 | 427.81 | 1.04× | 0.61× | 13/24 | 1/24 |
| Q6 distinct phrases | 257.46 | 411.16 | 254.88 | 1.00× | 1.61× | 11/24 | 22/24 |
| report-Q14-100 | 486.21 | 1101.63 | 465.28 | 1.02× | 2.04× | 14/24 | 22/24 |
| report-Q15-100 | 371.18 | 614.90 | 380.10 | 1.05× | 1.58× | 15/24 | 23/24 |
| report-Q9-8 | 26.56 | 33.98 | 26.51 | 1.01× | 1.20× | 13/24 | 24/24 |
| exact-URL-8 | 113.59 | 154.28 | 113.49 | 1.01× | 1.33× | 12/24 | 22/24 |
| users8 | 9.61 | 23.49 | 9.20 | 1.06× | 2.50× | 18/24 | 24/24 |

[head48-a](head48-a.csv) · [head48-b](head48-b.csv)

