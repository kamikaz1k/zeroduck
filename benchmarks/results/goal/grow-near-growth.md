### grow-near versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 148.11 | 81.49 | 143.52 | 0.97× | 0.53× | 6/12 | 0/12 |
| large-17-group | 366.39 | 201.23 | 364.98 | 1.00× | 0.55× | 7/12 | 0/12 |
| large-24-exact | 652.60 | 272.45 | 728.23 | 0.97× | 0.36× | 5/12 | 0/12 |
| Q6 distinct phrases | 268.76 | 412.51 | 283.32 | 0.95× | 1.54× | 5/12 | 11/12 |
| Q13 phrase ranking | 272.68 | 433.70 | 266.03 | 0.97× | 1.54× | 5/12 | 11/12 |
| report-Q14-100 | 424.06 | 962.56 | 455.03 | 1.00× | 2.20× | 6/12 | 12/12 |
| report-Q15-100 | 450.52 | 585.45 | 407.27 | 1.02× | 1.53× | 8/12 | 12/12 |
| Q37 URL ranking | 25.99 | 54.28 | 26.57 | 0.99× | 2.02× | 6/12 | 12/12 |
| Q38 Title ranking | 13.76 | 36.23 | 14.03 | 0.99× | 2.60× | 6/12 | 12/12 |
| phrases8 | 28.57 | 35.91 | 28.50 | 1.01× | 1.24× | 7/12 | 12/12 |
| top8 | 32.69 | 38.67 | 32.23 | 1.01× | 1.20× | 9/12 | 11/12 |
| report-Q14-8 | 49.35 | 72.93 | 48.02 | 1.02× | 1.52× | 7/12 | 11/12 |
| report-Q15-8 | 53.51 | 60.80 | 52.68 | 0.98× | 1.12× | 5/12 | 12/12 |
| self-spread-group | 12.22 | 18.44 | 11.86 | 1.01× | 1.52× | 8/12 | 12/12 |
| self-many-group | 50.10 | 46.15 | 52.01 | 1.00× | 0.93× | 6/12 | 4/12 |
| self-hot-group | 13.38 | 21.14 | 13.91 | 0.96× | 1.52× | 3/12 | 12/12 |
| self-many-exact | 28.73 | 35.94 | 27.84 | 0.99× | 1.29× | 5/12 | 12/12 |
| many-dense-SNAPPY-group | 73.52 | 42.60 | 76.08 | 1.01× | 0.55× | 6/12 | 0/12 |
| exact-Title-8 | 126.49 | 172.50 | 125.96 | 0.97× | 1.34× | 5/12 | 10/12 |
| exact-URL-8 | 110.49 | 144.75 | 127.00 | 0.96× | 1.24× | 4/12 | 9/12 |
| exact-Referer-8 | 108.23 | 148.14 | 115.90 | 0.97× | 1.31× | 3/12 | 11/12 |
| short-be7-group | 2.81 | 4.63 | 2.97 | 0.96× | 1.54× | 4/12 | 12/12 |
| short-collisions-exact | 2.63 | 3.18 | 2.62 | 1.01× | 1.20× | 6/12 | 10/12 |
| large-1-exact | 14.04 | 10.05 | 14.34 | 0.98× | 0.72× | 5/12 | 1/12 |
| large-2-exact | 33.56 | 26.83 | 32.69 | 1.03× | 0.86× | 7/12 | 1/12 |
| large-4-exact | 48.51 | 37.78 | 48.73 | 1.00× | 0.76× | 6/12 | 0/12 |
| large-12-exact | 250.99 | 122.80 | 229.65 | 1.10× | 0.53× | 9/12 | 0/12 |
| short-be3-group | 2.75 | 4.00 | 2.62 | 1.04× | 1.51× | 9/12 | 12/12 |
| mix-high | 15.57 | 10.00 | 15.50 | 0.98× | 0.62× | 4/12 | 1/12 |
| mix-long | 15.80 | 15.91 | 15.96 | 0.99× | 0.99× | 4/12 | 5/12 |
| composite-wide | 30.25 | 19.51 | 27.74 | 1.01× | 0.70× | 6/12 | 0/12 |

[grow47-a](grow47-a.csv) · [grow47-b](grow47-b.csv)

