## v46, v45 and DuckDB in all six engine orders

Each case has 24 paired rounds in the guest on local files. Each engine permutation occurs 4 times. Every engine follows each other engine equally often, including across round boundaries. Both versions ran first in the untimed reference position in two of the four runs. Both query orders, results, recorded timings, binaries and the monotonic clock were checked.

| Runs | v45 vs DuckDB | v46 vs DuckDB | v45 sum | v46 sum | v46 vs v45 | v46 wins vs v45 |
|---|---:|---:|---:|---:|---:|---:|
| paired46-a | 2.70× | 2.60× | 2.00× | 2.26× | 0.95× | 7/18 |
| paired46-b | 2.89× | 2.69× | 2.55× | 2.49× | 0.95× | 7/18 |
| mirror46-a | 2.67× | 2.61× | 2.05× | 2.29× | 1.01× | 12/18 |
| mirror46-b | 2.71× | 2.71× | 2.10× | 2.36× | 1.02× | 12/18 |
| Balanced | 2.68× | 2.63× | 2.19× | 2.38× | 0.98× | 10/18 |

The central 95% ranges from 4,000 resamples of complete three-engine rotations within each run and query were 2.56–2.69× by geometric mean and 2.12–2.51× by summed medians for v46 against DuckDB. Against v45 they were 0.96–1.00× and 1.00–1.17×. These describe variation within this comparison. Runs on different hardware or under different load may vary more.

### Paired results

Medians in milliseconds. Speedups are medians of per-round ratios. CPU is the whole guest cgroup during each timed call. The last column counts calls with recorded guest reads in the same order as the time columns.

| Query | v45 | DuckDB | v46 | vs v45 | vs DuckDB | v45 CPU | v46 CPU | With reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 13.94 | 39.12 | 13.81 | 1.01× | 2.71× | 101.8 | 103.6 | 0 / 0 / 0 |
| Hits regions | 4.14 | 9.20 | 4.34 | 1.00× | 2.15× | 28.6 | 29.7 | 0 / 0 / 0 |
| SF10 lineitem | 47.02 | 124.62 | 47.01 | 1.01× | 2.65× | 361.5 | 355.3 | 0 / 0 / 0 |
| Q2 count | 5.10 | 33.57 | 5.24 | 0.95× | 7.01× | 32.8 | 32.4 | 0 / 0 / 0 |
| Q8 grouped count | 4.24 | 36.91 | 4.55 | 0.97× | 8.99× | 25.8 | 27.5 | 0 / 0 / 0 |
| URL nonempty | 11.88 | 64.18 | 30.44 | 0.45× | 2.09× | 45.8 | 196.1 | 0 / 0 / 0 |
| Title nonempty | 41.54 | 100.80 | 51.28 | 0.78× | 1.79× | 243.1 | 325.1 | 0 / 0 / 0 |
| Model nonempty | 1.06 | 4.63 | 1.00 | 1.02× | 4.48× | 4.5 | 4.2 | 0 / 0 / 0 |
| Q37 URL ranking | 29.65 | 65.49 | 34.90 | 0.99× | 2.00× | 140.8 | 178.4 | 0 / 0 / 0 |
| Q38 Title ranking | 13.69 | 37.61 | 14.37 | 0.98× | 2.63× | 65.3 | 64.8 | 0 / 0 / 0 |
| Q5 distinct users | 132.69 | 436.29 | 168.67 | 0.92× | 2.79× | 925.5 | 1196.0 | 0 / 0 / 1 |
| Q6 distinct phrases | 337.95 | 576.75 | 284.91 | 1.16× | 1.75× | 2383.0 | 2059.1 | 2 / 1 / 3 |
| Q13 phrase ranking | 407.62 | 675.17 | 335.89 | 1.12× | 1.68× | 2799.2 | 2429.2 | 4 / 1 / 5 |
| Q21 URL contains | 581.93 | 2006.53 | 482.32 | 1.12× | 3.18× | 4556.4 | 3800.5 | 3 / 2 / 1 |
| Q9 distinct users by region | 326.87 | 589.16 | 343.11 | 1.11× | 1.93× | 2321.0 | 2348.8 | 1 / 0 / 0 |
| Q11 distinct users by model | 77.18 | 155.97 | 67.71 | 1.21× | 2.24× | 565.9 | 475.4 | 0 / 1 / 0 |
| Q14 distinct users by phrase | 683.72 | 1452.89 | 644.05 | 1.08× | 2.26× | 4704.0 | 4709.6 | 1 / 19 / 0 |
| Q15 engine and phrase ranking | 580.42 | 822.38 | 506.74 | 1.19× | 1.64× | 4081.4 | 3726.0 | 0 / 0 / 0 |

### Previous engine

Each cell is median wall time in ms after a call to the named engine. These are associations. Other changes, such as file cache pressure, can also affect successive calls.

| Query | v45 after DuckDB | v45 after v46 | v46 after DuckDB | v46 after v45 | DuckDB after v45 | DuckDB after v46 |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 16.37 | 12.74 | 13.81 | 13.80 | 39.12 | 38.53 |
| Hits regions | 4.36 | 3.99 | 4.43 | 4.28 | 9.56 | 9.09 |
| SF10 lineitem | 47.02 | 47.54 | 48.44 | 46.86 | 127.41 | 119.73 |
| Q2 count | 5.40 | 4.77 | 5.20 | 5.24 | 37.41 | 30.92 |
| Q8 grouped count | 4.17 | 4.80 | 4.43 | 4.55 | 36.41 | 39.53 |
| URL nonempty | 12.46 | 10.84 | 32.22 | 26.29 | 66.74 | 61.49 |
| Title nonempty | 42.90 | 40.17 | 53.22 | 50.19 | 95.53 | 102.06 |
| Model nonempty | 1.07 | 1.03 | 1.08 | 0.93 | 4.80 | 4.46 |
| Q37 URL ranking | 29.12 | 31.92 | 41.06 | 29.67 | 65.49 | 67.03 |
| Q38 Title ranking | 13.41 | 13.95 | 14.59 | 13.85 | 38.32 | 37.39 |
| Q5 distinct users | 142.01 | 124.68 | 174.65 | 145.91 | 474.03 | 361.35 |
| Q6 distinct phrases | 428.53 | 314.72 | 346.30 | 269.09 | 527.37 | 640.12 |
| Q13 phrase ranking | 503.22 | 390.30 | 405.55 | 299.12 | 700.80 | 626.38 |
| Q21 URL contains | 718.65 | 498.86 | 662.37 | 440.98 | 2024.65 | 1533.87 |
| Q9 distinct users by region | 320.45 | 334.59 | 400.26 | 274.78 | 670.85 | 543.05 |
| Q11 distinct users by model | 77.18 | 76.82 | 72.86 | 61.77 | 174.94 | 136.56 |
| Q14 distinct users by phrase | 713.26 | 606.24 | 646.08 | 638.22 | 1302.55 | 1466.64 |
| Q15 engine and phrase ranking | 575.03 | 606.51 | 603.31 | 472.24 | 815.54 | 860.78 |

[paired46-a](paired46-a.csv) · [paired46-b](paired46-b.csv) · [mirror46-a](mirror46-a.csv) · [mirror46-b](mirror46-b.csv)
