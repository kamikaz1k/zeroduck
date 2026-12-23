## v47, v46 and DuckDB in all six engine orders

Each case has 24 paired rounds in the guest on local files. Each engine permutation occurs 4 times. Every engine follows each other engine equally often, including across round boundaries. Both versions ran first in the untimed reference position in two of the four runs. Both query orders, results, recorded timings, binaries and the monotonic clock were checked.

| Runs | v46 vs DuckDB | v47 vs DuckDB | v46 sum | v47 sum | v47 vs v46 | v47 wins vs v46 |
|---|---:|---:|---:|---:|---:|---:|
| balanced47-a | 2.62× | 2.81× | 2.32× | 2.03× | 1.09× | 10/18 |
| balanced47-b | 2.60× | 3.00× | 2.18× | 2.28× | 1.07× | 12/18 |
| balanced47-swap-a | 2.61× | 2.83× | 1.93× | 1.96× | 1.09× | 13/18 |
| balanced47-swap-b | 2.63× | 3.02× | 1.78× | 2.32× | 1.20× | 14/18 |
| Balanced | 2.62× | 2.92× | 2.24× | 2.21× | 1.09× | 13/18 |

The central 95% ranges from 4,000 resamples of complete three-engine rotations within each run and query were 2.81–3.02× by geometric mean and 2.07–2.48× by summed medians for v47 against DuckDB. Against v46 they were 1.05–1.13× and 0.92–1.22×. These describe variation within this comparison. Runs on different hardware or under different load may vary more.

### Paired results

Medians in milliseconds. Speedups are medians of per-round ratios. CPU is the whole guest cgroup during each timed call. The last column counts calls with recorded guest reads in the same order as the time columns.

| Query | v46 | DuckDB | v47 | vs v46 | vs DuckDB | v46 CPU | v47 CPU | With reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 13.07 | 37.88 | 14.43 | 0.99× | 2.81× | 95.6 | 105.9 | 0 / 0 / 0 |
| Hits regions | 4.97 | 10.18 | 4.84 | 0.99× | 2.20× | 32.5 | 32.4 | 0 / 0 / 0 |
| SF10 lineitem | 73.02 | 160.74 | 74.33 | 0.97× | 2.50× | 567.2 | 572.6 | 0 / 0 / 0 |
| Q2 count | 5.81 | 49.66 | 6.19 | 1.01× | 7.77× | 35.5 | 38.2 | 0 / 0 / 0 |
| Q8 grouped count | 5.94 | 51.68 | 7.69 | 0.95× | 8.53× | 35.0 | 47.6 | 0 / 0 / 0 |
| URL nonempty | 45.30 | 103.11 | 18.97 | 2.53× | 5.08× | 311.0 | 82.0 | 0 / 0 / 0 |
| Title nonempty | 68.56 | 150.54 | 64.15 | 1.22× | 2.36× | 446.8 | 405.6 | 0 / 0 / 0 |
| Model nonempty | 1.31 | 5.94 | 1.44 | 1.00× | 4.42× | 5.5 | 5.2 | 0 / 0 / 0 |
| Q37 URL ranking | 45.39 | 77.77 | 38.85 | 1.06× | 2.11× | 225.5 | 205.5 | 0 / 0 / 0 |
| Q38 Title ranking | 22.56 | 61.08 | 25.97 | 1.05× | 2.83× | 104.7 | 112.2 | 0 / 0 / 0 |
| Q5 distinct users | 179.05 | 591.30 | 204.76 | 1.12× | 3.66× | 1242.4 | 1414.4 | 0 / 0 / 0 |
| Q6 distinct phrases | 397.35 | 740.62 | 506.93 | 1.02× | 1.54× | 2977.6 | 3805.4 | 0 / 0 / 0 |
| Q13 phrase ranking | 592.86 | 906.43 | 504.39 | 1.13× | 2.11× | 4500.6 | 3794.7 | 5 / 0 / 7 |
| Q21 URL contains | 566.82 | 2194.72 | 579.44 | 1.04× | 3.84× | 4385.3 | 4496.6 | 3 / 2 / 3 |
| Q9 distinct users by region | 429.44 | 937.13 | 645.48 | 0.88× | 1.69× | 3074.3 | 4345.4 | 0 / 0 / 0 |
| Q11 distinct users by model | 106.79 | 214.06 | 140.06 | 1.08× | 2.39× | 767.5 | 911.1 | 0 / 8 / 0 |
| Q14 distinct users by phrase | 1036.49 | 2486.22 | 811.19 | 1.18× | 3.18× | 7559.2 | 6120.4 | 3 / 21 / 2 |
| Q15 engine and phrase ranking | 744.62 | 954.33 | 759.39 | 1.06× | 1.27× | 5167.4 | 5528.1 | 6 / 0 / 5 |

### Previous engine

Each cell is median wall time in ms after a call to the named engine. These are associations. Other changes, such as file cache pressure, can also affect successive calls.

| Query | v46 after DuckDB | v46 after v47 | v47 after DuckDB | v47 after v46 | DuckDB after v46 | DuckDB after v47 |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 14.42 | 12.92 | 14.06 | 15.46 | 36.03 | 39.11 |
| Hits regions | 5.13 | 4.75 | 4.81 | 4.92 | 11.14 | 9.94 |
| SF10 lineitem | 60.37 | 87.01 | 57.98 | 90.98 | 156.29 | 167.86 |
| Q2 count | 5.37 | 6.57 | 6.08 | 7.34 | 48.14 | 49.66 |
| Q8 grouped count | 4.50 | 7.02 | 6.99 | 8.14 | 49.30 | 61.88 |
| URL nonempty | 47.36 | 44.69 | 18.37 | 20.09 | 104.46 | 97.80 |
| Title nonempty | 68.36 | 68.56 | 70.80 | 56.92 | 142.33 | 171.61 |
| Model nonempty | 1.22 | 1.40 | 1.52 | 1.33 | 6.08 | 5.61 |
| Q37 URL ranking | 50.13 | 38.12 | 37.75 | 43.63 | 77.73 | 89.30 |
| Q38 Title ranking | 22.72 | 22.56 | 21.07 | 27.36 | 58.53 | 71.68 |
| Q5 distinct users | 301.82 | 158.01 | 207.45 | 192.28 | 641.27 | 575.98 |
| Q6 distinct phrases | 368.54 | 562.94 | 610.46 | 457.64 | 792.91 | 714.27 |
| Q13 phrase ranking | 699.21 | 482.83 | 574.70 | 407.72 | 906.43 | 880.78 |
| Q21 URL contains | 624.81 | 551.50 | 538.29 | 588.30 | 2184.55 | 2194.72 |
| Q9 distinct users by region | 552.88 | 341.67 | 623.78 | 651.06 | 766.40 | 1036.54 |
| Q11 distinct users by model | 107.22 | 104.65 | 133.47 | 140.06 | 208.41 | 283.03 |
| Q14 distinct users by phrase | 1044.35 | 1005.20 | 996.66 | 715.78 | 3211.74 | 2134.87 |
| Q15 engine and phrase ranking | 619.65 | 795.91 | 673.61 | 1234.49 | 934.79 | 1011.13 |

[balanced47-a](balanced47-a.csv) · [balanced47-b](balanced47-b.csv) · [balanced47-swap-a](balanced47-swap-a.csv) · [balanced47-swap-b](balanced47-swap-b.csv)
