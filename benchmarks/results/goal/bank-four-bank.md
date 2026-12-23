### bank-four versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 315.28 | 508.58 | 345.40 | 0.98× | 1.50× | 19/40 | 32/40 |
| Q13 phrase ranking | 319.51 | 580.79 | 324.47 | 0.98× | 1.78× | 18/40 | 37/40 |
| report-Q14-100 | 498.60 | 1265.90 | 510.99 | 0.99× | 2.49× | 20/40 | 39/40 |
| report-Q15-100 | 475.30 | 814.28 | 445.59 | 1.09× | 1.69× | 27/40 | 38/40 |
| phrases8 | 32.68 | 45.04 | 32.53 | 1.03× | 1.39× | 26/40 | 38/40 |
| top8 | 36.74 | 49.77 | 34.40 | 1.04× | 1.43× | 24/40 | 36/40 |
| report-Q14-8 | 50.69 | 88.76 | 48.61 | 1.05× | 1.82× | 28/40 | 40/40 |
| report-Q15-8 | 56.89 | 71.91 | 54.90 | 1.03× | 1.31× | 22/40 | 34/40 |
| Q37 URL ranking | 28.47 | 59.83 | 28.33 | 1.01× | 2.06× | 22/40 | 39/40 |
| Q38 Title ranking | 13.38 | 35.37 | 13.45 | 1.00× | 2.65× | 20/40 | 40/40 |
| exact-Title-8 | 141.33 | 205.97 | 156.38 | 0.95× | 1.36× | 18/40 | 34/40 |
| exact-URL-8 | 139.39 | 221.88 | 152.06 | 1.00× | 1.48× | 20/40 | 33/40 |
| exact-Referer-8 | 134.07 | 184.23 | 130.50 | 1.01× | 1.47× | 21/40 | 36/40 |
| self-many-exact | 34.13 | 44.91 | 32.08 | 1.05× | 1.33× | 27/40 | 37/40 |
| self-hot-group | 14.88 | 23.76 | 14.85 | 1.02× | 1.47× | 24/40 | 39/40 |
| self-many-group | 56.67 | 51.68 | 53.78 | 1.02× | 0.92× | 24/40 | 14/40 |
| self-spread-group | 14.59 | 21.10 | 13.86 | 1.02× | 1.48× | 24/40 | 39/40 |
| short-collisions-exact | 4.36 | 4.10 | 4.25 | 1.01× | 0.96× | 20/40 | 17/40 |
| short-be7-group | 3.35 | 4.81 | 3.41 | 0.97× | 1.42× | 16/40 | 39/40 |
| large-4-exact | 63.03 | 48.73 | 61.93 | 1.04× | 0.81× | 24/40 | 6/40 |
| large-8-exact | 160.67 | 99.93 | 146.97 | 1.10× | 0.64× | 25/40 | 5/40 |
| large-17-group | 454.82 | 291.76 | 452.86 | 1.03× | 0.65× | 21/40 | 5/40 |
| large-27-exact | 1071.58 | 448.90 | 1012.22 | 1.05× | 0.43× | 25/40 | 0/40 |

[bank48-a](bank48-a.csv) · [bank48-b](bank48-b.csv)

