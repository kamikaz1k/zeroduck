### direct-lend versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 293.18 | 449.21 | 255.46 | 1.09× | 1.67× | 26/40 | 38/40 |
| report-Q15-100 | 378.52 | 633.04 | 368.56 | 1.03× | 1.66× | 26/40 | 37/40 |
| Q5 distinct users | 109.92 | 355.11 | 110.00 | 1.00× | 2.98× | 20/40 | 40/40 |
| phrases8 | 29.50 | 40.79 | 27.07 | 1.14× | 1.50× | 31/40 | 38/40 |
| exact-URL-8 | 120.76 | 169.01 | 112.07 | 1.09× | 1.47× | 28/40 | 35/40 |
| exact-Title-8 | 134.54 | 205.06 | 125.87 | 1.05× | 1.49× | 24/40 | 36/40 |
| exact-Referer-8 | 125.17 | 181.18 | 116.13 | 1.05× | 1.49× | 22/40 | 35/40 |
| exact-MobilePhoneModel-8 | 1.45 | 5.92 | 1.48 | 0.98× | 3.97× | 20/40 | 39/40 |
| exact-SearchPhrase-8 | 29.08 | 39.42 | 27.10 | 1.12× | 1.39× | 33/40 | 38/40 |
| self-many-exact | 30.94 | 40.84 | 30.39 | 0.97× | 1.30× | 16/40 | 37/40 |
| self-hot-exact | 8.74 | 17.71 | 9.36 | 0.94× | 1.85× | 1/40 | 40/40 |
| self-spread-exact | 8.89 | 18.75 | 9.97 | 0.92× | 1.88× | 5/40 | 40/40 |
| short-variable-exact | 3.85 | 4.63 | 3.91 | 1.03× | 1.20× | 21/40 | 35/40 |
| short-collisions-exact | 2.57 | 3.04 | 2.53 | 1.00× | 1.16× | 20/40 | 35/40 |
| equal-none-border-exact | 3.82 | 4.64 | 3.94 | 0.98× | 1.15× | 18/40 | 35/40 |
| equal-snappy-longer-exact | 7.38 | 10.25 | 7.45 | 1.00× | 1.38× | 19/40 | 40/40 |
| large-4-exact | 61.46 | 46.51 | 58.57 | 1.00× | 0.78× | 23/40 | 7/40 |
| large-17-exact | 409.25 | 241.39 | 337.04 | 1.18× | 0.65× | 33/40 | 6/40 |

[manyhelper48-a](manyhelper48-a.csv) · [manyhelper48-b](manyhelper48-b.csv)

