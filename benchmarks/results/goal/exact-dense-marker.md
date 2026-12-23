### exact-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 250.18 | 418.46 | 259.94 | 1.00× | 1.59× | 20/40 | 36/40 |
| Q13 phrase ranking | 267.60 | 423.75 | 264.19 | 1.00× | 1.56× | 20/40 | 38/40 |
| report-Q15-100 | 378.26 | 626.55 | 387.80 | 0.97× | 1.61× | 14/40 | 36/40 |
| Q5 distinct users | 110.23 | 312.22 | 103.67 | 1.02× | 2.93× | 23/40 | 40/40 |
| phrases8 | 28.98 | 37.18 | 27.78 | 1.04× | 1.34× | 30/40 | 38/40 |
| top8 | 33.16 | 42.32 | 33.06 | 1.00× | 1.25× | 19/40 | 38/40 |
| exact-Title-8 | 122.87 | 175.05 | 122.42 | 1.00× | 1.42× | 19/40 | 37/40 |
| exact-URL-8 | 117.02 | 173.30 | 123.87 | 1.03× | 1.43× | 22/40 | 37/40 |
| exact-Referer-8 | 117.43 | 154.73 | 109.84 | 1.05× | 1.37× | 26/40 | 38/40 |
| exact-MobilePhoneModel-8 | 1.33 | 5.71 | 1.36 | 1.02× | 4.11× | 21/40 | 40/40 |
| self-hot-exact | 8.78 | 18.18 | 8.78 | 1.00× | 2.03× | 19/40 | 40/40 |
| self-many-exact | 28.27 | 36.30 | 26.79 | 1.10× | 1.40× | 35/40 | 39/40 |
| self-dict-exact | 2.46 | 5.16 | 2.46 | 1.01× | 2.19× | 22/40 | 40/40 |
| self-spread-exact | 8.71 | 17.78 | 8.69 | 1.00× | 2.03× | 22/40 | 40/40 |
| short-variable-exact | 4.11 | 4.87 | 4.14 | 1.00× | 1.16× | 20/40 | 33/40 |
| short-be2-exact | 1.53 | 3.78 | 1.52 | 1.04× | 2.50× | 28/40 | 40/40 |
| short-le3-exact | 1.65 | 3.83 | 1.64 | 1.03× | 2.33× | 26/40 | 40/40 |
| short-be16-exact | 4.91 | 4.18 | 4.93 | 1.00× | 0.86× | 20/40 | 4/40 |
| short-digits-exact | 2.60 | 3.85 | 2.68 | 0.98× | 1.47× | 16/40 | 39/40 |
| short-collisions-exact | 2.56 | 3.05 | 2.59 | 1.00× | 1.13× | 20/40 | 32/40 |
| equal-none-small-exact | 3.62 | 3.99 | 3.58 | 1.02× | 1.09× | 22/40 | 30/40 |
| equal-none-border-exact | 3.84 | 4.27 | 3.91 | 1.00× | 1.10× | 20/40 | 32/40 |
| equal-none-medium-exact | 4.83 | 5.75 | 4.63 | 1.01× | 1.20× | 21/40 | 37/40 |
| equal-none-longer-exact | 7.05 | 10.24 | 6.96 | 1.03× | 1.45× | 28/40 | 40/40 |
| equal-snappy-small-exact | 3.99 | 4.37 | 4.08 | 1.02× | 1.02× | 23/40 | 23/40 |
| equal-snappy-medium-exact | 4.94 | 5.94 | 4.92 | 1.02× | 1.21× | 26/40 | 35/40 |
| equal-snappy-longer-exact | 7.35 | 10.78 | 7.31 | 1.00× | 1.44× | 23/40 | 38/40 |
| large-4-exact | 51.53 | 40.02 | 45.54 | 1.13× | 0.89× | 38/40 | 7/40 |
| large-12-exact | 229.98 | 124.97 | 213.14 | 1.10× | 0.59× | 32/40 | 1/40 |
| large-17-exact | 376.56 | 207.19 | 325.09 | 1.16× | 0.60× | 35/40 | 1/40 |
| Q37 URL ranking | 27.57 | 60.52 | 27.75 | 0.97× | 2.15× | 14/40 | 39/40 |

[marker48-a](marker48-a.csv) · [marker48-b](marker48-b.csv)

