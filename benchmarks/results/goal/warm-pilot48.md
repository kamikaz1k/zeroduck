# channel-idle and DuckDB 2.0.1 with both processes kept open

Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up once on the full 5 queries. Every call reopens its Parquet inputs. The connections retain their own memory. One list finishes before the other starts. The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. Including the warmup-to-first transition, all four transitions between lists occur equally. The first answer for every case matches the archived reference and every subsequent answer matches that output. Sorting tied output and comparing bytes occur outside the timer.

This experiment is separate from the command-line reader. Both processes occupy guest memory throughout, including when idle. Each measured call includes request transfer, work and reading the complete reply. The warmup, opening and closing are excluded from steady-state scores. Positive gaps are milliseconds above half DuckDB time. Median pass uses paired per-list totals. Summed uses independent per-case medians.

| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Both | 8 | 1.789× | 1.309× | 387.44 | 507.31 | +133.79 | 1.304× | 2/8 | 34.8% |
| a | 4 | 2.397× | 1.700× | 360.33 | 612.67 | +54.00 | 2.769× | 2/4 | 0.0% |
| b | 4 | 1.411× | 0.980× | 473.01 | 463.57 | +241.23 | 1.179× | 0/4 | 41.1% |
| channel-idle first | 4 | 1.641× | 1.157× | 406.71 | 470.72 | +171.35 | 1.304× | 0/4 | 34.8% |
| duck first | 4 | 2.144× | 1.470× | 425.04 | 624.90 | +112.59 | 2.397× | 2/4 | 0.0% |

## Per-query medians

| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |
|---|---:|---:|---:|---:|---:|
| Distinct original URLs | 113.22 | 116.12 | 1.188× | +55.16 | 1/8 |
| Original URL and search engine | 123.26 | 131.88 | 1.001× | +57.32 | 2/8 |
| Original URL starts with https:// | 8.58 | 30.08 | 3.690× | -6.46 | 7/8 |
| Users by language | 38.60 | 55.44 | 2.056× | +10.88 | 4/8 |
| Distinct titles | 103.78 | 173.79 | 2.032× | +16.88 | 4/8 |

## Process lifetime and resources

Open measures shell launch and connection setup. A process can still be initializing after this returns. DuckDB reports its thread count before warmup. The reader needs no configuration. RSS is the highest observed after any steady-state reply by either process. CPU, system time and reads are medians of whole-list sums for the guest cgroup.

| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| a | channel-idle | 0.46 | 0.00 | 1510.90 | 9.24 | 341.24 | 2519.05 | 406.09 | 0.00 |
| a | duck | 0.68 | 71.66 | 1548.37 | 38.44 | 995.91 | 5121.84 | 1202.27 | 0.00 |
| b | channel-idle | 3.52 | 0.00 | 314.33 | 59.43 | 341.27 | 3476.62 | 881.95 | 0.00 |
| b | duck | 6.17 | 171.47 | 2162.19 | 193.74 | 946.22 | 3161.70 | 405.25 | 0.00 |

[Forward](warm-pilot48-a.csv) · [Reverse](warm-pilot48-b.csv) · [Protocol](warm-pilot48-connected.txt) · [Verification](warm-pilot48-evidence.sha256) · [Driver](../../vm/connected.sh)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [warm-pilot48-a-load](warm-pilot48-a-load.csv) | 345 | 0 | 811 | 3 | 16,777 | 17,087 | [Before](warm-pilot48-a-load-start.txt) · [After](warm-pilot48-a-load-end.txt) |
| [warm-pilot48-b-load](warm-pilot48-b-load.csv) | 102 | 0 | 397 | 1 | 14,508 | 14,410 | [Before](warm-pilot48-b-load-start.txt) · [After](warm-pilot48-b-load-end.txt) |
