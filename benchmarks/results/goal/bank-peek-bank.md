### bank-peek versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 315.28 | 508.58 | 311.56 | 1.03× | 1.65× | 21/40 | 35/40 |
| Q13 phrase ranking | 319.51 | 580.79 | 297.88 | 1.05× | 1.87× | 26/40 | 36/40 |
| report-Q14-100 | 498.60 | 1265.90 | 509.34 | 0.95× | 2.53× | 16/40 | 39/40 |
| report-Q15-100 | 475.30 | 814.28 | 433.31 | 1.07× | 1.73× | 28/40 | 37/40 |
| phrases8 | 32.68 | 45.04 | 31.86 | 1.02× | 1.39× | 22/40 | 37/40 |
| top8 | 36.74 | 49.77 | 35.34 | 1.03× | 1.39× | 24/40 | 37/40 |
| report-Q14-8 | 50.69 | 88.76 | 50.37 | 0.99× | 1.68× | 18/40 | 39/40 |
| report-Q15-8 | 56.89 | 71.91 | 59.11 | 0.95× | 1.25× | 16/40 | 32/40 |
| Q37 URL ranking | 28.47 | 59.83 | 29.05 | 1.01× | 2.11× | 24/40 | 39/40 |
| Q38 Title ranking | 13.38 | 35.37 | 13.42 | 0.99× | 2.59× | 16/40 | 40/40 |
| exact-Title-8 | 141.33 | 205.97 | 148.13 | 0.96× | 1.41× | 16/40 | 39/40 |
| exact-URL-8 | 139.39 | 221.88 | 147.57 | 0.98× | 1.43× | 18/40 | 36/40 |
| exact-Referer-8 | 134.07 | 184.23 | 143.09 | 0.96× | 1.32× | 19/40 | 35/40 |
| self-many-exact | 34.13 | 44.91 | 33.31 | 1.03× | 1.30× | 25/40 | 37/40 |
| self-hot-group | 14.88 | 23.76 | 14.73 | 1.02× | 1.54× | 23/40 | 39/40 |
| self-many-group | 56.67 | 51.68 | 55.33 | 1.02× | 0.97× | 22/40 | 18/40 |
| self-spread-group | 14.59 | 21.10 | 14.12 | 1.01× | 1.49× | 24/40 | 39/40 |
| short-collisions-exact | 4.36 | 4.10 | 4.24 | 1.01× | 0.96× | 24/40 | 17/40 |
| short-be7-group | 3.35 | 4.81 | 3.40 | 0.98× | 1.44× | 19/40 | 37/40 |
| large-4-exact | 63.03 | 48.73 | 61.42 | 0.99× | 0.78× | 19/40 | 6/40 |
| large-8-exact | 160.67 | 99.93 | 131.82 | 1.15× | 0.70× | 35/40 | 4/40 |
| large-17-group | 454.82 | 291.76 | 380.16 | 1.17× | 0.78× | 32/40 | 5/40 |
| large-27-exact | 1071.58 | 448.90 | 914.32 | 1.15× | 0.44× | 25/40 | 0/40 |

[bank48-a](bank48-a.csv) · [bank48-b](bank48-b.csv)

