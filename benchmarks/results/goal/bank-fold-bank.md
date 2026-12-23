### bank-fold versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 315.28 | 508.58 | 347.80 | 1.03× | 1.54× | 22/40 | 37/40 |
| Q13 phrase ranking | 319.51 | 580.79 | 320.33 | 0.96× | 1.82× | 16/40 | 40/40 |
| report-Q14-100 | 498.60 | 1265.90 | 559.53 | 0.91× | 2.25× | 15/40 | 39/40 |
| report-Q15-100 | 475.30 | 814.28 | 473.32 | 1.01× | 1.59× | 21/40 | 36/40 |
| phrases8 | 32.68 | 45.04 | 33.09 | 1.01× | 1.35× | 21/40 | 39/40 |
| top8 | 36.74 | 49.77 | 35.01 | 1.04× | 1.46× | 25/40 | 39/40 |
| report-Q14-8 | 50.69 | 88.76 | 51.25 | 1.00× | 1.70× | 20/40 | 39/40 |
| report-Q15-8 | 56.89 | 71.91 | 56.66 | 1.00× | 1.26× | 20/40 | 33/40 |
| Q37 URL ranking | 28.47 | 59.83 | 28.20 | 1.01× | 2.06× | 21/40 | 40/40 |
| Q38 Title ranking | 13.38 | 35.37 | 13.17 | 1.01× | 2.64× | 22/40 | 40/40 |
| exact-Title-8 | 141.33 | 205.97 | 134.95 | 1.02× | 1.48× | 24/40 | 38/40 |
| exact-URL-8 | 139.39 | 221.88 | 142.20 | 1.00× | 1.53× | 20/40 | 35/40 |
| exact-Referer-8 | 134.07 | 184.23 | 140.45 | 0.97× | 1.36× | 16/40 | 32/40 |
| self-many-exact | 34.13 | 44.91 | 32.90 | 1.02× | 1.29× | 25/40 | 35/40 |
| self-hot-group | 14.88 | 23.76 | 14.84 | 1.01× | 1.54× | 24/40 | 39/40 |
| self-many-group | 56.67 | 51.68 | 54.06 | 1.04× | 0.94× | 22/40 | 14/40 |
| self-spread-group | 14.59 | 21.10 | 14.30 | 1.01× | 1.46× | 21/40 | 39/40 |
| short-collisions-exact | 4.36 | 4.10 | 4.17 | 1.03× | 1.00× | 26/40 | 22/40 |
| short-be7-group | 3.35 | 4.81 | 3.60 | 0.98× | 1.42× | 15/40 | 38/40 |
| large-4-exact | 63.03 | 48.73 | 63.14 | 1.01× | 0.78× | 22/40 | 9/40 |
| large-8-exact | 160.67 | 99.93 | 151.71 | 1.10× | 0.66× | 28/40 | 4/40 |
| large-17-group | 454.82 | 291.76 | 384.97 | 1.19× | 0.77× | 31/40 | 6/40 |
| large-27-exact | 1071.58 | 448.90 | 863.02 | 1.25× | 0.45× | 30/40 | 1/40 |

[bank48-a](bank48-a.csv) · [bank48-b](bank48-b.csv)

