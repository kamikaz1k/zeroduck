# control-copy, v47 and DuckDB on matched sequences of 18 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

The two ZeroLang executables are byte-identical. Their differences measure variation under this particular schedule.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 2.774× | 4703.9 | 9271.3 | 1.971× | +68.3 | 2.057× | 6/12 | +31.7 |
| A | All | control-copy | 3.169× | 4153.9 | 9271.3 | 2.232× | -481.7 | 2.243× | 7/12 | -556.3 |
| A | Core | v47 | 3.053× | 3055.0 | 5729.0 | 1.875× | +190.5 | 1.637× | 4/12 | +678.7 |
| A | Core | control-copy | 3.690× | 2232.2 | 5729.0 | 2.567× | -632.3 | 2.574× | 9/12 | -671.7 |
| A | Added | v47 | 1.984× | 1648.9 | 3542.2 | 2.148× | -122.2 | 2.124× | 8/12 | -108.0 |
| A | Added | control-copy | 1.859× | 1921.7 | 3542.2 | 1.843× | +150.6 | 1.645× | 5/12 | +343.3 |
| B | All | v47 | 2.423× | 3504.4 | 7049.9 | 2.012× | -20.5 | 1.815× | 5/12 | +405.0 |
| B | All | control-copy | 2.266× | 4163.1 | 7049.9 | 1.693× | +638.2 | 1.787× | 6/12 | +514.1 |
| B | Core | v47 | 2.552× | 2171.3 | 4047.2 | 1.864× | +147.7 | 1.797× | 4/12 | +252.4 |
| B | Core | control-copy | 2.378× | 2183.0 | 4047.2 | 1.854× | +159.4 | 2.003× | 6/12 | -1.4 |
| B | Added | v47 | 2.020× | 1333.1 | 3002.7 | 2.252× | -168.2 | 2.090× | 6/12 | -92.7 |
| B | Added | control-copy | 1.914× | 1980.1 | 3002.7 | 1.516× | +478.8 | 1.824× | 6/12 | +228.9 |
| Both | All | v47 | 2.581× | 4106.3 | 7973.1 | 1.942× | +119.7 | 1.888× | 11/24 | +376.5 |
| Both | All | control-copy | 2.692× | 3838.7 | 7973.1 | 2.077× | -147.8 | 2.075× | 13/24 | -123.5 |
| Both | Core | v47 | 2.758× | 2540.3 | 4873.6 | 1.919× | +103.5 | 1.751× | 8/24 | +327.4 |
| Both | Core | control-copy | 2.951× | 2200.9 | 4873.6 | 2.214× | -235.9 | 2.092× | 15/24 | -97.1 |
| Both | Added | v47 | 2.044× | 1566.0 | 3099.5 | 1.979× | +16.2 | 2.124× | 14/24 | -108.0 |
| Both | Added | control-copy | 1.952× | 1637.9 | 3099.5 | 1.892× | +88.1 | 1.645× | 11/24 | +343.3 |

## Paired change from v47

control-copy won 14 of 24 passes, with a median ratio of 1.068× and a paired time saving of +229.1 ms. 3 passes crossed 2× in the favorable direction and 1 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 39.54 | 103.74 | 44.49 | 0.796× | 1.293× | 0.966× | 2.474× | 10/24 | -7.38 |
| Hits regions | 9.39 | 20.10 | 8.64 | 0.954× | 1.107× | 1.014× | 2.637× | 12/24 | -1.41 |
| SF10 lineitem | 155.00 | 256.48 | 130.80 | 1.305× | 0.940× | 1.238× | 2.203× | 14/24 | +2.55 |
| Q2 count | 6.30 | 47.66 | 6.38 | 1.152× | 0.939× | 1.089× | 6.966× | 13/24 | -17.45 |
| Q8 grouped count | 4.39 | 63.11 | 5.65 | 1.052× | 0.744× | 0.900× | 12.076× | 11/24 | -25.90 |
| URL nonempty | 50.68 | 128.84 | 38.84 | 1.078× | 1.036× | 1.036× | 4.598× | 16/24 | -25.57 |
| Title nonempty | 94.79 | 164.57 | 82.29 | 1.203× | 0.899× | 1.120× | 1.823× | 13/24 | +0.01 |
| Model nonempty | 2.12 | 7.56 | 2.01 | 1.045× | 0.834× | 0.889× | 3.410× | 10/24 | -1.77 |
| Q37 URL ranking | 35.96 | 82.86 | 40.20 | 1.167× | 0.783× | 0.945× | 2.255× | 11/24 | -1.23 |
| Q38 Title ranking | 16.13 | 45.12 | 15.75 | 1.036× | 1.007× | 1.016× | 2.709× | 14/24 | -6.80 |
| Q5 distinct users | 178.17 | 469.12 | 174.35 | 1.152× | 1.027× | 1.114× | 2.803× | 14/24 | -60.20 |
| Q6 distinct phrases | 332.98 | 558.30 | 321.83 | 1.242× | 0.979× | 1.037× | 1.644× | 13/24 | +42.68 |
| Q13 phrase ranking | 414.98 | 634.96 | 356.56 | 1.330× | 1.198× | 1.238× | 1.686× | 14/24 | +39.09 |
| Q21 URL contains | 1199.88 | 2291.21 | 973.06 | 1.158× | 1.012× | 1.144× | 2.316× | 14/24 | -172.54 |
| Q9 distinct users by region | 428.58 | 580.60 | 380.75 | 0.846× | 0.979× | 0.954× | 1.678× | 9/24 | +90.45 |
| Q11 distinct users by model | 82.86 | 174.08 | 90.90 | 1.216× | 0.995× | 1.092× | 2.179× | 13/24 | +3.86 |
| Q14 distinct users by phrase | 624.61 | 1410.70 | 664.10 | 0.926× | 1.062× | 1.000× | 2.382× | 12/24 | -41.25 |
| Q15 engine and phrase ranking | 429.92 | 934.12 | 502.13 | 1.024× | 0.431× | 0.863× | 1.667× | 9/24 | +35.07 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 4893.9 | 11422.2 | 5153.0 | 0.950× | 2.217× | -558.1 | 29.00 / 85.38 / 32.13 | 2499.0 / 3606.9 / 2594.6 |
| A2 | 201 | 3678.8 | 13014.3 | 3157.8 | 1.165× | 4.121× | -3349.3 | 23.01 / 96.47 / 17.83 | 2903.0 / 3744.6 / 2641.9 |
| A3 | 012 | 7127.9 | 7673.2 | 3933.4 | 1.812× | 1.951× | +96.8 | 45.48 / 55.90 / 24.05 | 1888.0 / 3810.2 / 1612.8 |
| A4 | 021 | 7195.8 | 9890.1 | 3021.0 | 2.382× | 3.274× | -1924.0 | 46.92 / 70.34 / 18.56 | 2814.1 / 3504.0 / 2377.4 |
| A5 | 210 | 9474.6 | 6008.3 | 3527.9 | 2.686× | 1.703× | +523.8 | 64.09 / 44.47 / 21.04 | 2081.0 / 3124.3 / 1693.9 |
| A6 | 102 | 4024.3 | 9327.8 | 4109.4 | 0.979× | 2.270× | -554.5 | 22.85 / 69.91 / 24.49 | 2387.4 / 4045.4 / 2298.7 |
| A7 | 120 | 5317.6 | 8914.8 | 5466.8 | 0.973× | 1.631× | +1009.4 | 33.81 / 65.38 / 34.26 | 2621.4 / 4160.5 / 2679.9 |
| A8 | 201 | 4407.7 | 10996.2 | 3897.8 | 1.131× | 2.821× | -1600.3 | 27.75 / 82.10 / 24.40 | 2197.0 / 3497.1 / 2620.5 |
| A9 | 012 | 4825.3 | 11474.3 | 4493.6 | 1.074× | 2.553× | -1243.5 | 30.76 / 80.81 / 27.84 | 1598.8 / 3476.1 / 2228.9 |
| A10 | 021 | 6924.7 | 12443.2 | 6411.7 | 1.080× | 1.941× | +190.1 | 40.38 / 91.50 / 41.07 | 2712.2 / 3191.2 / 2283.6 |
| A11 | 210 | 6254.2 | 17101.6 | 5196.8 | 1.203× | 3.291× | -3353.9 | 39.22 / 127.86 / 30.01 | 1639.7 / 3450.4 / 2602.1 |
| A12 | 102 | 7503.9 | 10488.9 | 8465.3 | 0.886× | 1.239× | +3220.8 | 50.14 / 77.52 / 48.34 | 1847.9 / 3120.8 / 2583.1 |
| B1 | 021 | 3521.8 | 9806.9 | 7514.1 | 0.469× | 1.305× | +2610.7 | 19.34 / 70.57 / 46.49 | 1073.3 / 3721.1 / 1577.6 |
| B2 | 210 | 4356.9 | 7193.6 | 5083.4 | 0.857× | 1.415× | +1486.6 | 30.30 / 52.76 / 30.98 | 1093.7 / 3445.9 / 1870.1 |
| B3 | 102 | 4739.5 | 6808.8 | 8047.5 | 0.589× | 0.846× | +4643.1 | 27.59 / 50.07 / 54.73 | 2041.8 / 2109.3 / 1271.9 |
| B4 | 120 | 3810.3 | 8162.1 | 3588.5 | 1.062× | 2.274× | -492.5 | 22.67 / 59.51 / 22.96 | 1679.4 / 3256.5 / 1187.8 |
| B5 | 201 | 4566.8 | 9033.6 | 6717.5 | 0.680× | 1.345× | +2200.7 | 30.70 / 67.06 / 43.87 | 949.7 / 3570.5 / 1289.6 |
| B6 | 012 | 4448.9 | 6874.8 | 3233.1 | 1.376× | 2.126× | -204.3 | 27.90 / 51.15 / 18.22 | 1681.2 / 4085.0 / 1895.7 |
| B7 | 021 | 7043.3 | 7217.2 | 6816.2 | 1.033× | 1.059× | +3207.6 | 46.54 / 54.18 / 48.21 | 1291.3 / 2620.1 / 1266.3 |
| B8 | 210 | 3092.1 | 9241.7 | 2861.0 | 1.081× | 3.230× | -1759.8 | 19.11 / 68.02 / 17.16 | 1547.3 / 3501.9 / 1159.2 |
| B9 | 102 | 3497.6 | 7560.0 | 3737.4 | 0.936× | 2.023× | -42.6 | 20.03 / 54.32 / 24.34 | 1805.1 / 3889.6 / 1301.4 |
| B10 | 120 | 7424.0 | 7403.3 | 4772.4 | 1.556× | 1.551× | +1070.7 | 51.85 / 54.94 / 32.98 | 940.1 / 3062.4 / 1296.0 |
| B11 | 201 | 2755.1 | 6501.2 | 2955.9 | 0.932× | 2.199× | -294.7 | 18.35 / 48.46 / 19.97 | 871.3 / 3064.7 / 1311.4 |
| B12 | 012 | 7131.0 | 9017.7 | 3880.3 | 1.838× | 2.324× | -628.5 | 46.36 / 68.22 / 25.66 | 1534.8 / 2989.0 / 1500.1 |

[Forward](controllists47-a.csv) · [Reverse](controllists47-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [controllists47-a-load](controllists47-a-load.csv) | 751 | 586 | 51,788 | 62 | 401,000 | 398,108 | [Before](controllists47-a-load-start.txt) · [After](controllists47-a-load-end.txt) |
| [controllists47-b-load](controllists47-b-load.csv) | 684 | 1,004 | 30,805 | 55 | 285,846 | 283,887 | [Before](controllists47-b-load-start.txt) · [After](controllists47-b-load-end.txt) |
