### start-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 238.99 | 396.88 | 247.36 | 0.97× | 1.58× | 11/24 | 24/24 |
| Q13 phrase ranking | 282.92 | 440.05 | 281.40 | 1.02× | 1.62× | 12/24 | 19/24 |
| report-Q14-100 | 440.70 | 962.11 | 402.82 | 1.03× | 2.30× | 14/24 | 24/24 |
| report-Q15-100 | 522.58 | 738.92 | 462.15 | 1.03× | 1.63× | 14/24 | 23/24 |
| phrases8 | 30.07 | 40.44 | 32.78 | 0.91× | 1.16× | 5/24 | 24/24 |
| top8 | 33.30 | 40.72 | 36.81 | 0.92× | 1.12× | 3/24 | 22/24 |
| Q37 URL ranking | 26.51 | 56.05 | 27.03 | 0.96× | 2.01× | 6/24 | 23/24 |
| Q38 Title ranking | 13.45 | 35.48 | 13.77 | 1.02× | 2.49× | 14/24 | 24/24 |
| exact-Title-8 | 118.54 | 173.00 | 119.09 | 0.99× | 1.42× | 12/24 | 23/24 |
| exact-URL-8 | 103.38 | 148.51 | 107.64 | 0.97× | 1.36× | 8/24 | 23/24 |
| exact-Referer-8 | 116.64 | 160.96 | 114.80 | 1.00× | 1.39× | 12/24 | 21/24 |
| short-be3-exact | 1.77 | 4.79 | 1.82 | 0.99× | 2.27× | 12/24 | 24/24 |
| self-many-exact | 36.45 | 43.15 | 34.22 | 1.04× | 1.33× | 14/24 | 21/24 |
| self-hot-group | 16.01 | 26.40 | 14.67 | 1.03× | 1.57× | 15/24 | 21/24 |
| self-many-group | 52.32 | 51.13 | 52.70 | 1.00× | 0.93× | 13/24 | 9/24 |
| self-spread-group | 13.59 | 20.33 | 14.10 | 0.98× | 1.49× | 9/24 | 23/24 |
| short-collisions-exact | 3.13 | 3.28 | 2.79 | 1.02× | 1.18× | 15/24 | 17/24 |
| large-4-exact | 56.84 | 46.16 | 62.08 | 1.02× | 0.77× | 12/24 | 2/24 |
| large-8-exact | 149.30 | 99.78 | 144.71 | 1.00× | 0.64× | 11/24 | 4/24 |
| large-17-group | 431.67 | 255.34 | 411.86 | 1.09× | 0.66× | 15/24 | 1/24 |
| large-27-exact | 867.09 | 352.29 | 809.56 | 1.08× | 0.41× | 16/24 | 0/24 |

[starts48-a](starts48-a.csv) · [starts48-b](starts48-b.csv)

