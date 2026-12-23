### tag-range versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.99 | 4.33 | 2.73 | 1.39× | 1.44× | 4/5 | 4/5 |
| short-be7-group | 3.28 | 5.29 | 3.73 | 0.98× | 1.42× | 2/5 | 5/5 |
| exact-Referer-8 | 162.91 | 155.59 | 131.91 | 1.00× | 1.38× | 3/5 | 4/5 |
| exact-URL-8 | 102.75 | 146.13 | 104.08 | 0.99× | 1.40× | 2/5 | 5/5 |
| exact-Title-8 | 128.28 | 197.69 | 132.93 | 0.99× | 1.67× | 2/5 | 4/5 |
| many-dense-SNAPPY-group | 80.60 | 54.72 | 88.87 | 0.96× | 0.61× | 2/5 | 0/5 |
| self-many-exact | 28.33 | 34.93 | 27.43 | 1.03× | 1.27× | 3/5 | 5/5 |
| self-hot-group | 14.77 | 23.15 | 13.45 | 1.10× | 1.55× | 4/5 | 5/5 |
| self-many-group | 49.17 | 49.06 | 49.11 | 1.00× | 0.93× | 3/5 | 2/5 |
| self-spread-group | 12.50 | 18.79 | 12.46 | 1.06× | 1.53× | 3/5 | 5/5 |
| report-Q15-8 | 53.36 | 71.21 | 54.03 | 0.99× | 1.42× | 2/5 | 4/5 |
| report-Q14-8 | 47.95 | 83.87 | 48.77 | 0.97× | 1.61× | 0/5 | 5/5 |
| top8 | 33.98 | 47.91 | 33.17 | 1.01× | 1.28× | 4/5 | 4/5 |
| phrases8 | 28.41 | 36.14 | 28.43 | 1.01× | 1.27× | 3/5 | 5/5 |
| Q38 Title ranking | 12.63 | 34.48 | 12.42 | 1.04× | 2.72× | 3/5 | 5/5 |
| Q37 URL ranking | 27.67 | 60.16 | 27.10 | 0.97× | 2.29× | 2/5 | 5/5 |
| report-Q15-100 | 420.37 | 695.79 | 444.37 | 1.01× | 1.48× | 3/5 | 5/5 |
| report-Q14-100 | 626.96 | 855.50 | 717.95 | 1.01× | 2.20× | 3/5 | 5/5 |
| Q13 phrase ranking | 258.50 | 511.63 | 268.07 | 0.89× | 1.88× | 1/5 | 5/5 |
| Q6 distinct phrases | 276.90 | 425.02 | 253.07 | 1.00× | 1.66× | 2/5 | 5/5 |
| large-24-exact | 831.03 | 368.78 | 954.67 | 0.87× | 0.37× | 1/5 | 0/5 |
| large-17-group | 435.73 | 270.84 | 407.26 | 1.01× | 0.67× | 3/5 | 2/5 |
| large-8-exact | 125.63 | 78.67 | 134.82 | 0.92× | 0.58× | 2/5 | 0/5 |

[range47-b](range47-b.csv)

