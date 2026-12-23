# Reopening the same query in a ZeroLang session

Diagnostic only. Each block starts one ZeroLang reader at a time. The first call includes launching it. Two further calls retain the argument list and, where eligible, anonymous pages used for string keys. Every call reopens the files, decodes the data and computes a new answer. Cleanup precedes the response. Shutdown releases the remaining memory before the next block. All responses match the original references. One eight-thread DuckDB process stays open per direction. The fresh-process v47 reader uses the original file output. Session times also include a pipe round trip and collecting the output.

There are five blocks per engine per query in each order. The second direction reverses both the queries and positions. All ordered pairs of different engines occur twice as adjacent blocks within a rotation. Repeat columns use both later calls in every block, 20 matched rounds. The three-call comparison sums the first call, both repeats and shutdown for each block. Ratios above 1 favor the listed reader. Medians include all measurements. These workloads are selected controls and do not enter release scores.

The fresh session releases its mappings for every query. Keys retains only the record area. Slots also retains the index and clears its full 128 MiB on eligible calls. Both reset new and abandoned record counts. None retain file mappings or decoded query state.

## Four full string-heavy queries

Q6, Q13, Q14 and Q15 each enter once. The first two ratios use the sum of query medians. The final column includes startup and shutdown.

| Reader | Repeat ms | Summed vs v47 | Summed vs DuckDB | Geometric vs DuckDB | Three calls vs DuckDB |
|---|---:|---:|---:|---:|---:|
| v47 | 1290.63 | 1.000× | 1.67× | 1.59× | 1.69× |
| session-fresh | 1296.08 | 0.996× | 1.66× | 1.59× | 1.64× |
| session-keys | 1189.57 | 1.085× | 1.81× | 1.78× | 1.80× |
| session-slots | 1130.15 | 1.142× | 1.90× | 1.83× | 1.88× |

## session-fresh

First, repeat and shutdown times are milliseconds. A and B compare the repeats to the resident control in their respective orders. The last three columns show paired ratios over both orders.

| Workload | First | Repeat | Stop | A | B | vs v47 | vs DuckDB | Three calls vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 258.97 | 243.19 | 0.17 | 1.000× | 1.000× |  0.992× | 1.50× | 1.57× |
| Q13 phrase ranking | 281.20 | 269.88 | 0.17 | 1.000× | 1.000× |  1.008× | 1.45× | 1.52× |
| Q14 distinct users by phrase | 565.25 | 400.84 | 0.16 | 1.000× | 1.000× |  0.958× | 2.00× | 1.92× |
| Q15 engine and phrase ranking | 395.75 | 382.18 | 0.18 | 1.000× | 1.000× |  1.001× | 1.45× | 1.57× |
| phrases8 | 30.99 | 32.81 | 0.16 | 1.000× | 1.000× |  0.926× | 1.28× | 1.28× |
| top8 | 33.51 | 33.62 | 0.18 | 1.000× | 1.000× |  0.990× | 1.26× | 1.29× |
| Q37 URL ranking | 28.16 | 28.19 | 0.18 | 1.000× | 1.000× |  0.988× | 2.09× | 2.08× |
| Q38 Title ranking | 14.12 | 13.61 | 0.17 | 1.000× | 1.000× |  0.989× | 2.69× | 2.61× |
| exact-Title-8 | 124.60 | 138.11 | 0.17 | 1.000× | 1.000× |  1.014× | 1.40× | 1.50× |
| exact-URL-8 | 122.22 | 119.02 | 0.18 | 1.000× | 1.000× |  0.998× | 1.40× | 1.39× |
| exact-Referer-8 | 133.35 | 131.29 | 0.19 | 1.000× | 1.000× |  1.051× | 1.33× | 1.40× |
| short-be3-exact | 2.15 | 1.67 | 0.15 | 1.000× | 1.000× |  1.042× | 2.41× | 2.32× |
| self-many-exact | 32.80 | 31.59 | 0.17 | 1.000× | 1.000× |  0.983× | 1.28× | 1.28× |
| self-hot-group | 15.89 | 14.74 | 0.17 | 1.000× | 1.000× |  1.006× | 1.48× | 1.54× |
| self-many-group | 50.87 | 50.03 | 0.19 | 1.000× | 1.000× |  0.977× | 0.88× | 0.91× |
| self-spread-group | 13.87 | 13.41 | 0.19 | 1.000× | 1.000× |  1.005× | 1.53× | 1.52× |
| short-collisions-exact | 3.95 | 3.37 | 0.16 | 1.000× | 1.000× |  1.034× | 0.99× | 1.05× |
| large-4-exact | 57.97 | 57.85 | 0.17 | 1.000× | 1.000× |  0.986× | 0.72× | 0.71× |
| large-8-exact | 165.22 | 156.04 | 0.18 | 1.000× | 1.000× |  0.950× | 0.55× | 0.53× |
| large-17-group | 511.43 | 441.51 | 0.17 | 1.000× | 1.000× |  0.964× | 0.52× | 0.57× |
| large-27-exact | 902.16 | 850.57 | 0.18 | 1.000× | 1.000× |  1.029× | 0.34× | 0.39× |

## session-keys

First, repeat and shutdown times are milliseconds. A and B compare the repeats to the resident control in their respective orders. The last three columns show paired ratios over both orders.

| Workload | First | Repeat | Stop | A | B | vs v47 | vs DuckDB | Three calls vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 238.70 | 210.97 | 16.02 | 1.149× | 1.157× |  1.139× | 1.74× | 1.65× |
| Q13 phrase ranking | 251.84 | 238.61 | 18.83 | 1.174× | 1.140× |  1.129× | 1.70× | 1.62× |
| Q14 distinct users by phrase | 452.59 | 370.84 | 17.36 | 1.078× | 1.148× |  1.026× | 2.22× | 2.11× |
| Q15 engine and phrase ranking | 392.51 | 369.16 | 15.69 | 1.100× | 0.974× |  1.041× | 1.55× | 1.57× |
| phrases8 | 27.77 | 25.99 | 2.80 | 1.174× | 1.180× |  1.154× | 1.57× | 1.55× |
| top8 | 31.01 | 28.47 | 2.85 | 1.188× | 1.158× |  1.161× | 1.44× | 1.42× |
| Q37 URL ranking | 29.48 | 29.81 | 0.17 | 0.960× | 0.990× |  0.954× | 2.02× | 1.98× |
| Q38 Title ranking | 14.39 | 13.88 | 0.17 | 0.972× | 1.002× |  0.986× | 2.67× | 2.60× |
| exact-Title-8 | 139.99 | 112.27 | 8.71 | 1.278× | 1.188× |  1.211× | 1.67× | 1.78× |
| exact-URL-8 | 112.01 | 92.60 | 9.51 | 1.241× | 1.302× |  1.306× | 1.72× | 1.68× |
| exact-Referer-8 | 120.14 | 103.50 | 10.80 | 1.423× | 1.283× |  1.311× | 1.79× | 1.55× |
| short-be3-exact | 2.16 | 1.69 | 0.19 | 0.984× | 1.030× |  1.071× | 2.53× | 2.24× |
| self-many-exact | 30.86 | 31.67 | 0.92 | 1.043× | 1.022× |  1.029× | 1.31× | 1.29× |
| self-hot-group | 15.85 | 15.61 | 0.22 | 1.025× | 0.989× |  0.978× | 1.49× | 1.55× |
| self-many-group | 49.25 | 48.20 | 0.99 | 1.170× | 1.032× |  1.025× | 0.95× | 1.01× |
| self-spread-group | 14.05 | 13.58 | 0.18 | 0.900× | 1.005× |  0.998× | 1.47× | 1.46× |
| short-collisions-exact | 3.81 | 3.35 | 0.17 | 0.906× | 1.042× |  1.010× | 1.01× | 1.08× |
| large-4-exact | 53.06 | 46.79 | 5.25 | 1.264× | 1.190× |  1.253× | 0.85× | 0.85× |
| large-8-exact | 153.09 | 127.07 | 8.89 | 1.153× | 1.140× |  1.150× | 0.67× | 0.67× |
| large-17-group | 459.25 | 392.33 | 13.81 | 1.047× | 1.181× |  1.066× | 0.63× | 0.65× |
| large-27-exact | 914.71 | 798.56 | 21.03 | 1.091× | 0.987× |  1.139× | 0.36× | 0.40× |

## session-slots

First, repeat and shutdown times are milliseconds. A and B compare the repeats to the resident control in their respective orders. The last three columns show paired ratios over both orders.

| Workload | First | Repeat | Stop | A | B | vs v47 | vs DuckDB | Three calls vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 240.26 | 223.52 | 21.32 | 1.165× | 1.026× |  1.154× | 1.63× | 1.68× |
| Q13 phrase ranking | 262.75 | 212.68 | 20.34 | 1.229× | 1.206× |  1.260× | 1.91× | 1.67× |
| Q14 distinct users by phrase | 399.48 | 354.58 | 21.78 | 1.105× | 1.208× |  1.111× | 2.31× | 2.33× |
| Q15 engine and phrase ranking | 362.06 | 339.37 | 20.07 | 1.095× | 1.047× |  1.075× | 1.57× | 1.57× |
| phrases8 | 54.35 | 23.85 | 7.67 | 1.325× | 1.246× |  1.207× | 1.62× | 1.13× |
| top8 | 56.82 | 28.69 | 7.51 | 1.169× | 1.198× |  1.141× | 1.48× | 1.05× |
| Q37 URL ranking | 29.48 | 29.10 | 0.20 | 0.973× | 1.031× |  0.978× | 1.98× | 2.00× |
| Q38 Title ranking | 14.27 | 13.73 | 0.18 | 0.995× | 0.993× |  0.988× | 2.70× | 2.58× |
| exact-Title-8 | 138.82 | 117.39 | 12.63 | 1.199× | 1.167× |  1.136× | 1.77× | 1.58× |
| exact-URL-8 | 121.53 | 91.42 | 13.49 | 1.206× | 1.421× |  1.334× | 1.79× | 1.68× |
| exact-Referer-8 | 168.59 | 89.61 | 14.69 | 1.474× | 1.406× |  1.397× | 1.81× | 1.58× |
| short-be3-exact | 32.99 | 4.38 | 5.21 | 0.376× | 0.416× |  0.402× | 0.98× | 0.29× |
| self-many-exact | 53.32 | 27.67 | 5.62 | 1.154× | 1.147× |  1.136× | 1.44× | 1.09× |
| self-hot-group | 53.29 | 18.12 | 5.31 | 0.834× | 0.832× |  0.800× | 1.25× | 0.80× |
| self-many-group | 74.31 | 45.76 | 5.46 | 1.285× | 1.090× |  1.103× | 1.03× | 0.84× |
| self-spread-group | 44.39 | 16.75 | 5.21 | 0.791× | 0.799× |  0.789× | 1.19× | 0.71× |
| short-collisions-exact | 34.48 | 6.48 | 4.99 | 0.450× | 0.571× |  0.569× | 0.54× | 0.22× |
| large-4-exact | 73.17 | 42.36 | 9.16 | 1.474× | 1.372× |  1.403× | 0.99× | 0.78× |
| large-8-exact | 134.67 | 110.46 | 14.25 | 1.355× | 1.356× |  1.257× | 0.79× | 0.79× |
| large-17-group | 430.00 | 402.78 | 21.11 | 1.052× | 1.236× |  1.100× | 0.61× | 0.63× |
| large-27-exact | 882.98 | 861.17 | 29.21 | 0.951× | 0.997× |  1.025× | 0.35× | 0.38× |

## Anonymous memory and guest CPU

Each cell lists the fresh session, retained keys and retained slots in that order. RSS is the resident process size after completion, in MiB. Guest page faults and aggregate kernel CPU time in milliseconds are cgroup deltas around the call, including other processes in the guest. Counters can update in batches. The table uses median repeat values.

| Workload | RSS MiB | Faults | Major | Kernel ms |
|---|---:|---:|---:|---:|
| Q6 distinct phrases | 0.1 / 510.4 / 638.4 | 193,813.5 / 63,300.0 / 11,480.5 | 0.0 / 0.0 / 0.0 | 242.8 / 96.8 / 32.9 |
| Q13 phrase ranking | 0.1 / 510.4 / 638.4 | 193,900.5 / 63,381.5 / 11,590.5 | 0.0 / 0.0 / 0.0 | 268.0 / 120.1 / 32.8 |
| Q14 distinct users by phrase | 0.1 / 510.4 / 638.4 | 272,319.0 / 141,796.0 / 89,881.5 | 0.0 / 0.0 / 0.0 | 397.6 / 268.1 / 166.3 |
| Q15 engine and phrase ranking | 0.1 / 510.4 / 638.4 | 230,867.5 / 100,323.5 / 48,542.0 | 0.0 / 0.0 / 0.0 | 290.8 / 175.3 / 99.4 |
| phrases8 | 0.1 / 60.3 / 188.3 | 30,034.0 / 14,764.0 / 5,644.5 | 0.0 / 0.0 / 0.0 | 47.3 / 28.6 / 10.5 |
| top8 | 0.1 / 60.3 / 188.3 | 30,145.5 / 14,860.5 / 5,754.5 | 0.0 / 0.0 / 0.0 | 51.3 / 25.0 / 9.2 |
| Q37 URL ranking | 0.1 / 0.1 / 0.1 | 24,967.5 / 24,996.0 / 24,838.5 | 0.0 / 0.0 / 0.0 | 45.4 / 51.7 / 42.1 |
| Q38 Title ranking | 0.1 / 0.1 / 0.1 | 14,086.0 / 14,092.0 / 14,089.0 | 0.0 / 0.0 / 0.0 | 27.4 / 26.1 / 23.7 |
| exact-Title-8 | 0.1 / 246.3 / 374.2 | 90,701.0 / 27,802.5 / 9,424.5 | 0.0 / 0.0 / 0.0 | 146.8 / 51.4 / 24.5 |
| exact-URL-8 | 0.1 / 303.7 / 431.6 | 110,385.0 / 32,810.5 / 8,182.5 | 0.0 / 0.0 / 0.0 | 168.7 / 62.0 / 25.7 |
| exact-Referer-8 | 0.1 / 371.5 / 499.5 | 128,423.5 / 33,433.5 / 8,853.5 | 0.0 / 0.0 / 0.0 | 224.7 / 70.3 / 27.8 |
| short-be3-exact | 0.1 / 0.6 / 128.7 | 1,267.5 / 1,139.5 / 621.0 | 0.0 / 0.0 / 0.0 | 3.6 / 1.7 / 1.2 |
| self-many-exact | 0.1 / 15.4 / 143.4 | 20,238.5 / 16,337.0 / 1,284.0 | 0.0 / 0.0 / 0.0 | 44.2 / 33.1 / 5.0 |
| self-hot-group | 0.1 / 0.1 / 128.1 | 1,783.0 / 1,771.5 / 1,560.5 | 0.0 / 0.0 / 0.0 | 7.3 / 6.1 / 6.1 |
| self-many-group | 0.1 / 15.4 / 143.4 | 20,521.0 / 16,624.5 / 1,570.5 | 0.0 / 0.0 / 0.0 | 44.5 / 40.0 / 6.9 |
| self-spread-group | 0.1 / 0.1 / 128.1 | 1,779.0 / 1,771.5 / 1,551.0 | 0.0 / 0.0 / 0.0 | 4.7 / 4.2 / 8.2 |
| short-collisions-exact | 0.1 / 0.1 / 128.1 | 630.5 / 625.0 / 612.5 | 0.0 / 0.0 / 0.0 | 0.0 / 0.0 / 1.9 |
| large-4-exact | 0.1 / 128.5 / 256.5 | 60,446.5 / 27,670.0 / 895.0 | 0.0 / 0.0 / 0.0 | 92.8 / 45.3 / 3.4 |
| large-8-exact | 0.1 / 256.6 / 384.6 | 132,414.0 / 66,879.5 / 1,342.0 | 0.0 / 0.0 / 0.0 | 225.0 / 102.5 / 3.8 |
| large-17-group | 0.1 / 544.8 / 672.7 | 207,717.5 / 68,374.5 / 2,802.0 | 0.0 / 0.0 / 0.0 | 322.6 / 107.0 / 10.2 |
| large-27-exact | 0.1 / 865.0 / 993.1 | 290,698.0 / 69,415.5 / 3,847.0 | 0.0 / 0.0 / 0.0 | 396.4 / 90.3 / 0.0 |

[Order A](space47-a.csv) · [Order B](space47-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [space47-a-load](space47-a-load.csv) | 112 | 0 | 8,204 | 34 | 146,507 | 142,470 | [Before](space47-a-load-start.txt) · [After](space47-a-load-end.txt) |
| [space47-b-load](space47-b-load.csv) | 94 | 0 | 7,326 | 40 | 195,169 | 193,304 | [Before](space47-b-load-start.txt) · [After](space47-b-load-end.txt) |
