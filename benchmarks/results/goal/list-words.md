### list-word versus list-length and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | list-length | DuckDB | Candidate | vs list-length | vs DuckDB | Wins vs list-length | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| common-plain-first-2 | 2.50 | 4.35 | 2.59 | 0.95× | 1.67× | 2/8 | 8/8 |
| common-plain-last-4 | 2.59 | 5.72 | 2.60 | 0.99× | 2.17× | 2/8 | 8/8 |
| common-plain-first-64 | 2.45 | 5.77 | 2.50 | 0.96× | 2.29× | 2/8 | 8/8 |
| common-plain-last-64 | 2.48 | 5.71 | 2.47 | 1.03× | 2.17× | 6/8 | 8/8 |
| common-plain-dense-64 | 3.33 | 5.92 | 3.07 | 1.18× | 1.99× | 7/8 | 8/8 |
| common-plain-dense-256 | 4.84 | 8.16 | 3.24 | 1.49× | 2.46× | 8/8 | 8/8 |
| common-dict-first-2 | 0.88 | 2.11 | 0.83 | 1.10× | 2.41× | 5/8 | 7/8 |
| common-dict-last-4 | 0.81 | 2.46 | 0.80 | 1.02× | 3.07× | 5/8 | 8/8 |
| common-dict-first-64 | 1.04 | 3.22 | 1.20 | 0.95× | 2.85× | 3/8 | 7/8 |
| common-dict-last-64 | 1.64 | 5.17 | 1.29 | 1.11× | 3.18× | 5/8 | 8/8 |
| common-dict-dense-64 | 1.10 | 3.40 | 1.09 | 1.00× | 3.06× | 4/8 | 8/8 |
| common-dict-dense-256 | 1.56 | 6.21 | 1.55 | 1.03× | 3.75× | 5/8 | 7/8 |
| members-models-8 | 1.04 | 7.18 | 1.06 | 1.00× | 6.87× | 4/8 | 8/8 |
| members-2-8 | 14.38 | 35.15 | 14.25 | 1.02× | 2.43× | 7/8 | 8/8 |
| members-8-8 | 14.74 | 40.32 | 14.87 | 1.01× | 2.65× | 5/8 | 8/8 |
| members-64-8 | 16.47 | 42.32 | 15.30 | 1.07× | 2.71× | 5/8 | 8/8 |
| members-512-8 | 15.74 | 43.84 | 15.46 | 1.02× | 2.78× | 5/8 | 8/8 |
| members-4096-8 | 18.51 | 68.86 | 17.89 | 1.03× | 3.87× | 5/8 | 8/8 |
| members-models-100 | 6.56 | 69.78 | 6.41 | 1.00× | 10.57× | 4/8 | 8/8 |
| members-2-100 | 104.58 | 294.12 | 106.26 | 0.96× | 2.74× | 2/8 | 8/8 |
| members-8-100 | 106.35 | 321.05 | 104.78 | 1.02× | 3.07× | 5/8 | 8/8 |
| members-64-100 | 107.80 | 346.24 | 111.01 | 0.99× | 3.18× | 4/8 | 8/8 |
| members-512-100 | 119.10 | 331.15 | 111.57 | 1.01× | 3.00× | 6/8 | 8/8 |
| members-4096-100 | 134.17 | 479.65 | 122.08 | 1.06× | 3.87× | 5/8 | 8/8 |

[list-words](list-words.csv)

