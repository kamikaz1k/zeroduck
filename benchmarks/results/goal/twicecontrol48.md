# Switching queries and repeating them immediately · control-copy

Each engine runs all 18 analytical queries twice in a row per query, before changing engines. A and B reverse the order of the pairs. All six engine orders occur equally often after one warmup list per direction. ZeroLang launches a new command per call. DuckDB remains active for one direction. All 36 calls count toward the actual pass. First and Repeat below are subtotals of measured calls within that pass.

A repeated query may benefit from several effects, including cached input, CPU scheduling, allocator reuse and warm state in DuckDB. The comparison does not isolate any single effect. Raw outputs are checked against the same 18 reference results on each invocation. The diagnostic is separate from both the single-query trial and the original full passes.

| Order | Calls | Reader | Geometric | Reader ms | DuckDB ms | Summed | Gap ms | Median ratio | At 2× |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | First | v47 | 2.369× | 4782.67 | 9686.90 | 2.025× | -60.78 | 1.808× | 2/6 |
| A | First | control-copy | 2.580× | 4734.62 | 9686.90 | 2.046× | -108.82 | 2.268× | 3/6 |
| A | Repeat | v47 | 2.734× | 3114.81 | 7726.43 | 2.481× | -748.40 | 2.616× | 6/6 |
| A | Repeat | control-copy | 2.856× | 3757.03 | 7726.43 | 2.057× | -106.19 | 2.349× | 5/6 |
| A | All 36 | v47 | 2.433× | 8413.84 | 18749.38 | 2.228× | -960.86 | 2.114× | 5/6 |
| A | All 36 | control-copy | 2.685× | 9333.33 | 18749.38 | 2.009× | -41.36 | 2.223× | 3/6 |
| B | First | v47 | 2.367× | 3948.23 | 9156.76 | 2.319× | -630.15 | 2.214× | 3/6 |
| B | First | control-copy | 3.153× | 3214.77 | 9156.76 | 2.848× | -1363.61 | 2.657× | 6/6 |
| B | Repeat | v47 | 2.523× | 2973.59 | 6924.83 | 2.329× | -488.82 | 2.171× | 4/6 |
| B | Repeat | control-copy | 3.058× | 2378.94 | 6924.83 | 2.911× | -1083.47 | 2.734× | 6/6 |
| B | All 36 | v47 | 2.350× | 7009.95 | 16437.80 | 2.345× | -1208.95 | 2.315× | 4/6 |
| B | All 36 | control-copy | 3.101× | 5756.10 | 16437.80 | 2.856× | -2462.81 | 2.654× | 6/6 |
| Both | First | v47 | 2.279× | 4334.28 | 8904.78 | 2.054× | -118.11 | 1.876× | 5/12 |
| Both | First | control-copy | 2.761× | 3682.59 | 8904.78 | 2.418× | -769.80 | 2.536× | 9/12 |
| Both | Repeat | v47 | 2.636× | 2938.28 | 7248.88 | 2.467× | -686.16 | 2.461× | 10/12 |
| Both | Repeat | control-copy | 3.015× | 2615.99 | 7248.88 | 2.771× | -1008.45 | 2.638× | 11/12 |
| Both | All 36 | v47 | 2.354× | 7337.18 | 17810.64 | 2.427× | -1568.14 | 2.211× | 9/12 |
| Both | All 36 | control-copy | 2.837× | 6528.74 | 17810.64 | 2.728× | -2376.58 | 2.544× | 9/12 |

Geometric averages the median paired speedups per query. The All 36 row combines both calls to each query before taking any medians. Gap is the sum of the reader medians less half the sum of the DuckDB medians, in ms. Median ratio and hits use each measured pass or subtotal.

## v47 differences by query

Times in ms, read volumes in MiB. First and Repeat are separate medians. Saved and the ratio are medians of within-pair differences and ratios. Reads and CPU include any concurrent guest activity.

| Query | First | Repeat | Saved | A | B | Ratio | Repeat faster | Reads first | Reads repeat | MiB first | MiB repeat | CPU first | CPU repeat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 49.25 | 12.90 | +36.35 | 4.298× | 2.406× | 3.923× | 12/12 | 10/12 | 0/12 | 58.16 | 0.00 | 137.57 | 91.93 |
| Hits regions | 11.22 | 5.39 | +6.33 | 2.428× | 1.341× | 2.042× | 12/12 | 10/12 | 0/12 | 3.14 | 0.00 | 44.35 | 36.23 |
| SF10 lineitem | 135.87 | 60.47 | +70.16 | 2.497× | 1.879× | 2.186× | 12/12 | 11/12 | 2/12 | 164.08 | 0.00 | 583.70 | 440.03 |
| Q2 count | 5.78 | 5.32 | +0.23 | 1.076× | 0.986× | 1.033× | 7/12 | 6/12 | 3/12 | 0.01 | 0.00 | 29.84 | 29.88 |
| Q8 grouped count | 4.56 | 4.45 | +0.73 | 1.026× | 1.351× | 1.188× | 10/12 | 4/12 | 1/12 | 0.00 | 0.00 | 27.99 | 25.53 |
| URL nonempty | 42.54 | 11.90 | +29.44 | 3.689× | 3.199× | 3.199× | 12/12 | 12/12 | 2/12 | 101.34 | 0.00 | 149.40 | 50.81 |
| Title nonempty | 126.98 | 41.59 | +87.50 | 3.220× | 2.773× | 2.923× | 12/12 | 10/12 | 2/12 | 145.06 | 0.00 | 705.12 | 230.03 |
| Model nonempty | 2.16 | 1.49 | +1.04 | 1.361× | 1.840× | 1.628× | 11/12 | 11/12 | 0/12 | 0.17 | 0.00 | 6.40 | 5.43 |
| Q37 URL ranking | 63.16 | 49.18 | +8.89 | 1.214× | 1.157× | 1.214× | 9/12 | 9/12 | 1/12 | 1.04 | 0.00 | 314.10 | 254.13 |
| Q38 Title ranking | 20.72 | 19.19 | +1.65 | 1.111× | 1.178× | 1.111× | 9/12 | 8/12 | 1/12 | 0.28 | 0.00 | 89.04 | 90.47 |
| Q5 distinct users | 188.65 | 149.31 | +31.27 | 1.489× | 1.242× | 1.283× | 10/12 | 5/12 | 2/12 | 0.00 | 0.00 | 1309.75 | 977.50 |
| Q6 distinct phrases | 313.90 | 360.13 | -55.01 | 1.072× | 0.620× | 0.840× | 4/12 | 3/12 | 3/12 | 0.00 | 0.00 | 2289.70 | 2559.72 |
| Q13 phrase ranking | 334.67 | 294.38 | +10.49 | 1.054× | 1.029× | 1.029× | 7/12 | 4/12 | 2/12 | 0.00 | 0.00 | 2477.81 | 2096.45 |
| Q21 URL contains | 1462.78 | 634.32 | +789.87 | 2.142× | 2.524× | 2.207× | 12/12 | 12/12 | 10/12 | 1199.09 | 134.81 | 7216.43 | 3731.97 |
| Q9 distinct users by region | 400.69 | 291.20 | +31.17 | 1.392× | 1.064× | 1.106× | 10/12 | 12/12 | 6/12 | 55.80 | 0.02 | 2544.67 | 1946.17 |
| Q11 distinct users by model | 83.00 | 58.08 | +16.66 | 1.287× | 1.311× | 1.311× | 11/12 | 12/12 | 3/12 | 4.39 | 0.00 | 528.18 | 417.44 |
| Q14 distinct users by phrase | 509.96 | 468.91 | +12.06 | 0.997× | 1.035× | 1.035× | 6/12 | 8/12 | 8/12 | 9.08 | 0.36 | 3568.41 | 3275.98 |
| Q15 engine and phrase ranking | 578.40 | 470.07 | +126.87 | 1.563× | 1.188× | 1.273× | 10/12 | 12/12 | 4/12 | 17.49 | 0.00 | 4221.17 | 3437.90 |

## control-copy differences by query

Times in ms, read volumes in MiB. First and Repeat are separate medians. Saved and the ratio are medians of within-pair differences and ratios. Reads and CPU include any concurrent guest activity.

| Query | First | Repeat | Saved | A | B | Ratio | Repeat faster | Reads first | Reads repeat | MiB first | MiB repeat | CPU first | CPU repeat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 47.23 | 11.94 | +35.59 | 4.348× | 1.290× | 3.588× | 12/12 | 10/12 | 0/12 | 5.94 | 0.00 | 119.48 | 88.78 |
| Hits regions | 9.67 | 4.65 | +4.37 | 2.164× | 1.319× | 1.734× | 12/12 | 9/12 | 0/12 | 0.35 | 0.00 | 38.11 | 31.47 |
| SF10 lineitem | 127.09 | 46.26 | +70.80 | 2.970× | 1.520× | 2.205× | 12/12 | 8/12 | 0/12 | 48.40 | 0.00 | 542.88 | 362.86 |
| Q2 count | 6.66 | 4.43 | +2.38 | 2.214× | 1.050× | 1.650× | 10/12 | 8/12 | 1/12 | 0.06 | 0.00 | 29.56 | 29.27 |
| Q8 grouped count | 4.37 | 4.35 | -0.15 | 0.946× | 1.335× | 0.970× | 5/12 | 3/12 | 1/12 | 0.00 | 0.00 | 28.11 | 26.12 |
| URL nonempty | 30.89 | 11.38 | +19.92 | 3.544× | 1.690× | 2.828× | 12/12 | 10/12 | 0/12 | 133.17 | 0.00 | 133.06 | 44.41 |
| Title nonempty | 74.46 | 42.37 | +31.87 | 2.255× | 1.619× | 1.801× | 12/12 | 9/12 | 1/12 | 234.73 | 0.00 | 443.68 | 244.34 |
| Model nonempty | 1.94 | 1.26 | +0.68 | 1.809× | 1.343× | 1.472× | 12/12 | 10/12 | 0/12 | 0.29 | 0.00 | 6.07 | 5.40 |
| Q37 URL ranking | 35.94 | 29.86 | +5.41 | 1.190× | 1.090× | 1.153× | 11/12 | 9/12 | 1/12 | 12.34 | 0.00 | 174.91 | 139.34 |
| Q38 Title ranking | 15.84 | 15.09 | +0.22 | 1.043× | 0.987× | 1.016× | 7/12 | 6/12 | 1/12 | 8.18 | 0.00 | 69.47 | 64.35 |
| Q5 distinct users | 160.45 | 117.69 | +23.45 | 1.619× | 1.087× | 1.211× | 11/12 | 3/12 | 2/12 | 0.00 | 0.00 | 1042.18 | 803.49 |
| Q6 distinct phrases | 295.16 | 260.08 | +7.57 | 1.287× | 1.001× | 1.030× | 7/12 | 2/12 | 2/12 | 0.00 | 0.00 | 2152.29 | 1861.60 |
| Q13 phrase ranking | 349.91 | 334.60 | +16.24 | 0.951× | 1.299× | 1.054× | 9/12 | 9/12 | 7/12 | 0.04 | 0.02 | 2539.18 | 2363.67 |
| Q21 URL contains | 1084.90 | 476.33 | +451.89 | 1.476× | 2.139× | 2.004× | 11/12 | 12/12 | 9/12 | 1167.11 | 115.32 | 5956.92 | 3570.20 |
| Q9 distinct users by region | 365.39 | 340.26 | +72.41 | 2.091× | 1.089× | 1.275× | 10/12 | 10/12 | 7/12 | 29.27 | 0.02 | 2351.19 | 2185.82 |
| Q11 distinct users by model | 68.04 | 58.97 | +9.98 | 1.144× | 1.231× | 1.147× | 11/12 | 12/12 | 3/12 | 1.91 | 0.00 | 437.85 | 422.77 |
| Q14 distinct users by phrase | 540.39 | 468.15 | +57.62 | 1.030× | 1.167× | 1.144× | 8/12 | 6/12 | 7/12 | 0.01 | 0.05 | 3825.70 | 3201.76 |
| Q15 engine and phrase ranking | 464.26 | 388.33 | +26.82 | 1.004× | 1.191× | 1.074× | 8/12 | 12/12 | 4/12 | 17.36 | 0.00 | 3206.11 | 2823.76 |

## DuckDB differences by query

Times in ms, read volumes in MiB. First and Repeat are separate medians. Saved and the ratio are medians of within-pair differences and ratios. Reads and CPU include any concurrent guest activity.

| Query | First | Repeat | Saved | A | B | Ratio | Repeat faster | Reads first | Reads repeat | MiB first | MiB repeat | CPU first | CPU repeat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 124.65 | 42.24 | +74.86 | 3.004× | 1.707× | 2.390× | 12/12 | 12/12 | 0/12 | 94.07 | 0.00 | 630.02 | 307.68 |
| Hits regions | 17.19 | 11.09 | +6.03 | 1.540× | 1.406× | 1.441× | 12/12 | 12/12 | 0/12 | 6.16 | 0.00 | 92.01 | 67.59 |
| SF10 lineitem | 296.21 | 153.92 | +153.04 | 1.782× | 2.069× | 2.005× | 11/12 | 12/12 | 0/12 | 346.45 | 0.00 | 2147.13 | 1168.15 |
| Q2 count | 57.98 | 40.83 | +19.82 | 2.750× | 0.963× | 1.522× | 9/12 | 6/12 | 0/12 | 8.04 | 0.00 | 342.12 | 243.98 |
| Q8 grouped count | 46.53 | 41.72 | +4.83 | 1.020× | 1.902× | 1.153× | 9/12 | 7/12 | 0/12 | 8.35 | 0.00 | 273.39 | 241.98 |
| URL nonempty | 94.81 | 65.02 | +38.02 | 1.737× | 1.479× | 1.668× | 12/12 | 12/12 | 0/12 | 113.44 | 0.00 | 631.68 | 423.63 |
| Title nonempty | 159.62 | 110.65 | +44.08 | 1.246× | 1.625× | 1.397× | 11/12 | 12/12 | 1/12 | 164.60 | 0.00 | 1084.20 | 751.33 |
| Model nonempty | 6.07 | 4.40 | +1.25 | 1.192× | 1.388× | 1.208× | 10/12 | 6/12 | 0/12 | 0.17 | 0.00 | 25.44 | 21.52 |
| Q37 URL ranking | 67.36 | 64.11 | +10.71 | 1.192× | 1.182× | 1.192× | 11/12 | 10/12 | 0/12 | 14.43 | 0.00 | 286.11 | 260.65 |
| Q38 Title ranking | 50.97 | 37.85 | +10.16 | 1.032× | 1.505× | 1.232× | 10/12 | 12/12 | 0/12 | 19.55 | 0.00 | 186.47 | 166.03 |
| Q5 distinct users | 374.81 | 434.67 | -2.19 | 0.996× | 1.004× | 0.998× | 6/12 | 7/12 | 0/12 | 23.39 | 0.00 | 2875.54 | 3332.04 |
| Q6 distinct phrases | 544.13 | 443.12 | +95.49 | 1.739× | 0.968× | 1.226× | 8/12 | 5/12 | 0/12 | 0.00 | 0.00 | 4139.05 | 3391.85 |
| Q13 phrase ranking | 597.17 | 444.07 | +71.11 | 1.017× | 1.489× | 1.167× | 8/12 | 6/12 | 4/12 | 2.86 | 0.00 | 4502.86 | 3333.62 |
| Q21 URL contains | 2605.22 | 2886.71 | +164.74 | 1.070× | 1.178× | 1.070× | 8/12 | 12/12 | 12/12 | 2201.98 | 1562.39 | 20194.45 | 22003.24 |
| Q9 distinct users by region | 681.42 | 533.94 | +42.48 | 1.317× | 0.979× | 1.070× | 6/12 | 12/12 | 5/12 | 110.42 | 0.00 | 5151.47 | 3981.03 |
| Q11 distinct users by model | 156.21 | 127.03 | +20.89 | 1.189× | 1.170× | 1.170× | 10/12 | 12/12 | 2/12 | 28.17 | 0.00 | 1102.58 | 939.08 |
| Q14 distinct users by phrase | 2024.33 | 1082.29 | +729.69 | 2.306× | 1.093× | 1.564× | 11/12 | 12/12 | 11/12 | 134.03 | 24.79 | 15725.66 | 8289.94 |
| Q15 engine and phrase ranking | 1000.10 | 725.21 | +344.92 | 1.162× | 2.387× | 1.528× | 10/12 | 12/12 | 5/12 | 57.81 | 0.00 | 7628.01 | 5619.65 |

## Actual totals in milliseconds

| Pass | v47 | DuckDB | Trial | Trial vs v47 | Trial vs DuckDB |
|---|---:|---:|---:|---:|---:|
| A1 | 7347.27 | 18313.24 | 10740.73 | 0.684× | 1.705× |
| A2 | 8088.67 | 16834.88 | 9328.47 | 0.867× | 1.805× |
| A3 | 12716.64 | 23726.77 | 8614.55 | 1.476× | 2.754× |
| A4 | 10104.58 | 21699.30 | 6394.20 | 1.580× | 3.394× |
| A5 | 7404.39 | 21109.66 | 12026.20 | 0.616× | 1.755× |
| A6 | 10261.55 | 21206.81 | 8030.33 | 1.278× | 2.641× |
| B1 | 6854.40 | 12944.71 | 5794.59 | 1.183× | 2.234× |
| B2 | 7415.83 | 16860.13 | 6890.36 | 1.076× | 2.447× |
| B3 | 8480.94 | 25401.81 | 8335.72 | 1.017× | 3.047× |
| B4 | 6463.09 | 16266.27 | 6669.99 | 0.969× | 2.439× |
| B5 | 14418.93 | 20319.20 | 7100.98 | 2.031× | 2.861× |
| B6 | 8223.33 | 19386.04 | 5871.25 | 1.401× | 3.302× |

[Forward](twicecontrol48-a.csv) · [Reverse](twicecontrol48-b.csv) · [Audit](../../vm/adjacent_reads.py)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [twicecontrol48-a-load](twicecontrol48-a-load.csv) | 295 | 110 | 44,607 | 49 | 363,839 | 359,770 | [Before](twicecontrol48-a-load-start.txt) · [After](twicecontrol48-a-load-end.txt) |
| [twicecontrol48-b-load](twicecontrol48-b-load.csv) | 497 | 541 | 29,551 | 33 | 280,210 | 275,925 | [Before](twicecontrol48-b-load-start.txt) · [After](twicecontrol48-b-load-end.txt) |
