# direct-lend, v47 and DuckDB on matched sequences of 18 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 2.848× | 4618.0 | 8673.7 | 1.878× | +281.2 | 1.753× | 5/12 | +582.4 |
| A | All | direct-lend | 2.507× | 4197.5 | 8673.7 | 2.066× | -139.3 | 2.165× | 6/12 | -151.1 |
| A | Core | v47 | 3.247× | 2708.7 | 5174.5 | 1.910× | +121.5 | 1.832× | 5/12 | +222.8 |
| A | Core | direct-lend | 2.656× | 2669.4 | 5174.5 | 1.938× | +82.2 | 2.143× | 7/12 | -153.0 |
| A | Added | v47 | 1.798× | 1909.3 | 3499.2 | 1.833× | +159.7 | 1.682× | 5/12 | +359.5 |
| A | Added | direct-lend | 2.048× | 1528.1 | 3499.2 | 2.290× | -221.5 | 2.988× | 7/12 | -744.1 |
| B | All | v47 | 2.946× | 4014.0 | 8343.5 | 2.079× | -157.8 | 2.054× | 8/12 | -136.4 |
| B | All | direct-lend | 2.922× | 3633.2 | 8343.5 | 2.296× | -538.5 | 2.210× | 8/12 | -399.2 |
| B | Core | v47 | 3.048× | 2608.3 | 4906.9 | 1.881× | +154.9 | 2.094× | 8/12 | -112.6 |
| B | Core | direct-lend | 3.103× | 2284.2 | 4906.9 | 2.148× | -169.3 | 2.361× | 6/12 | -376.3 |
| B | Added | v47 | 2.617× | 1405.7 | 3436.7 | 2.445× | -312.6 | 2.493× | 8/12 | -368.1 |
| B | Added | direct-lend | 2.369× | 1349.1 | 3436.7 | 2.547× | -369.3 | 2.128× | 8/12 | -129.3 |
| Both | All | v47 | 2.920× | 4261.1 | 8344.0 | 1.958× | +89.1 | 2.040× | 13/24 | -106.9 |
| Both | All | direct-lend | 2.705× | 3830.9 | 8344.0 | 2.178× | -341.1 | 2.210× | 14/24 | -399.2 |
| Both | Core | v47 | 3.175× | 2591.2 | 5134.5 | 1.982× | +23.9 | 2.043× | 13/24 | -69.9 |
| Both | Core | direct-lend | 2.885× | 2379.0 | 5134.5 | 2.158× | -188.3 | 2.143× | 13/24 | -153.0 |
| Both | Added | v47 | 2.178× | 1669.9 | 3209.5 | 1.922× | +65.1 | 2.108× | 13/24 | -76.2 |
| Both | Added | direct-lend | 2.157× | 1451.9 | 3209.5 | 2.211× | -152.9 | 2.496× | 15/24 | -417.4 |

## Paired change from v47

direct-lend won 13 of 24 passes, with a median ratio of 1.127× and a paired time saving of +559.3 ms. 6 passes crossed 2× in the favorable direction and 5 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 46.94 | 116.51 | 54.53 | 0.805× | 0.950× | 0.850× | 2.388× | 11/24 | -3.73 |
| Hits regions | 8.64 | 21.78 | 9.39 | 0.977× | 1.041× | 1.039× | 2.521× | 13/24 | -1.50 |
| SF10 lineitem | 138.45 | 325.23 | 171.10 | 0.938× | 0.969× | 0.938× | 2.496× | 11/24 | +8.49 |
| Q2 count | 7.19 | 63.19 | 8.61 | 0.796× | 0.915× | 0.833× | 7.301× | 10/24 | -22.99 |
| Q8 grouped count | 4.68 | 62.03 | 4.70 | 0.999× | 1.119× | 1.068× | 11.325× | 14/24 | -26.32 |
| URL nonempty | 41.44 | 149.16 | 52.09 | 1.247× | 0.980× | 1.051× | 3.328× | 12/24 | -22.49 |
| Title nonempty | 111.81 | 203.25 | 101.58 | 1.269× | 1.070× | 1.155× | 1.793× | 13/24 | -0.05 |
| Model nonempty | 1.93 | 6.56 | 2.05 | 0.895× | 1.224× | 1.044× | 3.589× | 12/24 | -1.23 |
| Q37 URL ranking | 38.46 | 91.54 | 37.76 | 0.827× | 1.088× | 1.072× | 2.167× | 13/24 | -8.01 |
| Q38 Title ranking | 16.02 | 54.26 | 16.25 | 1.045× | 1.063× | 1.061× | 3.287× | 15/24 | -10.88 |
| Q5 distinct users | 175.19 | 460.36 | 168.13 | 1.025× | 1.093× | 1.093× | 2.606× | 13/24 | -62.04 |
| Q6 distinct phrases | 316.90 | 601.00 | 286.24 | 0.651× | 1.127× | 1.071× | 1.569× | 15/24 | -14.26 |
| Q13 phrase ranking | 415.45 | 632.13 | 349.05 | 0.802× | 1.318× | 0.935× | 1.636× | 11/24 | +32.98 |
| Q21 URL contains | 1268.09 | 2347.45 | 1117.49 | 1.331× | 0.985× | 1.089× | 2.187× | 14/24 | -56.23 |
| Q9 distinct users by region | 340.85 | 630.10 | 312.49 | 1.327× | 1.020× | 1.064× | 2.042× | 14/24 | -2.56 |
| Q11 distinct users by model | 74.27 | 225.64 | 77.54 | 1.099× | 0.855× | 0.979× | 2.632× | 12/24 | -35.28 |
| Q14 distinct users by phrase | 671.91 | 1507.18 | 485.71 | 1.278× | 1.458× | 1.380× | 2.718× | 16/24 | -267.88 |
| Q15 engine and phrase ranking | 582.89 | 846.62 | 576.16 | 1.149× | 0.983× | 1.010× | 1.483× | 12/24 | +152.85 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 2932.8 | 12018.3 | 4382.5 | 0.669× | 2.742× | -1626.6 | 19.13 / 90.87 / 27.80 | 2713.3 / 4023.4 / 2537.8 |
| A2 | 201 | 3703.2 | 6788.5 | 4401.1 | 0.841× | 1.542× | +1006.8 | 23.59 / 50.63 / 27.52 | 2856.3 / 3528.5 / 2544.1 |
| A3 | 012 | 11056.6 | 8474.1 | 3049.4 | 3.626× | 2.779× | -1187.6 | 76.73 / 63.45 / 18.48 | 2022.8 / 2495.0 / 1732.5 |
| A4 | 021 | 4301.4 | 14969.3 | 7994.8 | 0.538× | 1.872× | +510.2 | 24.49 / 108.62 / 51.71 | 2701.4 / 3545.8 / 2113.8 |
| A5 | 210 | 3806.0 | 19486.6 | 4472.9 | 0.851× | 4.357× | -5270.4 | 23.02 / 143.98 / 27.20 | 1799.7 / 4010.9 / 2105.7 |
| A6 | 102 | 5220.2 | 8728.9 | 3552.0 | 1.470× | 2.457× | -812.4 | 31.59 / 64.27 / 22.04 | 2037.6 / 3594.4 / 2637.2 |
| A7 | 120 | 6692.2 | 18376.3 | 4705.7 | 1.422× | 3.905× | -4482.5 | 40.95 / 139.66 / 27.15 | 2399.5 / 3282.8 / 2345.9 |
| A8 | 201 | 4275.7 | 12151.6 | 9803.6 | 0.436× | 1.240× | +3727.7 | 27.07 / 89.37 / 60.79 | 1750.3 / 4290.1 / 2484.7 |
| A9 | 012 | 7729.0 | 11839.6 | 4352.8 | 1.776× | 2.720× | -1567.0 | 49.49 / 88.55 / 24.67 | 2033.8 / 3778.1 / 1781.5 |
| A10 | 021 | 6063.6 | 8748.7 | 5200.1 | 1.166× | 1.682× | +825.8 | 33.51 / 66.15 / 29.43 | 2911.3 / 3860.1 / 2250.7 |
| A11 | 210 | 7064.3 | 6727.6 | 4383.2 | 1.612× | 1.535× | +1019.4 | 42.51 / 49.56 / 25.31 | 1947.7 / 4005.5 / 1975.5 |
| A12 | 102 | 7326.6 | 7416.3 | 5023.6 | 1.458× | 1.476× | +1315.4 | 45.03 / 54.13 / 31.37 | 4028.4 / 3843.9 / 3052.3 |
| B1 | 021 | 5162.1 | 17870.3 | 5620.4 | 0.918× | 3.180× | -3314.8 | 30.07 / 132.04 / 34.66 | 911.0 / 2734.4 / 1235.3 |
| B2 | 210 | 5613.0 | 12145.3 | 7818.2 | 0.718× | 1.553× | +1745.5 | 34.69 / 86.67 / 48.39 | 1088.4 / 3664.2 / 1361.1 |
| B3 | 102 | 6896.9 | 7834.2 | 3483.7 | 1.980× | 2.249× | -433.4 | 46.13 / 58.87 / 21.63 | 1515.9 / 2013.0 / 916.5 |
| B4 | 120 | 4613.0 | 9215.3 | 4242.6 | 1.087× | 2.172× | -365.0 | 28.49 / 67.15 / 27.34 | 1171.1 / 2955.5 / 1220.2 |
| B5 | 201 | 4606.9 | 9381.2 | 5139.6 | 0.896× | 1.825× | +449.0 | 33.32 / 68.74 / 32.85 | 822.2 / 1789.0 / 1013.0 |
| B6 | 012 | 4503.1 | 9291.3 | 4852.0 | 0.928× | 1.915× | +206.3 | 28.55 / 68.04 / 29.39 | 1075.5 / 3436.5 / 1045.5 |
| B7 | 021 | 3756.3 | 7399.6 | 5139.4 | 0.731× | 1.440× | +1439.6 | 20.80 / 50.86 / 31.37 | 1343.3 / 3206.1 / 954.8 |
| B8 | 210 | 4092.7 | 12000.4 | 3344.6 | 1.224× | 3.588× | -2655.6 | 24.78 / 88.23 / 17.54 | 1682.0 / 2985.6 / 1586.0 |
| B9 | 102 | 4084.8 | 10782.9 | 4610.0 | 0.886× | 2.339× | -781.5 | 24.05 / 79.54 / 30.03 | 1735.3 / 3021.1 / 762.2 |
| B10 | 120 | 5862.7 | 11985.6 | 3408.3 | 1.720× | 3.517× | -2584.5 | 41.64 / 86.34 / 20.06 | 873.8 / 3802.6 / 1090.0 |
| B11 | 201 | 3508.7 | 9325.2 | 2751.2 | 1.275× | 3.390× | -1911.4 | 23.71 / 69.62 / 18.21 | 632.2 / 3289.0 / 573.3 |
| B12 | 012 | 7120.7 | 7323.2 | 3578.6 | 1.990× | 2.046× | -83.0 | 44.39 / 55.21 / 20.70 | 2291.1 / 3452.4 / 1883.4 |

[Forward](main-lend48-a.csv) · [Reverse](main-lend48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [main-lend48-a-load](main-lend48-a-load.csv) | 5,463 | 5,573 | 60,476 | 59 | 432,407 | 427,707 | [Before](main-lend48-a-load-start.txt) · [After](main-lend48-a-load-end.txt) |
| [main-lend48-b-load](main-lend48-b-load.csv) | 2,931 | 3,134 | 29,808 | 45 | 357,270 | 353,001 | [Before](main-lend48-b-load-start.txt) · [After](main-lend48-b-load-end.txt) |
