### direct-pages versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 293.18 | 449.21 | 262.10 | 1.06× | 1.68× | 25/40 | 38/40 |
| report-Q15-100 | 378.52 | 633.04 | 385.91 | 1.00× | 1.63× | 20/40 | 38/40 |
| Q5 distinct users | 109.92 | 355.11 | 115.96 | 0.97× | 3.02× | 16/40 | 39/40 |
| phrases8 | 29.50 | 40.79 | 27.79 | 1.11× | 1.48× | 28/40 | 35/40 |
| exact-URL-8 | 120.76 | 169.01 | 102.74 | 1.11× | 1.48× | 29/40 | 35/40 |
| exact-Title-8 | 134.54 | 205.06 | 124.58 | 1.05× | 1.53× | 26/40 | 38/40 |
| exact-Referer-8 | 125.17 | 181.18 | 115.40 | 1.09× | 1.49× | 30/40 | 36/40 |
| exact-MobilePhoneModel-8 | 1.45 | 5.92 | 1.44 | 1.00× | 4.09× | 21/40 | 40/40 |
| exact-SearchPhrase-8 | 29.08 | 39.42 | 26.66 | 1.12× | 1.39× | 31/40 | 39/40 |
| self-many-exact | 30.94 | 40.84 | 30.73 | 0.96× | 1.27× | 12/40 | 36/40 |
| self-hot-exact | 8.74 | 17.71 | 9.41 | 0.93× | 1.84× | 3/40 | 40/40 |
| self-spread-exact | 8.89 | 18.75 | 10.01 | 0.93× | 1.87× | 5/40 | 40/40 |
| short-variable-exact | 3.85 | 4.63 | 3.90 | 1.01× | 1.21× | 22/40 | 35/40 |
| short-collisions-exact | 2.57 | 3.04 | 2.61 | 1.01× | 1.13× | 21/40 | 32/40 |
| equal-none-border-exact | 3.82 | 4.64 | 3.88 | 0.98× | 1.19× | 16/40 | 34/40 |
| equal-snappy-longer-exact | 7.38 | 10.25 | 7.31 | 1.01× | 1.38× | 23/40 | 40/40 |
| large-4-exact | 61.46 | 46.51 | 59.71 | 1.02× | 0.80× | 24/40 | 5/40 |
| large-17-exact | 409.25 | 241.39 | 331.96 | 1.18× | 0.67× | 34/40 | 5/40 |

[manyhelper48-a](manyhelper48-a.csv) · [manyhelper48-b](manyhelper48-b.csv)

