# channel-idle and DuckDB 2.0.1 with both processes kept open

File set **adjacent** with 8,000,000 rows in ClickBench shards 61, 62, 63, 64, 65, 66, 67, 68. The [session executable](sample48-open-selection.json) and [CLI](sample48-selection.json) were recorded before these file-list trials. See the [CLI comparison](sample48.md). File digests, row counts, all answers and cutoff sizes match that comparison. These files overlap the full dataset. Each result at a tied limit must contain every winner above the cutoff, ten distinct eligible rows and no other row before normalization.

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 14 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 24 | 2.024× | 1.971× | 541.04 | 1066.62 | +7.73 | 2.052× | 12/24 | 0.0% |
| a | 12 | 2.008× | 1.965× | 527.71 | 1036.80 | +9.31 | 2.130× | 7/12 | 0.0% |
| b | 12 | 2.066× | 1.971× | 550.15 | 1084.40 | +7.95 | 1.962× | 5/12 | 1.9% |
| channel-idle first | 12 | 1.995× | 1.915× | 545.08 | 1043.97 | +23.09 | 1.935× | 3/12 | 3.3% |
| duck first | 12 | 2.138× | 2.114× | 530.05 | 1120.33 | -30.11 | 2.223× | 9/12 | 0.0% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| Users by OS | 20.76 | 43.08 | 1.991× | -0.78 | 11/24 |
| Users by agent | 19.97 | 40.60 | 1.981× | -0.32 | 12/24 |
| Users by language | 21.80 | 50.24 | 2.328× | -3.31 | 19/24 |
| Users by campaign source | 9.16 | 13.02 | 1.372× | +2.65 | 2/24 |
| Top titles by users | 114.21 | 281.26 | 2.350× | -26.42 | 21/24 |
| Country and OS | 22.16 | 25.51 | 1.122× | +9.41 | 0/24 |
| Minor version and OS | 25.06 | 24.62 | 1.035× | +12.75 | 1/24 |
| Original URL and search engine | 99.96 | 152.55 | 1.512× | +23.68 | 5/24 |
| Distinct original URLs | 82.01 | 147.24 | 1.820× | +8.38 | 9/24 |
| Distinct titles | 70.62 | 119.93 | 1.695× | +10.66 | 7/24 |
| Distinct campaigns | 1.44 | 6.70 | 4.609× | -1.91 | 24/24 |
| Distinct client addresses | 11.78 | 33.58 | 2.746× | -5.01 | 21/24 |
| Referer contains www. | 33.56 | 103.80 | 3.347× | -18.34 | 22/24 |
| Original URL starts with https:// | 8.55 | 24.49 | 2.844× | -3.69 | 23/24 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-idle | 0.35 | 0.00 | 551.75 | 13.73 | 408.81 | 3310.59 | 546.59 | 0.00 |
| a | duck | 0.25 | 26.48 | 1266.86 | 50.05 | 1232.36 | 7081.58 | 856.69 | 0.00 |
| b | channel-idle | 0.31 | 0.00 | 658.49 | 10.94 | 408.80 | 3300.60 | 541.06 | 0.00 |
| b | duck | 0.20 | 25.92 | 1436.83 | 45.47 | 1343.01 | 6952.83 | 970.70 | 0.00 |

[Forward](sample48-live-adjacent-a.csv) · [Reverse](sample48-live-adjacent-b.csv) · [Protocol](sample48-live-adjacent-sample-open.txt) · [Verification](sample48-live-adjacent-evidence.sha256) · [Driver](../../vm/connected.sh)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [sample48-live-adjacent-a-load](sample48-live-adjacent-a-load.csv) | 190 | 165 | 1,782 | 6 | 26,195 | 27,586 | [Before](sample48-live-adjacent-a-load-start.txt) · [After](sample48-live-adjacent-a-load-end.txt) |
| [sample48-live-adjacent-b-load](sample48-live-adjacent-b-load.csv) | 224 | 317 | 1,079 | 7 | 39,566 | 38,942 | [Before](sample48-live-adjacent-b-load-start.txt) · [After](sample48-live-adjacent-b-load-end.txt) |
