# Switching queries and repeating them immediately · direct-index-next

Each engine runs all 18 analytical queries twice in a row per query, before changing engines. A and B reverse the order of the pairs. All six engine orders occur equally often after one warmup list per direction. ZeroLang launches a new command per call. DuckDB remains active for one direction. All 36 calls count toward the actual pass. First and Repeat below are subtotals of measured calls within that pass.

A repeated query may benefit from several effects, including cached input, CPU scheduling, allocator reuse and warm state in DuckDB. The comparison does not isolate any single effect. Raw outputs are checked against the same 18 reference results on each invocation. The diagnostic is separate from both the single-query trial and the original full passes.

| Order | Calls | Reader | Geometric | Reader ms | DuckDB ms | Summed | Gap ms | Median ratio | At 2× |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | First | v47 | 2.385× | 4242.14 | 8969.72 | 2.114× | -242.72 | 1.997× | 3/6 |
| A | First | direct-index-next | 2.316× | 4583.67 | 8969.72 | 1.957× | +98.81 | 2.212× | 3/6 |
| A | Repeat | v47 | 2.839× | 2841.50 | 7014.01 | 2.468× | -665.51 | 2.715× | 6/6 |
| A | Repeat | direct-index-next | 2.562× | 3325.64 | 7014.01 | 2.109× | -181.36 | 2.043× | 4/6 |
| A | All 36 | v47 | 2.575× | 7225.02 | 16869.61 | 2.335× | -1209.79 | 2.126× | 3/6 |
| A | All 36 | direct-index-next | 2.473× | 8240.99 | 16869.61 | 2.047× | -193.82 | 2.158× | 4/6 |
| B | First | v47 | 2.962× | 5399.22 | 8495.80 | 1.574× | +1151.32 | 1.873× | 3/6 |
| B | First | direct-index-next | 3.657× | 4325.86 | 8495.80 | 1.964× | +77.96 | 2.255× | 4/6 |
| B | Repeat | v47 | 3.296× | 3029.30 | 6653.31 | 2.196× | -297.36 | 2.549× | 4/6 |
| B | Repeat | direct-index-next | 3.493× | 2637.68 | 6653.31 | 2.522× | -688.97 | 2.696× | 4/6 |
| B | All 36 | v47 | 3.077× | 8449.77 | 14930.41 | 1.767× | +984.57 | 2.115× | 3/6 |
| B | All 36 | direct-index-next | 3.557× | 7160.79 | 14930.41 | 2.085× | -304.41 | 2.288× | 4/6 |
| Both | First | v47 | 2.465× | 4340.80 | 8280.44 | 1.908× | +200.58 | 1.873× | 6/12 |
| Both | First | direct-index-next | 2.645× | 4326.93 | 8280.44 | 1.914× | +186.71 | 2.255× | 7/12 |
| Both | Repeat | v47 | 2.983× | 2926.53 | 6414.47 | 2.192× | -280.70 | 2.576× | 10/12 |
| Both | Repeat | direct-index-next | 3.020× | 2845.47 | 6414.47 | 2.254× | -361.77 | 2.317× | 8/12 |
| Both | All 36 | v47 | 2.608× | 7436.53 | 15230.37 | 2.048× | -178.66 | 2.115× | 6/12 |
| Both | All 36 | direct-index-next | 2.801× | 7613.87 | 15230.37 | 2.000× | -1.31 | 2.203× | 8/12 |

Geometric averages the median paired speedups per query. The All 36 row combines both calls to each query before taking any medians. Gap is the sum of the reader medians less half the sum of the DuckDB medians, in ms. Median ratio and hits use each measured pass or subtotal.

## v47 differences by query

Times in ms, read volumes in MiB. First and Repeat are separate medians. Saved and the ratio are medians of within-pair differences and ratios. Reads and CPU include any concurrent guest activity.

| Query | First | Repeat | Saved | A | B | Ratio | Repeat faster | Reads first | Reads repeat | MiB first | MiB repeat | CPU first | CPU repeat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 60.45 | 17.88 | +40.81 | 3.390× | 2.934× | 3.390× | 12/12 | 8/12 | 0/12 | 45.25 | 0.00 | 148.19 | 127.93 |
| Hits regions | 16.65 | 7.07 | +8.39 | 2.359× | 1.210× | 1.869× | 12/12 | 9/12 | 0/12 | 3.02 | 0.00 | 45.35 | 43.59 |
| SF10 lineitem | 154.01 | 49.91 | +104.10 | 3.978× | 1.829× | 3.096× | 12/12 | 8/12 | 1/12 | 247.04 | 0.00 | 638.17 | 380.00 |
| Q2 count | 9.17 | 5.50 | +1.76 | 1.811× | 1.009× | 1.299× | 9/12 | 6/12 | 2/12 | 0.48 | 0.00 | 32.25 | 34.39 |
| Q8 grouped count | 5.08 | 4.26 | +0.33 | 1.067× | 1.434× | 1.089× | 10/12 | 5/12 | 0/12 | 0.00 | 0.00 | 27.43 | 26.06 |
| URL nonempty | 39.28 | 11.94 | +23.88 | 4.490× | 1.882× | 2.908× | 12/12 | 11/12 | 0/12 | 141.27 | 0.00 | 158.38 | 49.08 |
| Title nonempty | 94.94 | 44.53 | +55.25 | 2.370× | 2.080× | 2.370× | 12/12 | 10/12 | 0/12 | 249.77 | 0.00 | 462.13 | 249.09 |
| Model nonempty | 2.36 | 1.34 | +0.96 | 1.643× | 1.939× | 1.725× | 12/12 | 12/12 | 0/12 | 0.29 | 0.00 | 5.79 | 5.33 |
| Q37 URL ranking | 36.47 | 32.39 | +4.18 | 1.108× | 1.142× | 1.142× | 7/12 | 9/12 | 1/12 | 24.02 | 0.00 | 193.32 | 150.62 |
| Q38 Title ranking | 18.22 | 14.04 | +2.43 | 1.168× | 1.133× | 1.168× | 11/12 | 10/12 | 0/12 | 12.18 | 0.00 | 79.38 | 66.06 |
| Q5 distinct users | 173.18 | 138.75 | +37.96 | 1.447× | 1.207× | 1.328× | 11/12 | 4/12 | 2/12 | 0.00 | 0.00 | 1162.79 | 966.82 |
| Q6 distinct phrases | 317.78 | 288.82 | +30.96 | 1.105× | 1.146× | 1.105× | 9/12 | 2/12 | 3/12 | 0.00 | 0.00 | 2306.16 | 2094.99 |
| Q13 phrase ranking | 432.42 | 319.75 | +64.60 | 0.997× | 1.900× | 1.241× | 8/12 | 6/12 | 4/12 | 0.01 | 0.00 | 3138.90 | 2288.15 |
| Q21 URL contains | 1407.87 | 645.02 | +647.31 | 2.453× | 2.255× | 2.453× | 11/12 | 12/12 | 9/12 | 1071.93 | 28.06 | 7959.45 | 4848.43 |
| Q9 distinct users by region | 281.49 | 353.86 | +17.23 | 1.268× | 0.820× | 1.069× | 8/12 | 12/12 | 6/12 | 40.39 | 0.05 | 1789.64 | 2336.76 |
| Q11 distinct users by model | 74.30 | 58.79 | +9.77 | 1.026× | 1.340× | 1.137× | 11/12 | 12/12 | 1/12 | 0.50 | 0.00 | 456.47 | 415.07 |
| Q14 distinct users by phrase | 729.71 | 429.54 | +232.38 | 1.687× | 1.560× | 1.560× | 11/12 | 5/12 | 3/12 | 0.00 | 0.00 | 5467.58 | 3040.97 |
| Q15 engine and phrase ranking | 487.42 | 503.12 | +48.38 | 0.889× | 1.274× | 1.103× | 9/12 | 12/12 | 4/12 | 1.02 | 0.00 | 3533.45 | 3648.70 |

## direct-index-next differences by query

Times in ms, read volumes in MiB. First and Repeat are separate medians. Saved and the ratio are medians of within-pair differences and ratios. Reads and CPU include any concurrent guest activity.

| Query | First | Repeat | Saved | A | B | Ratio | Repeat faster | Reads first | Reads repeat | MiB first | MiB repeat | CPU first | CPU repeat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 51.41 | 13.10 | +34.15 | 4.314× | 1.612× | 3.086× | 12/12 | 9/12 | 0/12 | 73.52 | 0.00 | 127.69 | 97.70 |
| Hits regions | 11.75 | 5.07 | +6.03 | 2.419× | 1.216× | 1.977× | 12/12 | 10/12 | 0/12 | 3.02 | 0.00 | 36.78 | 33.69 |
| SF10 lineitem | 157.96 | 56.31 | +87.39 | 3.659× | 1.786× | 2.433× | 12/12 | 7/12 | 0/12 | 101.30 | 0.00 | 802.13 | 441.79 |
| Q2 count | 7.57 | 6.43 | +0.23 | 2.144× | 0.889× | 1.049× | 7/12 | 6/12 | 1/12 | 0.20 | 0.00 | 35.17 | 31.40 |
| Q8 grouped count | 4.97 | 5.38 | -0.79 | 0.841× | 0.881× | 0.841× | 2/12 | 4/12 | 2/12 | 0.00 | 0.00 | 27.17 | 28.25 |
| URL nonempty | 30.63 | 11.87 | +14.96 | 3.685× | 1.618× | 2.086× | 12/12 | 10/12 | 0/12 | 40.38 | 0.00 | 112.90 | 45.38 |
| Title nonempty | 74.14 | 41.27 | +32.01 | 2.165× | 1.511× | 1.685× | 12/12 | 7/12 | 1/12 | 10.92 | 0.00 | 476.46 | 240.83 |
| Model nonempty | 1.83 | 1.19 | +0.69 | 1.756× | 1.544× | 1.620× | 10/12 | 8/12 | 0/12 | 0.08 | 0.00 | 5.32 | 4.88 |
| Q37 URL ranking | 36.34 | 28.86 | +8.83 | 1.410× | 1.134× | 1.268× | 11/12 | 9/12 | 0/12 | 3.97 | 0.00 | 174.20 | 136.91 |
| Q38 Title ranking | 17.09 | 15.45 | +1.53 | 1.102× | 1.102× | 1.102× | 8/12 | 7/12 | 1/12 | 3.79 | 0.00 | 69.72 | 70.21 |
| Q5 distinct users | 172.29 | 135.76 | +36.53 | 1.181× | 1.601× | 1.279× | 10/12 | 5/12 | 4/12 | 0.00 | 0.00 | 1077.89 | 900.49 |
| Q6 distinct phrases | 334.23 | 278.51 | +54.08 | 1.141× | 1.342× | 1.229× | 8/12 | 4/12 | 4/12 | 0.00 | 0.00 | 2428.28 | 1977.46 |
| Q13 phrase ranking | 310.74 | 359.39 | +12.26 | 0.832× | 1.233× | 1.047× | 7/12 | 7/12 | 8/12 | 0.27 | 0.32 | 2167.42 | 2435.71 |
| Q21 URL contains | 1570.40 | 582.72 | +664.65 | 2.126× | 2.106× | 2.106× | 11/12 | 12/12 | 11/12 | 1207.09 | 94.93 | 9036.33 | 4483.36 |
| Q9 distinct users by region | 313.38 | 247.50 | +53.67 | 1.396× | 1.061× | 1.198× | 10/12 | 12/12 | 5/12 | 40.25 | 0.00 | 1907.75 | 1620.39 |
| Q11 distinct users by model | 103.15 | 78.01 | +27.80 | 1.290× | 1.403× | 1.307× | 11/12 | 10/12 | 2/12 | 5.54 | 0.00 | 544.36 | 545.83 |
| Q14 distinct users by phrase | 603.78 | 533.28 | +75.16 | 1.369× | 1.194× | 1.194× | 9/12 | 6/12 | 6/12 | 79.71 | 0.20 | 4197.28 | 3806.69 |
| Q15 engine and phrase ranking | 525.27 | 445.38 | +80.05 | 0.989× | 1.682× | 1.197× | 8/12 | 12/12 | 5/12 | 17.84 | 0.00 | 3652.62 | 3273.33 |

## DuckDB differences by query

Times in ms, read volumes in MiB. First and Repeat are separate medians. Saved and the ratio are medians of within-pair differences and ratios. Reads and CPU include any concurrent guest activity.

| Query | First | Repeat | Saved | A | B | Ratio | Repeat faster | Reads first | Reads repeat | MiB first | MiB repeat | CPU first | CPU repeat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 141.42 | 46.07 | +92.11 | 4.019× | 2.223× | 2.706× | 11/12 | 12/12 | 1/12 | 93.88 | 0.00 | 767.74 | 304.62 |
| Hits regions | 16.38 | 12.59 | +4.01 | 1.258× | 1.389× | 1.357× | 12/12 | 12/12 | 1/12 | 6.08 | 0.00 | 85.06 | 75.06 |
| SF10 lineitem | 418.78 | 199.55 | +196.29 | 1.680× | 2.187× | 1.864× | 12/12 | 12/12 | 1/12 | 335.22 | 0.00 | 2671.93 | 1447.27 |
| Q2 count | 84.10 | 52.42 | +18.11 | 2.251× | 0.958× | 1.450× | 9/12 | 6/12 | 0/12 | 8.06 | 0.00 | 454.53 | 322.19 |
| Q8 grouped count | 64.38 | 52.34 | +21.21 | 1.111× | 1.721× | 1.491× | 12/12 | 8/12 | 0/12 | 56.54 | 0.00 | 378.29 | 332.85 |
| URL nonempty | 157.13 | 88.92 | +49.50 | 1.929× | 1.332× | 1.485× | 12/12 | 12/12 | 1/12 | 113.04 | 0.00 | 956.62 | 546.48 |
| Title nonempty | 195.87 | 120.25 | +30.73 | 1.258× | 1.509× | 1.363× | 10/12 | 11/12 | 0/12 | 243.38 | 0.00 | 1246.80 | 782.05 |
| Model nonempty | 6.49 | 4.48 | +2.06 | 1.052× | 1.570× | 1.305× | 11/12 | 7/12 | 0/12 | 0.22 | 0.00 | 24.56 | 21.81 |
| Q37 URL ranking | 87.64 | 62.70 | +15.75 | 1.171× | 1.304× | 1.221× | 12/12 | 11/12 | 0/12 | 8.35 | 0.00 | 354.57 | 267.74 |
| Q38 Title ranking | 46.01 | 40.71 | +6.94 | 1.012× | 1.272× | 1.171× | 8/12 | 12/12 | 0/12 | 19.50 | 0.00 | 189.63 | 174.18 |
| Q5 distinct users | 490.89 | 459.23 | +33.26 | 1.050× | 1.140× | 1.095× | 9/12 | 10/12 | 0/12 | 48.21 | 0.00 | 3715.82 | 3505.91 |
| Q6 distinct phrases | 509.72 | 444.75 | +59.89 | 1.700× | 1.014× | 1.163× | 10/12 | 5/12 | 1/12 | 0.00 | 0.00 | 3798.88 | 3393.30 |
| Q13 phrase ranking | 754.80 | 511.70 | +32.47 | 0.990× | 2.045× | 1.066× | 7/12 | 6/12 | 4/12 | 0.43 | 0.00 | 5806.39 | 3860.37 |
| Q21 URL contains | 2690.39 | 1997.92 | +1058.18 | 1.453× | 1.762× | 1.684× | 10/12 | 12/12 | 12/12 | 2449.64 | 1324.53 | 20898.48 | 15512.24 |
| Q9 distinct users by region | 488.52 | 507.07 | +30.89 | 1.385× | 0.898× | 1.074× | 7/12 | 12/12 | 3/12 | 66.42 | 0.00 | 3663.07 | 3857.92 |
| Q11 distinct users by model | 161.34 | 170.95 | -16.92 | 0.765× | 0.988× | 0.903× | 5/12 | 12/12 | 1/12 | 32.62 | 0.00 | 1142.74 | 1213.61 |
| Q14 distinct users by phrase | 1212.89 | 994.51 | +264.73 | 1.445× | 0.912× | 1.285× | 7/12 | 12/12 | 10/12 | 311.94 | 10.20 | 9404.76 | 7615.02 |
| Q15 engine and phrase ranking | 753.70 | 648.31 | +85.36 | 0.912× | 1.137× | 1.123× | 7/12 | 12/12 | 5/12 | 52.81 | 0.00 | 5681.84 | 4963.37 |

## Actual totals in milliseconds

| Pass | v47 | DuckDB | Trial | Trial vs v47 | Trial vs DuckDB |
|---|---:|---:|---:|---:|---:|
| A1 | 13064.55 | 21888.13 | 18444.79 | 0.708× | 1.187× |
| A2 | 12619.43 | 19321.72 | 8513.98 | 1.482× | 2.269× |
| A3 | 11407.30 | 20169.65 | 10681.24 | 1.068× | 1.888× |
| A4 | 5962.24 | 19185.18 | 9371.62 | 0.636× | 2.047× |
| A5 | 5940.96 | 20109.08 | 8316.28 | 0.714× | 2.418× |
| A6 | 6125.33 | 15211.09 | 5861.65 | 1.045× | 2.595× |
| B1 | 8663.60 | 20637.45 | 6241.41 | 1.388× | 3.307× |
| B2 | 12437.38 | 13790.49 | 9243.97 | 1.345× | 1.492× |
| B3 | 9065.41 | 17652.84 | 6342.19 | 1.429× | 2.783× |
| B4 | 8296.93 | 20337.21 | 8338.85 | 0.995× | 2.439× |
| B5 | 7768.25 | 17737.88 | 8898.56 | 0.873× | 1.993× |
| B6 | 10693.93 | 14590.49 | 6828.42 | 1.566× | 2.137× |

[Forward](twiceprefetch48-a.csv) · [Reverse](twiceprefetch48-b.csv) · [Audit](../../vm/adjacent_reads.py)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [twiceprefetch48-a-load](twiceprefetch48-a-load.csv) | 954 | 220 | 44,795 | 51 | 350,020 | 344,295 | [Before](twiceprefetch48-a-load-start.txt) · [After](twiceprefetch48-a-load-end.txt) |
| [twiceprefetch48-b-load](twiceprefetch48-b-load.csv) | 250 | 134 | 31,191 | 38 | 301,685 | 298,636 | [Before](twiceprefetch48-b-load-start.txt) · [After](twiceprefetch48-b-load-end.txt) |
