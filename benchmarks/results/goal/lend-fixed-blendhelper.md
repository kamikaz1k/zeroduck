### lend-fixed versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 266.13 | 425.28 | 255.69 | 1.02× | 1.58× | 24/40 | 36/40 |
| report-Q9-100 | 234.45 | 450.80 | 222.76 | 1.01× | 1.98× | 21/40 | 39/40 |
| report-Q11-100 | 53.25 | 131.70 | 54.47 | 1.00× | 2.48× | 20/40 | 40/40 |
| report-Q14-100 | 456.82 | 958.65 | 438.49 | 1.00× | 2.19× | 19/40 | 40/40 |
| report-Q15-100 | 378.83 | 622.53 | 385.77 | 0.99× | 1.63× | 19/40 | 39/40 |
| Q5 distinct users | 111.39 | 330.26 | 118.33 | 0.97× | 2.74× | 16/40 | 39/40 |
| Q13 phrase ranking | 285.46 | 476.17 | 319.44 | 0.96× | 1.55× | 18/40 | 39/40 |
| Q37 URL ranking | 29.28 | 61.34 | 29.59 | 0.99× | 2.02× | 18/40 | 40/40 |
| Q38 Title ranking | 13.79 | 36.73 | 13.66 | 1.00× | 2.60× | 20/40 | 40/40 |
| phrases8 | 29.29 | 38.62 | 26.02 | 1.17× | 1.50× | 36/40 | 40/40 |
| exact-URL-8 | 116.63 | 167.58 | 110.11 | 1.05× | 1.48× | 25/40 | 35/40 |
| exact-Title-8 | 124.39 | 178.38 | 111.45 | 1.10× | 1.62× | 36/40 | 40/40 |
| exact-Referer-8 | 113.05 | 162.68 | 106.65 | 1.09× | 1.51× | 26/40 | 39/40 |
| exact-MobilePhoneModel-8 | 1.31 | 5.41 | 1.30 | 1.02× | 4.20× | 22/40 | 40/40 |
| exact-SearchPhrase-8 | 29.00 | 37.95 | 25.42 | 1.16× | 1.49× | 34/40 | 40/40 |
| self-many-exact | 31.28 | 40.85 | 31.11 | 1.02× | 1.30× | 21/40 | 37/40 |
| self-hot-exact | 8.79 | 18.51 | 8.78 | 1.00× | 1.99× | 19/40 | 40/40 |
| self-spread-exact | 9.70 | 20.34 | 9.32 | 1.02× | 2.09× | 24/40 | 40/40 |
| self-dict-exact | 2.24 | 5.15 | 2.21 | 1.02× | 2.24× | 22/40 | 40/40 |
| short-variable-exact | 4.13 | 4.70 | 4.19 | 1.00× | 1.11× | 20/40 | 30/40 |
| short-collisions-exact | 2.65 | 3.26 | 2.59 | 1.04× | 1.23× | 25/40 | 35/40 |
| equal-none-border-exact | 4.05 | 5.04 | 4.17 | 0.99× | 1.20× | 20/40 | 31/40 |
| equal-snappy-longer-exact | 7.87 | 11.39 | 7.82 | 1.00× | 1.41× | 20/40 | 37/40 |
| large-4-exact | 55.91 | 40.91 | 54.12 | 1.00× | 0.79× | 21/40 | 4/40 |
| large-17-exact | 372.37 | 202.94 | 368.46 | 1.00× | 0.52× | 21/40 | 1/40 |
| pairs-shuffled | 23.24 | 31.34 | 23.12 | 0.99× | 1.34× | 18/40 | 38/40 |
| pairs-taxi | 171.83 | 97.09 | 176.65 | 1.00× | 0.56× | 20/40 | 2/40 |

[blendhelper48-a](blendhelper48-a.csv) · [blendhelper48-b](blendhelper48-b.csv)

