# Same queries on two different eight-shard inputs

The [selection](sample48-selection.json) fixed direct-index-next at 2026-12-23T19:14:41.114232+00:00 before the first timing. These sets are disjoint from each other and from the original 92–99 comparison. They overlap the full 100-shard suite. Neither adds queries to the release averages.

The Linux guest uses eight virtual CPUs and local Parquet. Each ZeroLang CLI opens and closes per query. DuckDB 2.0.1 keeps a process with eight threads. The [14 queries](../../vm/alternate_cases.sh) use the same arguments, SQL and measurement window as the earlier comparison with only the [file lists](../../vm/sample_cases.sh) changed. For each input run 12 whole passes in order A and 12 reversed in B after one warmup per direction. The order of the engines rotates through all six permutations twice. All measurements include output, with comparison outside the timer.

The geometric mean gives each query equal weight. Summed divides the sum of the DuckDB medians by the sum of the reader medians. A pass uses the actual elapsed time of one complete list on each engine. A positive gap is the number of milliseconds above half of DuckDB’s summed time. Wins against v47 are counted on the same pass.

| Input | Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| adjacent | A | v47 | 1.788× | 1.494× | 754.15 | 1126.70 | +190.80 | 1.466× | 2/12 |
| adjacent | A | direct-index-next | 2.018× | 1.816× | 620.60 | 1126.70 | +57.25 | 1.868× | 4/12 |
| adjacent | B | v47 | 1.840× | 1.610× | 617.18 | 993.62 | +120.37 | 1.581× | 0/12 |
| adjacent | B | direct-index-next | 1.864× | 1.643× | 604.87 | 993.62 | +108.06 | 1.713× | 0/12 |
| adjacent | Both | v47 | 1.806× | 1.547× | 669.79 | 1036.33 | +151.62 | 1.528× | 2/24 |
| adjacent | Both | direct-index-next | 1.923× | 1.690× | 613.08 | 1036.33 | +94.92 | 1.739× | 4/24 |
| spaced | A | v47 | 1.784× | 1.830× | 504.94 | 924.09 | +42.89 | 1.805× | 2/12 |
| spaced | A | direct-index-next | 1.873× | 1.791× | 515.83 | 924.09 | +53.78 | 1.866× | 4/12 |
| spaced | B | v47 | 1.854× | 1.912× | 477.65 | 913.47 | +20.92 | 1.918× | 4/12 |
| spaced | B | direct-index-next | 1.887× | 1.954× | 467.49 | 913.47 | +10.75 | 1.871× | 5/12 |
| spaced | Both | v47 | 1.825× | 1.883× | 490.29 | 923.15 | +28.72 | 1.863× | 6/24 |
| spaced | Both | direct-index-next | 1.887× | 1.851× | 498.81 | 923.15 | +37.23 | 1.866× | 9/24 |

## Adjacent · 8,000,000 rows

Shards 61, 62, 63, 64, 65, 66, 67, 68. [Forward](sample48-adjacent-a.csv) · [Reverse](sample48-adjacent-b.csv) · [Answer checks](sample48-adjacent-a.log) · [Reversed checks](sample48-adjacent-b.log).

direct-index-next beat v47 in 17/24 passes. The median paired ratio was 1.076×, saving +45.53 ms. Each direction also checked both reader schedules against DuckDB before timing. The eligible column counts rows above or tied at the top-ten cutoff. All groups above it are mandatory. Each row must occur once and be an exact key and count match.

| Query | Result rows | Eligible | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Wins over v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 78 | — | 21.18 | 44.14 | 19.78 | 1.080× | 2.289× | 13/24 | -2.28 |
| Users by agent | 50 | — | 19.82 | 43.41 | 18.33 | 1.086× | 2.119× | 16/24 | -3.38 |
| Users by language | 64 | — | 24.90 | 50.70 | 20.00 | 1.127× | 2.341× | 18/24 | -5.35 |
| Users by campaign source | 65 | — | 9.34 | 12.22 | 8.45 | 1.087× | 1.435× | 18/24 | +2.34 |
| Top titles by users | 10 | 10 | 125.46 | 257.56 | 120.30 | 1.057× | 2.172× | 15/24 | -8.48 |
| Country and OS | 10 | 10 | 22.47 | 23.65 | 19.25 | 1.081× | 1.194× | 14/24 | +7.42 |
| Minor version and OS | 10 | 10 | 28.83 | 24.57 | 25.95 | 1.144× | 1.060× | 16/24 | +13.66 |
| Original URL and search engine | 10 | 10 | 158.13 | 161.46 | 131.43 | 1.110× | 1.166× | 16/24 | +50.70 |
| Distinct original URLs | 1 | — | 123.07 | 148.07 | 111.54 | 1.132× | 1.264× | 19/24 | +37.51 |
| Distinct titles | 1 | — | 82.37 | 110.85 | 82.04 | 0.960× | 1.400× | 10/24 | +26.61 |
| Distinct campaigns | 1 | — | 1.36 | 7.89 | 1.52 | 0.934× | 4.941× | 10/24 | -2.42 |
| Distinct client addresses | 1 | — | 11.78 | 30.27 | 12.31 | 1.032× | 2.537× | 14/24 | -2.82 |
| Referer contains www. | 1 | — | 32.51 | 95.09 | 33.23 | 0.945× | 2.983× | 11/24 | -14.31 |
| Original URL starts with https:// | 1 | — | 8.58 | 26.45 | 8.94 | 0.992× | 2.744× | 11/24 | -4.29 |

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs DuckDB | Guest CPU s | Disk MiB |
|---|---|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 668.13 | 1352.28 | 654.53 | 2.066× | 3.69 / 8.58 / 3.55 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 1485.17 | 1716.88 | 719.72 | 2.385× | 8.34 / 11.31 / 4.21 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 1100.72 | 2095.49 | 925.35 | 2.265× | 6.27 / 14.18 / 5.54 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 957.50 | 1110.38 | 915.38 | 1.213× | 5.65 / 6.95 / 5.51 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 964.42 | 1242.38 | 623.08 | 1.994× | 5.78 / 7.80 / 3.57 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 857.77 | 2647.18 | 595.52 | 4.445× | 4.91 / 17.49 / 3.32 | 0.0 / 0.0 / 0.0 |
| A7 | 120 | 641.79 | 962.65 | 600.58 | 1.603× | 3.61 / 5.99 / 3.40 | 0.0 / 0.0 / 0.0 |
| A8 | 201 | 783.48 | 1060.53 | 583.71 | 1.817× | 4.47 / 6.54 / 3.25 | 0.0 / 0.0 / 0.0 |
| A9 | 012 | 804.72 | 1263.63 | 1003.74 | 1.259× | 4.15 / 7.95 / 6.37 | 0.0 / 0.0 / 0.0 |
| A10 | 021 | 605.86 | 1058.88 | 555.52 | 1.906× | 3.47 / 6.76 / 3.17 | 0.0 / 0.0 / 0.0 |
| A11 | 210 | 686.23 | 926.66 | 661.97 | 1.400× | 3.81 / 5.72 / 3.65 | 0.0 / 0.0 / 0.0 |
| A12 | 102 | 938.58 | 1343.95 | 734.40 | 1.830× | 5.27 / 8.38 / 4.23 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 570.84 | 1058.06 | 618.30 | 1.711× | 3.17 / 6.61 / 3.57 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 658.01 | 953.80 | 583.10 | 1.636× | 3.75 / 6.01 / 3.25 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 968.67 | 1051.10 | 576.09 | 1.825× | 5.95 / 6.42 / 3.20 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 1187.63 | 1231.25 | 676.45 | 1.820× | 6.60 / 7.49 / 3.95 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 680.95 | 1054.04 | 919.64 | 1.146× | 3.80 / 6.58 / 5.26 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 636.08 | 1027.12 | 587.14 | 1.749× | 3.61 / 6.50 / 3.27 | 0.0 / 0.0 / 0.0 |
| B7 | 021 | 806.92 | 932.95 | 603.92 | 1.545× | 4.62 / 5.88 / 3.44 | 0.0 / 0.0 / 0.0 |
| B8 | 210 | 600.51 | 1055.24 | 610.74 | 1.728× | 3.38 / 6.52 / 3.46 | 0.0 / 0.0 / 0.0 |
| B9 | 102 | 719.68 | 1085.61 | 747.23 | 1.453× | 4.26 / 6.61 / 4.32 | 0.0 / 0.0 / 0.0 |
| B10 | 120 | 645.03 | 1113.90 | 634.13 | 1.757× | 3.72 / 7.08 / 3.60 | 0.0 / 0.0 / 0.0 |
| B11 | 201 | 592.57 | 1090.26 | 704.39 | 1.548× | 3.33 / 6.85 / 3.95 | 0.0 / 0.0 / 0.0 |
| B12 | 012 | 603.88 | 1046.91 | 610.80 | 1.714× | 3.34 / 6.44 / 3.34 | 0.0 / 0.0 / 0.0 |

Seats 0, 1 and 2 represent v47, DuckDB and the trial. CPU and disk figures use that order, regardless of seating. Guest disk reads can come from the Mac’s cache.

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [sample48-adjacent-a-load](sample48-adjacent-a-load.csv) | 3,639 | 2,296 | 3,928 | 13 | 90,605 | 93,196 | [Before](sample48-adjacent-a-load-start.txt) · [After](sample48-adjacent-a-load-end.txt) |
| [sample48-adjacent-b-load](sample48-adjacent-b-load.csv) | 211 | 0 | 1,151 | 10 | 32,980 | 31,301 | [Before](sample48-adjacent-b-load-start.txt) · [After](sample48-adjacent-b-load-end.txt) |

## Spaced · 8,000,000 rows

Shards 5, 16, 27, 38, 49, 60, 71, 82. [Forward](sample48-spaced-a.csv) · [Reverse](sample48-spaced-b.csv) · [Answer checks](sample48-spaced-a.log) · [Reversed checks](sample48-spaced-b.log).

direct-index-next beat v47 in 12/24 passes. The median paired ratio was 1.006×, saving +3.04 ms. Each direction also checked both reader schedules against DuckDB before timing. The eligible column counts rows above or tied at the top-ten cutoff. All groups above it are mandatory. Each row must occur once and be an exact key and count match.

| Query | Result rows | Eligible | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Wins over v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 81 | — | 17.20 | 43.05 | 17.42 | 0.999× | 2.292× | 12/24 | -4.10 |
| Users by agent | 46 | — | 17.18 | 38.30 | 16.54 | 1.031× | 2.139× | 14/24 | -2.61 |
| Users by language | 63 | — | 20.70 | 48.01 | 19.09 | 1.068× | 2.245× | 14/24 | -4.91 |
| Users by campaign source | 69 | — | 10.34 | 16.29 | 10.08 | 1.013× | 1.619× | 15/24 | +1.94 |
| Top titles by users | 10 | 10 | 164.03 | 357.86 | 174.92 | 0.965× | 2.296× | 11/24 | -4.00 |
| Country and OS | 10 | 10 | 20.81 | 24.82 | 20.50 | 1.015× | 1.250× | 14/24 | +8.09 |
| Minor version and OS | 10 | 10 | 22.51 | 25.06 | 23.34 | 1.003× | 1.151× | 12/24 | +10.81 |
| Original URL and search engine | 10 | 10 | 30.59 | 25.85 | 30.48 | 1.052× | 0.889× | 18/24 | +17.55 |
| Distinct original URLs | 1 | — | 18.59 | 21.54 | 18.51 | 1.002× | 1.162× | 13/24 | +7.74 |
| Distinct titles | 1 | — | 117.67 | 165.40 | 118.72 | 0.974× | 1.466× | 10/24 | +36.02 |
| Distinct campaigns | 1 | — | 1.96 | 7.18 | 1.89 | 1.009× | 3.737× | 13/24 | -1.70 |
| Distinct client addresses | 1 | — | 8.76 | 27.64 | 8.52 | 1.024× | 3.391× | 14/24 | -5.30 |
| Referer contains www. | 1 | — | 31.94 | 107.06 | 30.91 | 1.049× | 3.575× | 16/24 | -22.63 |
| Original URL starts with https:// | 1 | — | 8.02 | 15.09 | 7.88 | 1.012× | 1.800× | 14/24 | +0.34 |

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs DuckDB | Guest CPU s | Disk MiB |
|---|---|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 477.29 | 1111.05 | 639.12 | 1.738× | 2.76 / 7.34 / 3.73 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 657.01 | 1152.06 | 565.38 | 2.038× | 3.84 / 7.56 / 3.20 | 0.0 / 5.9 / 1.5 |
| A3 | 012 | 720.58 | 1389.51 | 627.34 | 2.215× | 4.25 / 9.13 / 3.63 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 499.51 | 843.75 | 523.56 | 1.612× | 2.82 / 5.36 / 3.12 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 576.43 | 1030.81 | 537.31 | 1.918× | 3.42 / 6.55 / 3.07 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 466.92 | 844.18 | 449.77 | 1.877× | 2.67 / 5.25 / 2.57 | 0.0 / 0.0 / 0.0 |
| A7 | 120 | 571.37 | 927.87 | 624.93 | 1.485× | 3.40 / 5.93 / 3.69 | 0.0 / 0.0 / 0.0 |
| A8 | 201 | 551.92 | 905.30 | 487.93 | 1.855× | 3.15 / 5.74 / 2.83 | 0.0 / 0.0 / 0.0 |
| A9 | 012 | 485.56 | 908.69 | 450.13 | 2.019× | 2.76 / 5.80 / 2.60 | 0.0 / 0.0 / 0.0 |
| A10 | 021 | 499.62 | 1746.24 | 547.33 | 3.190× | 2.88 / 11.21 / 3.21 | 0.0 / 0.0 / 0.0 |
| A11 | 210 | 535.09 | 1065.35 | 695.21 | 1.532× | 2.99 / 6.67 / 4.20 | 0.0 / 0.0 / 0.0 |
| A12 | 102 | 541.80 | 976.24 | 529.50 | 1.844× | 3.13 / 6.20 / 3.05 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 452.70 | 868.54 | 432.53 | 2.008× | 2.57 / 5.57 / 2.47 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 523.54 | 1012.72 | 655.16 | 1.546× | 3.12 / 6.43 / 3.90 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 529.55 | 1015.39 | 644.92 | 1.574× | 3.05 / 6.37 / 4.00 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 471.88 | 1230.36 | 576.19 | 2.135× | 2.66 / 8.14 / 3.51 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 490.84 | 879.28 | 539.32 | 1.630× | 2.86 / 5.48 / 2.93 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 495.16 | 918.65 | 486.76 | 1.887× | 2.91 / 5.92 / 2.79 | 0.0 / 0.0 / 0.0 |
| B7 | 021 | 443.33 | 1053.36 | 456.55 | 2.307× | 2.54 / 6.70 / 2.58 | 0.0 / 0.0 / 0.0 |
| B8 | 210 | 696.20 | 865.90 | 479.60 | 1.805× | 4.26 / 5.45 / 2.72 | 0.0 / 0.0 / 0.0 |
| B9 | 102 | 456.17 | 1045.25 | 458.48 | 2.280× | 2.61 / 6.54 / 2.69 | 0.0 / 0.0 / 0.0 |
| B10 | 120 | 485.90 | 829.66 | 447.32 | 1.855× | 2.76 / 5.35 / 2.53 | 0.0 / 0.0 / 0.0 |
| B11 | 201 | 545.68 | 908.95 | 500.74 | 1.815× | 3.18 / 5.73 / 2.85 | 0.0 / 0.0 / 0.0 |
| B12 | 012 | 446.00 | 1005.34 | 487.33 | 2.063× | 2.55 / 6.39 / 2.77 | 0.0 / 0.0 / 0.0 |

Seats 0, 1 and 2 represent v47, DuckDB and the trial. CPU and disk figures use that order, regardless of seating. Guest disk reads can come from the Mac’s cache.

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [sample48-spaced-a-load](sample48-spaced-a-load.csv) | 504 | 744 | 2,169 | 7 | 40,113 | 38,708 | [Before](sample48-spaced-a-load-start.txt) · [After](sample48-spaced-a-load-end.txt) |
| [sample48-spaced-b-load](sample48-spaced-b-load.csv) | 257 | 0 | 964 | 7 | 19,850 | 19,657 | [Before](sample48-spaced-b-load-start.txt) · [After](sample48-spaced-b-load-end.txt) |
