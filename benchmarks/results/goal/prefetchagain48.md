# direct-index-next, v47 and DuckDB on matched sequences of 18 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 2.329× | 4573.1 | 8830.6 | 1.931× | +157.8 | 2.055× | 7/12 | -126.4 |
| A | All | direct-index-next | 2.420× | 4062.1 | 8830.6 | 2.174× | -353.2 | 2.006× | 6/12 | -27.3 |
| A | Core | v47 | 2.387× | 3001.2 | 5088.0 | 1.695× | +457.3 | 1.931× | 5/12 | +114.2 |
| A | Core | direct-index-next | 2.499× | 2499.9 | 5088.0 | 2.035× | -44.1 | 2.186× | 7/12 | -208.4 |
| A | Added | v47 | 2.137× | 1571.9 | 3742.7 | 2.381× | -299.5 | 2.285× | 7/12 | -258.5 |
| A | Added | direct-index-next | 2.163× | 1562.3 | 3742.7 | 2.396× | -309.0 | 1.952× | 5/12 | +33.6 |
| B | All | v47 | 2.945× | 4610.8 | 11005.7 | 2.387× | -892.0 | 1.985× | 5/12 | +45.4 |
| B | All | direct-index-next | 2.974× | 4248.3 | 11005.7 | 2.591× | -1254.5 | 2.351× | 9/12 | -684.3 |
| B | Core | v47 | 3.350× | 2430.5 | 6939.0 | 2.855× | -1039.0 | 2.708× | 9/12 | -991.4 |
| B | Core | direct-index-next | 3.183× | 2649.8 | 6939.0 | 2.619× | -819.7 | 2.394× | 8/12 | -505.5 |
| B | Added | v47 | 1.875× | 2180.3 | 4066.7 | 1.865× | +146.9 | 1.917× | 6/12 | +67.9 |
| B | Added | direct-index-next | 2.343× | 1598.5 | 4066.7 | 2.544× | -434.8 | 2.601× | 7/12 | -313.4 |
| Both | All | v47 | 2.633× | 4477.2 | 9110.0 | 2.035× | -77.8 | 1.999× | 12/24 | +6.2 |
| Both | All | direct-index-next | 2.701× | 3965.1 | 9110.0 | 2.298× | -589.9 | 2.161× | 15/24 | -461.4 |
| Both | Core | v47 | 2.859× | 2692.0 | 5351.8 | 1.988× | +16.1 | 2.171× | 14/24 | -209.3 |
| Both | Core | direct-index-next | 2.840× | 2491.6 | 5351.8 | 2.148× | -184.3 | 2.245× | 15/24 | -324.7 |
| Both | Added | v47 | 1.972× | 1785.2 | 3758.2 | 2.105× | -93.9 | 2.276× | 13/24 | -258.5 |
| Both | Added | direct-index-next | 2.266× | 1473.5 | 3758.2 | 2.551× | -405.6 | 2.062× | 12/24 | -34.5 |

## Paired change from v47

direct-index-next won 16 of 24 passes, with a median ratio of 1.101× and a paired time saving of +404.0 ms. 6 passes crossed 2× in the favorable direction and 3 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 65.40 | 101.50 | 62.42 | 1.105× | 0.939× | 1.016× | 1.844× | 12/24 | +11.67 |
| Hits regions | 10.24 | 17.45 | 10.63 | 1.173× | 1.040× | 1.112× | 1.950× | 14/24 | +1.90 |
| SF10 lineitem | 182.62 | 329.40 | 164.08 | 1.255× | 0.924× | 1.206× | 1.891× | 14/24 | -0.62 |
| Q2 count | 8.02 | 61.96 | 6.67 | 1.097× | 0.898× | 0.989× | 9.733× | 12/24 | -24.31 |
| Q8 grouped count | 5.05 | 65.26 | 4.95 | 1.289× | 0.960× | 1.131× | 11.296× | 13/24 | -27.68 |
| URL nonempty | 53.20 | 157.40 | 45.66 | 1.148× | 1.168× | 1.148× | 3.214× | 15/24 | -33.04 |
| Title nonempty | 101.10 | 197.12 | 100.82 | 1.244× | 1.267× | 1.244× | 2.096× | 14/24 | +2.26 |
| Model nonempty | 1.90 | 7.28 | 1.83 | 0.916× | 1.170× | 1.001× | 3.652× | 12/24 | -1.81 |
| Q37 URL ranking | 42.25 | 92.60 | 37.42 | 1.221× | 1.084× | 1.129× | 2.271× | 15/24 | -8.88 |
| Q38 Title ranking | 20.34 | 50.45 | 17.28 | 1.118× | 1.141× | 1.141× | 2.880× | 14/24 | -7.95 |
| Q5 distinct users | 190.63 | 470.90 | 209.00 | 1.152× | 0.677× | 0.915× | 2.452× | 11/24 | -26.45 |
| Q6 distinct phrases | 350.89 | 573.46 | 396.66 | 0.948× | 0.865× | 0.933× | 1.484× | 10/24 | +109.93 |
| Q13 phrase ranking | 363.45 | 739.00 | 348.33 | 1.216× | 0.906× | 1.089× | 2.061× | 15/24 | -21.17 |
| Q21 URL contains | 1296.89 | 2488.05 | 1085.90 | 1.359× | 1.008× | 1.157× | 2.467× | 13/24 | -158.13 |
| Q9 distinct users by region | 443.88 | 604.18 | 324.28 | 0.966× | 1.422× | 1.162× | 1.954× | 13/24 | +22.19 |
| Q11 distinct users by model | 91.54 | 220.66 | 78.08 | 0.969× | 1.380× | 1.005× | 2.641× | 12/24 | -32.25 |
| Q14 distinct users by phrase | 689.21 | 1814.73 | 525.87 | 1.001× | 1.526× | 1.172× | 3.114× | 15/24 | -381.50 |
| Q15 engine and phrase ranking | 560.56 | 1118.62 | 545.24 | 0.923× | 1.299× | 0.949× | 1.641× | 10/24 | -14.07 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 5504.9 | 11053.0 | 9384.3 | 0.587× | 1.178× | +3857.8 | 32.05 / 80.63 / 55.89 | 1651.7 / 3588.4 / 2448.9 |
| A2 | 201 | 3653.3 | 11646.3 | 5715.9 | 0.639× | 2.038× | -107.2 | 21.98 / 83.50 / 33.38 | 1519.7 / 4264.2 / 2928.1 |
| A3 | 012 | 4292.6 | 13835.5 | 5889.7 | 0.729× | 2.349× | -1028.0 | 25.42 / 102.58 / 37.37 | 2133.3 / 4052.1 / 2090.1 |
| A4 | 021 | 5548.4 | 8803.6 | 5544.3 | 1.001× | 1.588× | +1142.5 | 33.67 / 65.45 / 33.54 | 2394.4 / 3679.2 / 1925.5 |
| A5 | 210 | 3700.4 | 7863.4 | 3270.9 | 1.131× | 2.404× | -660.8 | 23.02 / 58.76 / 18.72 | 1805.7 / 3882.4 / 2237.0 |
| A6 | 102 | 8137.2 | 10791.5 | 6371.8 | 1.277× | 1.694× | +976.0 | 54.06 / 80.01 / 36.01 | 1638.6 / 4237.5 / 2652.7 |
| A7 | 120 | 5151.8 | 10825.8 | 4008.1 | 1.285× | 2.701× | -1404.8 | 30.18 / 79.48 / 23.63 | 2097.9 / 2911.9 / 2369.1 |
| A8 | 201 | 5060.3 | 13879.8 | 3876.8 | 1.305× | 3.580× | -3063.1 | 26.96 / 102.51 / 22.16 | 2279.2 / 3509.9 / 2916.4 |
| A9 | 012 | 5071.6 | 8197.6 | 4151.4 | 1.222× | 1.975× | +52.6 | 28.91 / 59.52 / 26.10 | 2055.2 / 4019.8 / 2396.1 |
| A10 | 021 | 6163.6 | 6485.2 | 3895.1 | 1.582× | 1.665× | +652.4 | 30.86 / 46.57 / 22.09 | 2926.0 / 2550.6 / 3150.8 |
| A11 | 210 | 7738.2 | 7847.8 | 2998.1 | 2.581× | 2.618× | -925.7 | 51.55 / 54.38 / 18.65 | 2068.9 / 2952.6 / 1866.9 |
| A12 | 102 | 3994.9 | 9297.4 | 5230.5 | 0.764× | 1.778× | +581.8 | 22.53 / 69.54 / 27.24 | 2154.0 / 2724.1 / 2749.7 |
| B1 | 021 | 6181.5 | 7647.0 | 3935.0 | 1.571× | 1.943× | +111.5 | 42.88 / 55.24 / 24.88 | 813.2 / 3395.7 / 867.5 |
| B2 | 210 | 3340.4 | 8888.7 | 4102.7 | 0.814× | 2.167× | -341.6 | 19.72 / 64.03 / 21.65 | 1138.4 / 3477.8 / 1345.7 |
| B3 | 102 | 5568.0 | 6874.8 | 2649.9 | 2.101× | 2.594× | -787.5 | 39.04 / 50.10 / 16.20 | 564.1 / 2270.2 / 615.3 |
| B4 | 120 | 5690.0 | 11266.0 | 5311.5 | 1.071× | 2.121× | -321.6 | 40.66 / 83.05 / 36.30 | 382.3 / 2939.1 / 689.4 |
| B5 | 201 | 3964.3 | 13854.7 | 5462.7 | 0.726× | 2.536× | -1464.6 | 26.64 / 103.04 / 39.47 | 430.6 / 2955.2 / 430.6 |
| B6 | 012 | 7431.2 | 14794.7 | 5354.8 | 1.388× | 2.763× | -2042.5 | 46.57 / 106.81 / 32.75 | 1235.6 / 4357.5 / 1101.7 |
| B7 | 021 | 4893.3 | 15106.0 | 9200.0 | 0.532× | 1.642× | +1647.0 | 31.57 / 113.51 / 63.75 | 994.3 / 2658.1 / 1086.3 |
| B8 | 210 | 5727.0 | 15189.5 | 5480.8 | 1.045× | 2.771× | -2114.0 | 39.78 / 112.71 / 37.32 | 1071.5 / 3295.5 / 1126.9 |
| B9 | 102 | 9864.8 | 19056.7 | 3327.7 | 2.964× | 5.727× | -6200.6 | 67.76 / 144.81 / 21.59 | 1209.7 / 3519.0 / 625.6 |
| B10 | 120 | 7431.3 | 11169.3 | 9177.3 | 0.810× | 1.217× | +3592.6 | 51.96 / 82.15 / 61.01 | 859.1 / 3312.9 / 1399.6 |
| B11 | 201 | 3703.5 | 14459.1 | 3521.6 | 1.052× | 4.106× | -3708.0 | 24.82 / 110.04 / 23.06 | 953.5 / 2474.9 / 638.0 |
| B12 | 012 | 12778.0 | 16161.2 | 7499.5 | 1.704× | 2.155× | -581.1 | 93.12 / 121.83 / 52.24 | 651.9 / 2619.1 / 1037.6 |

[Forward](prefetchagain48-a.csv) · [Reverse](prefetchagain48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [prefetchagain48-a-load](prefetchagain48-a-load.csv) | 439 | 485 | 53,060 | 57 | 364,908 | 359,826 | [Before](prefetchagain48-a-load-start.txt) · [After](prefetchagain48-a-load-end.txt) |
| [prefetchagain48-b-load](prefetchagain48-b-load.csv) | 1,412 | 1,751 | 25,873 | 52 | 458,723 | 456,749 | [Before](prefetchagain48-b-load-start.txt) · [After](prefetchagain48-b-load-end.txt) |
