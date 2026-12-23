### start-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 250.15 | 390.64 | 245.13 | 0.99× | 1.59× | 6/12 | 12/12 |
| Q13 phrase ranking | 278.08 | 442.73 | 271.40 | 0.96× | 1.66× | 5/12 | 9/12 |
| report-Q14-100 | 482.55 | 1177.22 | 427.18 | 1.02× | 2.49× | 6/12 | 12/12 |
| report-Q15-100 | 550.79 | 809.05 | 473.13 | 0.98× | 1.55× | 5/12 | 11/12 |
| phrases8 | 33.47 | 56.62 | 38.13 | 0.86× | 1.24× | 4/12 | 12/12 |
| top8 | 34.54 | 47.14 | 41.89 | 0.91× | 1.13× | 1/12 | 10/12 |
| Q37 URL ranking | 26.83 | 56.70 | 27.03 | 0.97× | 2.01× | 3/12 | 11/12 |
| Q38 Title ranking | 13.26 | 32.98 | 13.49 | 1.02× | 2.43× | 8/12 | 12/12 |
| exact-Title-8 | 123.99 | 178.08 | 120.58 | 0.97× | 1.42× | 5/12 | 12/12 |
| exact-URL-8 | 103.18 | 145.45 | 105.94 | 0.98× | 1.38× | 4/12 | 12/12 |
| exact-Referer-8 | 122.42 | 162.27 | 114.21 | 1.06× | 1.39× | 8/12 | 11/12 |
| short-be3-exact | 2.29 | 5.16 | 2.47 | 0.96× | 2.41× | 5/12 | 12/12 |
| self-many-exact | 35.08 | 41.83 | 33.29 | 1.07× | 1.35× | 8/12 | 11/12 |
| self-hot-group | 16.20 | 29.92 | 15.29 | 1.06× | 1.72× | 8/12 | 12/12 |
| self-many-group | 59.99 | 55.95 | 62.97 | 0.92× | 0.93× | 4/12 | 5/12 |
| self-spread-group | 13.99 | 21.86 | 14.36 | 0.98× | 1.51× | 5/12 | 11/12 |
| short-collisions-exact | 3.99 | 3.36 | 3.01 | 1.09× | 1.06× | 10/12 | 7/12 |
| large-4-exact | 69.51 | 53.88 | 78.21 | 0.95× | 0.75× | 6/12 | 2/12 |
| large-8-exact | 173.14 | 99.91 | 167.78 | 1.01× | 0.62× | 6/12 | 1/12 |
| large-17-group | 449.36 | 253.30 | 423.73 | 1.10× | 0.67× | 8/12 | 1/12 |
| large-27-exact | 828.08 | 382.30 | 733.60 | 1.06× | 0.43× | 9/12 | 0/12 |

[starts48-a](starts48-a.csv)

