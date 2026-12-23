# channel-fresh, v47 and DuckDB on matched sequences of 18 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

The session launches on the first query of each pass and shuts down on the last. Both costs and the request and response transfers are timed. The session releases its query mappings before each reply. The v47 control runs in a separate process for every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 2.203× | 4687.9 | 8540.8 | 1.822× | +417.5 | 1.852× | 4/12 | +393.4 |
| A | All | channel-fresh | 2.499× | 4765.8 | 8540.8 | 1.792× | +495.5 | 1.734× | 5/12 | +641.9 |
| A | Core | v47 | 2.332× | 2878.2 | 5407.9 | 1.879× | +174.3 | 1.809× | 3/12 | +380.0 |
| A | Core | channel-fresh | 2.893× | 2598.3 | 5407.9 | 2.081× | -105.7 | 2.048× | 7/12 | -67.7 |
| A | Added | v47 | 1.806× | 1809.7 | 3132.9 | 1.731× | +243.3 | 1.980× | 6/12 | +20.1 |
| A | Added | channel-fresh | 1.497× | 2167.6 | 3132.9 | 1.445× | +601.1 | 1.614× | 3/12 | +375.6 |
| B | All | v47 | 2.467× | 4191.1 | 9159.6 | 2.185× | -388.7 | 2.216× | 6/12 | -529.9 |
| B | All | channel-fresh | 2.813× | 3664.7 | 9159.6 | 2.499× | -915.1 | 2.573× | 9/12 | -1187.8 |
| B | Core | v47 | 2.670× | 2567.0 | 5681.4 | 2.213× | -273.7 | 2.227× | 7/12 | -335.6 |
| B | Core | channel-fresh | 2.959× | 2089.8 | 5681.4 | 2.719× | -750.9 | 2.650× | 8/12 | -664.5 |
| B | Added | v47 | 1.869× | 1624.1 | 3478.2 | 2.142× | -115.0 | 2.194× | 6/12 | -239.8 |
| B | Added | channel-fresh | 2.356× | 1574.9 | 3478.2 | 2.209× | -164.2 | 2.309× | 9/12 | -235.0 |
| Both | All | v47 | 2.365× | 4385.8 | 8835.2 | 2.015× | -31.8 | 1.955× | 10/24 | +112.1 |
| Both | All | channel-fresh | 2.659× | 4121.5 | 8835.2 | 2.144× | -296.2 | 2.076× | 14/24 | -171.1 |
| Both | Core | v47 | 2.555× | 2643.6 | 5547.6 | 2.098× | -130.2 | 1.928× | 10/24 | +101.5 |
| Both | Core | channel-fresh | 2.911× | 2375.1 | 5547.6 | 2.336× | -398.8 | 2.170× | 15/24 | -177.6 |
| Both | Added | v47 | 1.807× | 1742.1 | 3287.6 | 1.887× | +98.3 | 2.016× | 12/24 | -13.5 |
| Both | Added | channel-fresh | 1.937× | 1746.4 | 3287.6 | 1.882× | +102.6 | 2.014× | 12/24 | -30.0 |

## Paired change from v47

channel-fresh won 15 of 24 passes, with a median ratio of 1.149× and a paired time saving of +490.4 ms. 7 passes crossed 2× in the favorable direction and 3 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 60.78 | 95.94 | 51.31 | 0.787× | 0.911× | 0.799× | 2.501× | 11/24 | +3.34 |
| Hits regions | 9.80 | 16.33 | 7.37 | 1.167× | 0.989× | 1.007× | 2.241× | 12/24 | -0.80 |
| SF10 lineitem | 135.22 | 240.35 | 143.89 | 1.045× | 1.190× | 1.074× | 1.876× | 16/24 | +23.72 |
| Q2 count | 6.98 | 54.55 | 5.68 | 1.256× | 1.116× | 1.116× | 9.326× | 14/24 | -21.59 |
| Q8 grouped count | 6.00 | 53.34 | 4.43 | 1.221× | 1.278× | 1.262× | 10.444× | 14/24 | -22.24 |
| URL nonempty | 54.33 | 120.17 | 34.34 | 1.392× | 1.246× | 1.319× | 3.103× | 17/24 | -25.75 |
| Title nonempty | 119.55 | 153.10 | 78.87 | 1.217× | 1.598× | 1.397× | 1.898× | 18/24 | +2.32 |
| Model nonempty | 1.99 | 6.51 | 1.73 | 1.175× | 1.023× | 1.149× | 3.852× | 15/24 | -1.53 |
| Q37 URL ranking | 37.94 | 84.37 | 38.30 | 1.121× | 1.058× | 1.074× | 2.358× | 15/24 | -3.88 |
| Q38 Title ranking | 18.07 | 50.74 | 17.42 | 1.074× | 0.904× | 0.957× | 2.778× | 11/24 | -7.95 |
| Q5 distinct users | 196.96 | 446.00 | 180.77 | 1.702× | 0.951× | 1.085× | 2.460× | 13/24 | -42.23 |
| Q6 distinct phrases | 395.82 | 528.91 | 346.04 | 1.684× | 0.934× | 1.112× | 1.693× | 13/24 | +81.59 |
| Q13 phrase ranking | 427.95 | 775.88 | 361.19 | 0.987× | 1.277× | 1.092× | 1.864× | 15/24 | -26.75 |
| Q21 URL contains | 1172.26 | 2921.48 | 1103.73 | 1.071× | 1.149× | 1.099× | 2.657× | 13/24 | -357.01 |
| Q9 distinct users by region | 414.36 | 727.46 | 342.62 | 1.221× | 0.974× | 1.015× | 1.928× | 13/24 | -21.10 |
| Q11 distinct users by model | 84.34 | 170.50 | 93.97 | 0.815× | 1.026× | 0.893× | 1.912× | 11/24 | +8.72 |
| Q14 distinct users by phrase | 672.82 | 1420.69 | 679.20 | 0.723× | 1.171× | 0.868× | 2.078× | 11/24 | -31.14 |
| Q15 engine and phrase ranking | 570.61 | 968.92 | 630.61 | 1.132× | 0.984× | 1.002× | 1.838× | 12/24 | +146.14 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 4924.2 | 7580.2 | 8189.1 | 0.601× | 0.926× | +4399.0 | 29.50 / 56.11 / 44.18 | 2418.7 / 3165.4 / 2897.0 |
| A2 | 201 | 8476.7 | 7714.0 | 4585.6 | 1.849× | 1.682× | +728.6 | 47.77 / 56.85 / 27.35 | 2541.5 / 3912.2 / 3038.2 |
| A3 | 012 | 4126.7 | 9077.4 | 5716.3 | 0.722× | 1.588× | +1177.6 | 26.63 / 68.77 / 33.81 | 2045.9 / 3419.9 / 2237.8 |
| A4 | 021 | 3859.6 | 9391.1 | 5659.0 | 0.682× | 1.660× | +963.4 | 24.60 / 69.69 / 35.00 | 1952.6 / 2778.7 / 3312.5 |
| A5 | 210 | 4192.4 | 8254.7 | 4705.1 | 0.891× | 1.754× | +577.8 | 26.66 / 61.40 / 26.77 | 1880.5 / 2943.0 / 2506.9 |
| A6 | 102 | 4752.9 | 7413.0 | 6925.2 | 0.686× | 1.070× | +3218.7 | 28.60 / 54.75 / 37.96 | 1728.8 / 4035.0 / 2034.6 |
| A7 | 120 | 5085.7 | 8405.5 | 4098.8 | 1.241× | 2.051× | -104.0 | 28.66 / 62.65 / 23.12 | 2487.8 / 2537.8 / 2273.5 |
| A8 | 201 | 10164.2 | 8451.1 | 4931.6 | 2.061× | 1.714× | +706.0 | 67.13 / 63.10 / 28.41 | 2463.9 / 3654.8 / 2668.1 |
| A9 | 012 | 3755.3 | 11733.3 | 5181.9 | 0.725× | 2.264× | -684.7 | 22.73 / 87.00 / 29.89 | 1775.7 / 4272.5 / 2361.0 |
| A10 | 021 | 9474.3 | 20601.9 | 7470.7 | 1.268× | 2.758× | -2830.3 | 61.40 / 153.91 / 48.96 | 2241.6 / 3987.1 / 1954.6 |
| A11 | 210 | 5455.3 | 9467.1 | 4391.6 | 1.242× | 2.156× | -342.0 | 34.35 / 69.92 / 27.20 | 2044.1 / 3320.2 / 1736.7 |
| A12 | 102 | 7224.4 | 14367.0 | 3389.2 | 2.132× | 4.239× | -3794.3 | 46.61 / 108.21 / 20.89 | 1555.4 / 2896.2 / 2328.8 |
| B1 | 021 | 4694.4 | 12131.2 | 3768.1 | 1.246× | 3.219× | -2297.5 | 26.45 / 91.09 / 23.33 | 2033.8 / 3382.3 / 1341.4 |
| B2 | 210 | 8226.1 | 12293.0 | 6622.2 | 1.242× | 1.856× | +475.7 | 54.77 / 92.32 / 42.44 | 1253.6 / 3829.0 / 1700.5 |
| B3 | 102 | 3768.4 | 10544.5 | 3264.5 | 1.154× | 3.230× | -2007.8 | 25.79 / 77.32 / 20.78 | 844.9 / 2721.7 / 802.4 |
| B4 | 120 | 5068.9 | 9819.3 | 4671.5 | 1.085× | 2.102× | -238.1 | 33.23 / 73.21 / 30.99 | 1292.0 / 3221.8 / 978.1 |
| B5 | 201 | 3791.3 | 6757.1 | 3314.4 | 1.144× | 2.039× | -64.2 | 22.78 / 50.25 / 20.47 | 1402.0 / 2826.8 / 1798.1 |
| B6 | 012 | 6456.9 | 10478.9 | 3683.6 | 1.753× | 2.845× | -1555.9 | 42.49 / 77.71 / 23.76 | 1853.5 / 3381.5 / 2011.7 |
| B7 | 021 | 3728.6 | 11100.0 | 5855.6 | 0.637× | 1.896× | +305.6 | 23.81 / 83.49 / 38.12 | 1343.4 / 3560.9 / 1206.6 |
| B8 | 210 | 6497.7 | 6460.3 | 6168.1 | 1.053× | 1.047× | +2938.0 | 39.84 / 48.03 / 41.76 | 1744.9 / 4172.7 / 814.1 |
| B9 | 102 | 4957.3 | 12352.6 | 3144.7 | 1.576× | 3.928× | -3031.6 | 32.25 / 91.52 / 20.22 | 1046.0 / 4139.5 / 685.3 |
| B10 | 120 | 6238.4 | 12108.5 | 3960.3 | 1.575× | 3.057× | -2093.9 | 43.53 / 84.65 / 26.43 | 1022.2 / 3398.4 / 1715.5 |
| B11 | 201 | 2784.1 | 13374.0 | 3983.9 | 0.699× | 3.357× | -2703.1 | 19.29 / 99.91 / 26.36 | 1270.2 / 4232.1 / 1360.0 |
| B12 | 012 | 4053.8 | 12490.8 | 5425.8 | 0.747× | 2.302× | -819.6 | 23.53 / 93.21 / 33.92 | 1351.3 / 3704.8 / 1544.5 |

[Forward](freshlists47-a.csv) · [Reverse](freshlists47-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [freshlists47-a-load](freshlists47-a-load.csv) | 549 | 477 | 43,473 | 55 | 391,655 | 390,107 | [Before](freshlists47-a-load-start.txt) · [After](freshlists47-a-load-end.txt) |
| [freshlists47-b-load](freshlists47-b-load.csv) | 941 | 1,054 | 37,260 | 52 | 375,225 | 369,570 | [Before](freshlists47-b-load-start.txt) · [After](freshlists47-b-load-end.txt) |
