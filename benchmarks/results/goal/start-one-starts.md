### start-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 238.99 | 396.88 | 241.25 | 0.98× | 1.63× | 10/24 | 22/24 |
| Q13 phrase ranking | 282.92 | 440.05 | 274.05 | 1.01× | 1.58× | 13/24 | 23/24 |
| report-Q14-100 | 440.70 | 962.11 | 414.59 | 1.01× | 2.28× | 12/24 | 24/24 |
| report-Q15-100 | 522.58 | 738.92 | 435.51 | 1.03× | 1.66× | 14/24 | 21/24 |
| phrases8 | 30.07 | 40.44 | 34.69 | 0.87× | 1.13× | 3/24 | 21/24 |
| top8 | 33.30 | 40.72 | 37.03 | 0.90× | 1.12× | 2/24 | 23/24 |
| Q37 URL ranking | 26.51 | 56.05 | 31.67 | 0.83× | 1.78× | 0/24 | 24/24 |
| Q38 Title ranking | 13.45 | 35.48 | 14.31 | 0.97× | 2.40× | 10/24 | 24/24 |
| exact-Title-8 | 118.54 | 173.00 | 122.02 | 0.96× | 1.39× | 8/24 | 23/24 |
| exact-URL-8 | 103.38 | 148.51 | 114.39 | 0.93× | 1.32× | 5/24 | 21/24 |
| exact-Referer-8 | 116.64 | 160.96 | 116.69 | 0.98× | 1.31× | 10/24 | 22/24 |
| short-be3-exact | 1.77 | 4.79 | 1.97 | 0.93× | 2.10× | 5/24 | 24/24 |
| self-many-exact | 36.45 | 43.15 | 31.10 | 1.06× | 1.34× | 18/24 | 22/24 |
| self-hot-group | 16.01 | 26.40 | 14.98 | 1.02× | 1.77× | 13/24 | 24/24 |
| self-many-group | 52.32 | 51.13 | 53.70 | 1.03× | 0.99× | 15/24 | 10/24 |
| self-spread-group | 13.59 | 20.33 | 13.38 | 1.00× | 1.50× | 12/24 | 23/24 |
| short-collisions-exact | 3.13 | 3.28 | 2.67 | 1.07× | 1.14× | 16/24 | 18/24 |
| large-4-exact | 56.84 | 46.16 | 61.59 | 0.96× | 0.73× | 10/24 | 3/24 |
| large-8-exact | 149.30 | 99.78 | 144.02 | 1.05× | 0.68× | 13/24 | 7/24 |
| large-17-group | 431.67 | 255.34 | 426.87 | 0.98× | 0.64× | 12/24 | 2/24 |
| large-27-exact | 867.09 | 352.29 | 765.97 | 1.06× | 0.42× | 16/24 | 0/24 |

[starts48-a](starts48-a.csv) · [starts48-b](starts48-b.csv)

