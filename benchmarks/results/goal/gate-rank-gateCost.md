### gate-rank versus gate-both and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-both | DuckDB | Candidate | vs gate-both | vs DuckDB | Wins vs gate-both | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| distinct-wide | 15.82 | 21.51 | 18.44 | 0.86× | 1.21× | 5/12 | 9/12 |
| composite-wide | 60.11 | 33.27 | 49.23 | 0.98× | 0.52× | 6/12 | 2/12 |
| many-dense-SNAPPY-group | 109.55 | 57.79 | 105.35 | 0.88× | 0.49× | 5/12 | 0/12 |
| exact-Title-8 | 148.13 | 222.35 | 150.13 | 1.00× | 1.44× | 6/12 | 11/12 |
| Q37 URL ranking | 30.63 | 61.71 | 33.02 | 1.01× | 2.02× | 7/12 | 12/12 |
| top8 | 51.68 | 70.13 | 41.85 | 1.02× | 1.39× | 6/12 | 11/12 |
| Q13 phrase ranking | 565.12 | 830.55 | 585.23 | 1.16× | 1.48× | 8/12 | 9/12 |
| report-Q14-100 | 707.15 | 1063.14 | 600.77 | 1.25× | 1.91× | 7/12 | 12/12 |
| report-Q15-100 | 548.74 | 770.64 | 602.33 | 1.02× | 1.55× | 6/12 | 12/12 |

[gk46cost](gk46cost.csv)

