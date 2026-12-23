# direct-index-next, v47 and DuckDB on matched sequences of 18 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 2.460× | 4174.4 | 8544.2 | 2.047× | -97.7 | 2.056× | 7/12 | -132.0 |
| A | All | direct-index-next | 2.471× | 3951.2 | 8544.2 | 2.162× | -320.9 | 2.388× | 9/12 | -906.4 |
| A | Core | v47 | 2.607× | 2560.4 | 5002.8 | 1.954× | +59.0 | 2.159× | 7/12 | -231.5 |
| A | Core | direct-index-next | 2.618× | 2471.5 | 5002.8 | 2.024× | -29.9 | 1.856× | 5/12 | +240.2 |
| A | Added | v47 | 2.008× | 1614.0 | 3541.4 | 2.194× | -156.7 | 2.082× | 7/12 | -70.2 |
| A | Added | direct-index-next | 2.018× | 1479.7 | 3541.4 | 2.393× | -291.0 | 2.411× | 7/12 | -283.4 |
| B | All | v47 | 2.694× | 4757.5 | 8220.1 | 1.728× | +647.5 | 1.613× | 3/12 | +1266.8 |
| B | All | direct-index-next | 3.179× | 3354.0 | 8220.1 | 2.451× | -756.0 | 2.548× | 8/12 | -1150.2 |
| B | Core | v47 | 3.073× | 2556.3 | 4783.7 | 1.871× | +164.5 | 1.867× | 5/12 | +219.0 |
| B | Core | direct-index-next | 3.433× | 2056.1 | 4783.7 | 2.327× | -335.8 | 2.742× | 8/12 | -959.6 |
| B | Added | v47 | 1.699× | 2201.2 | 3436.4 | 1.561× | +483.0 | 1.472× | 5/12 | +707.7 |
| B | Added | direct-index-next | 2.430× | 1297.9 | 3436.4 | 2.648× | -420.2 | 2.417× | 9/12 | -281.4 |
| Both | All | v47 | 2.568× | 4330.7 | 8243.4 | 1.903× | +209.0 | 1.747× | 10/24 | +624.2 |
| Both | All | direct-index-next | 2.735× | 3583.5 | 8243.4 | 2.300× | -538.2 | 2.391× | 17/24 | -945.8 |
| Both | Core | v47 | 2.810× | 2521.1 | 4863.1 | 1.929× | +89.5 | 1.961× | 12/24 | +73.2 |
| Both | Core | direct-index-next | 2.910× | 2222.8 | 4863.1 | 2.188× | -208.7 | 2.054× | 13/24 | -55.4 |
| Both | Added | v47 | 1.874× | 1809.7 | 3380.3 | 1.868× | +119.5 | 1.906× | 12/24 | +128.4 |
| Both | Added | direct-index-next | 2.202× | 1360.6 | 3380.3 | 2.484× | -329.5 | 2.417× | 16/24 | -281.4 |

## Paired change from v47

direct-index-next won 19 of 24 passes, with a median ratio of 1.214× and a paired time saving of +790.6 ms. 10 passes crossed 2× in the favorable direction and 3 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 49.64 | 106.30 | 43.62 | 0.968× | 1.090× | 1.077× | 2.537× | 14/24 | -9.53 |
| Hits regions | 9.41 | 19.31 | 10.02 | 0.873× | 1.100× | 1.035× | 2.034× | 13/24 | +0.37 |
| SF10 lineitem | 131.77 | 267.81 | 125.64 | 1.051× | 1.106× | 1.099× | 2.346× | 13/24 | -8.27 |
| Q2 count | 6.66 | 57.45 | 6.14 | 0.931× | 1.024× | 0.965× | 7.559× | 11/24 | -22.58 |
| Q8 grouped count | 4.53 | 58.23 | 4.07 | 0.837× | 1.120× | 1.007× | 13.417× | 13/24 | -25.04 |
| URL nonempty | 41.36 | 118.12 | 39.53 | 0.957× | 0.772× | 0.918× | 3.298× | 10/24 | -19.53 |
| Title nonempty | 90.12 | 164.29 | 126.13 | 0.898× | 0.896× | 0.896× | 1.474× | 11/24 | +43.99 |
| Model nonempty | 1.95 | 7.28 | 1.85 | 1.245× | 1.249× | 1.249× | 3.916× | 15/24 | -1.79 |
| Q37 URL ranking | 39.40 | 91.71 | 37.01 | 1.095× | 1.167× | 1.137× | 2.244× | 15/24 | -8.85 |
| Q38 Title ranking | 17.79 | 47.74 | 18.66 | 0.991× | 1.054× | 1.023× | 2.620× | 13/24 | -5.21 |
| Q5 distinct users | 188.13 | 501.23 | 166.10 | 1.067× | 1.250× | 1.101× | 3.354× | 15/24 | -84.51 |
| Q6 distinct phrases | 330.35 | 539.02 | 301.05 | 1.162× | 1.102× | 1.102× | 1.582× | 12/24 | +31.54 |
| Q13 phrase ranking | 454.29 | 588.79 | 338.57 | 1.145× | 1.553× | 1.262× | 1.600× | 17/24 | +44.17 |
| Q21 URL contains | 1155.67 | 2295.86 | 1004.45 | 1.175× | 1.492× | 1.278× | 2.677× | 19/24 | -143.48 |
| Q9 distinct users by region | 465.03 | 564.41 | 301.52 | 1.469× | 1.375× | 1.409× | 1.810× | 20/24 | +19.32 |
| Q11 distinct users by model | 89.04 | 176.56 | 68.04 | 1.104× | 1.624× | 1.243× | 2.380× | 18/24 | -20.25 |
| Q14 distinct users by phrase | 703.12 | 1551.35 | 494.02 | 0.908× | 1.883× | 1.304× | 2.701× | 18/24 | -281.66 |
| Q15 engine and phrase ranking | 552.45 | 1087.92 | 497.04 | 1.081× | 1.648× | 1.204× | 2.021× | 15/24 | -46.92 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 4666.5 | 13573.3 | 4619.9 | 1.010× | 2.938× | -2166.7 | 29.56 / 98.38 / 28.78 | 1468.9 / 3952.3 / 2267.3 |
| A2 | 201 | 4030.4 | 6595.0 | 3235.6 | 1.246× | 2.038× | -61.9 | 26.52 / 47.86 / 20.04 | 1537.6 / 3372.2 / 1745.9 |
| A3 | 012 | 4461.3 | 5948.1 | 3919.9 | 1.138× | 1.517× | +945.8 | 27.54 / 44.85 / 22.10 | 1761.4 / 3542.6 / 2266.7 |
| A4 | 021 | 4064.5 | 10168.5 | 3598.4 | 1.130× | 2.826× | -1485.9 | 24.13 / 76.78 / 24.60 | 2783.2 / 3489.2 / 1593.2 |
| A5 | 210 | 3832.6 | 8883.5 | 3469.1 | 1.105× | 2.561× | -972.7 | 23.32 / 67.15 / 20.53 | 2389.5 / 3170.0 / 2975.6 |
| A6 | 102 | 4990.6 | 10986.1 | 4090.7 | 1.220× | 2.686× | -1402.4 | 30.39 / 82.26 / 25.43 | 2259.4 / 2962.6 / 1925.6 |
| A7 | 120 | 11377.7 | 8710.4 | 4262.7 | 2.669× | 2.043× | -92.5 | 75.11 / 64.70 / 21.63 | 2392.6 / 3425.5 / 2352.9 |
| A8 | 201 | 4990.8 | 8569.8 | 9410.5 | 0.530× | 0.911× | +5125.6 | 29.02 / 62.75 / 59.99 | 2424.3 / 3408.2 / 2550.9 |
| A9 | 012 | 3736.9 | 15080.1 | 6213.6 | 0.601× | 2.427× | -1326.5 | 23.59 / 110.88 / 35.94 | 1637.6 / 3337.1 / 2158.2 |
| A10 | 021 | 7270.5 | 11233.0 | 4442.2 | 1.637× | 2.529× | -1174.3 | 42.87 / 79.81 / 24.72 | 2359.9 / 2929.9 / 3066.9 |
| A11 | 210 | 4018.9 | 8275.1 | 4329.4 | 0.928× | 1.911× | +191.8 | 23.22 / 62.46 / 28.47 | 2234.9 / 2764.1 / 2186.2 |
| A12 | 102 | 5510.2 | 11311.2 | 4815.6 | 1.144× | 2.349× | -840.0 | 33.48 / 84.98 / 26.80 | 2071.1 / 3179.5 / 3187.8 |
| B1 | 021 | 4878.4 | 8671.9 | 2954.5 | 1.651× | 2.935× | -1381.5 | 27.06 / 62.17 / 17.48 | 1337.9 / 3156.7 / 824.5 |
| B2 | 210 | 5447.7 | 7644.5 | 5065.3 | 1.076× | 1.509× | +1243.1 | 34.18 / 55.30 / 29.32 | 1367.1 / 2958.3 / 1391.2 |
| B3 | 102 | 5732.8 | 7999.1 | 3794.4 | 1.511× | 2.108× | -205.2 | 35.00 / 59.10 / 22.67 | 1818.8 / 3789.0 / 1492.6 |
| B4 | 120 | 4560.9 | 12277.7 | 3774.4 | 1.208× | 3.253× | -2364.4 | 29.98 / 88.46 / 23.42 | 689.4 / 4133.2 / 1297.4 |
| B5 | 201 | 3479.5 | 8277.4 | 4658.9 | 0.747× | 1.777× | +520.3 | 24.14 / 62.01 / 32.28 | 888.8 / 3002.9 / 582.6 |
| B6 | 012 | 7353.7 | 10871.4 | 3964.0 | 1.855× | 2.743× | -1471.7 | 49.50 / 77.77 / 23.96 | 1189.7 / 3563.8 / 1502.1 |
| B7 | 021 | 7657.6 | 6762.9 | 3413.1 | 2.244× | 1.981× | +31.6 | 51.37 / 48.85 / 21.34 | 1020.8 / 2855.9 / 1159.9 |
| B8 | 210 | 8340.0 | 11000.4 | 2969.4 | 2.809× | 3.705× | -2530.8 | 58.01 / 79.00 / 17.93 | 910.0 / 2993.2 / 1376.3 |
| B9 | 102 | 6038.9 | 11843.1 | 2943.5 | 2.052× | 4.023× | -2978.0 | 37.15 / 89.47 / 18.59 | 1482.5 / 2711.9 / 979.1 |
| B10 | 120 | 2967.3 | 10705.2 | 5448.2 | 0.545× | 1.965× | +95.6 | 20.44 / 79.81 / 37.51 | 686.6 / 3869.0 / 1343.9 |
| B11 | 201 | 5465.1 | 9114.1 | 2581.5 | 2.117× | 3.531× | -1975.6 | 34.33 / 65.41 / 16.62 | 958.0 / 2793.5 / 631.6 |
| B12 | 012 | 7838.4 | 12208.3 | 5185.2 | 1.512× | 2.354× | -919.0 | 53.44 / 89.34 / 36.25 | 1415.1 / 3619.6 / 791.2 |

[Forward](prefetchlists48-a.csv) · [Reverse](prefetchlists48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [prefetchlists48-a-load](prefetchlists48-a-load.csv) | 306 | 234 | 43,190 | 49 | 347,629 | 344,524 | [Before](prefetchlists48-a-load-start.txt) · [After](prefetchlists48-a-load-end.txt) |
| [prefetchlists48-b-load](prefetchlists48-b-load.csv) | 144 | 250 | 30,425 | 53 | 347,782 | 346,032 | [Before](prefetchlists48-b-load-start.txt) · [After](prefetchlists48-b-load-end.txt) |
