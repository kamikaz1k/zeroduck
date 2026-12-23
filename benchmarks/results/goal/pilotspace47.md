# Reopening the same query in a ZeroLang session

Diagnostic only. Each block starts one ZeroLang reader at a time. The first call includes launching it. Two further calls retain the argument list and, where eligible, anonymous pages used for string keys. Every call reopens the files, decodes the data and computes a new answer. Cleanup precedes the response. Shutdown releases the remaining memory before the next block. All responses match the original references. One eight-thread DuckDB process stays open per direction. The fresh-process v47 reader uses the original file output. Session times also include a pipe round trip and collecting the output.

There are five blocks per engine per query in each order. The second direction reverses both the queries and positions. All ordered pairs of different engines occur twice as adjacent blocks within a rotation. Repeat columns use both later calls in every block, 20 matched rounds. The three-call comparison sums the first call, both repeats and shutdown for each block. Ratios above 1 favor the listed reader. Medians include all measurements. These workloads are selected controls and do not enter release scores.

The fresh session releases its mappings for every query. Keys retains only the record area. Slots also retains the index and clears its full 128 MiB on eligible calls. Both reset new and abandoned record counts. None retain file mappings or decoded query state.


## session-fresh

First, repeat and shutdown times are milliseconds. A and B compare the repeats to the resident control in their respective orders. The last three columns show paired ratios over both orders.

| Workload | First | Repeat | Stop | A | B | vs v47 | vs DuckDB | Three calls vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| phrases8 | 28.33 | 28.82 | 0.15 | 1.000× | 1.000× |  0.987× | 1.27× | 1.28× |
| top8 | 32.62 | 32.66 | 0.16 | 1.000× | 1.000× |  1.008× | 1.22× | 1.25× |
| self-spread-group | 12.04 | 11.84 | 0.15 | 1.000× | 1.000× |  1.017× | 1.52× | 1.56× |

## session-keys

First, repeat and shutdown times are milliseconds. A and B compare the repeats to the resident control in their respective orders. The last three columns show paired ratios over both orders.

| Workload | First | Repeat | Stop | A | B | vs v47 | vs DuckDB | Three calls vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| phrases8 | 26.82 | 23.99 | 2.39 | 1.216× | 1.191× |  1.202× | 1.53× | 1.45× |
| top8 | 31.24 | 28.20 | 2.36 | 1.147× | 1.173× |  1.161× | 1.45× | 1.38× |
| self-spread-group | 12.25 | 12.02 | 0.17 | 0.946× | 0.975× |  1.011× | 1.51× | 1.48× |

## session-slots

First, repeat and shutdown times are milliseconds. A and B compare the repeats to the resident control in their respective orders. The last three columns show paired ratios over both orders.

| Workload | First | Repeat | Stop | A | B | vs v47 | vs DuckDB | Three calls vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| phrases8 | 47.31 | 23.69 | 6.52 | 1.217× | 1.235× |  1.220× | 1.55× | 1.08× |
| top8 | 53.39 | 27.55 | 6.37 | 1.147× | 1.170× |  1.187× | 1.48× | 1.08× |
| self-spread-group | 40.60 | 14.95 | 4.73 | 0.791× | 0.785× |  0.807× | 1.16× | 0.71× |

## Anonymous memory and guest CPU

Each cell lists the fresh session, retained keys and retained slots in that order. RSS is the resident process size after completion, in MiB. Guest page faults and aggregate kernel CPU time in milliseconds are cgroup deltas around the call, including other processes in the guest. Counters can update in batches. The table uses median repeat values.

| Workload | RSS MiB | Faults | Major | Kernel ms |
|---|---:|---:|---:|---:|
| phrases8 | 0.1 / 60.3 / 188.3 | 30,013.0 / 14,713.5 / 5,611.5 | 0.0 / 0.0 / 0.0 | 48.0 / 26.5 / 9.2 |
| top8 | 0.1 / 60.3 / 188.3 | 30,116.0 / 14,862.0 / 5,725.0 | 0.0 / 0.0 / 0.0 | 48.0 / 30.8 / 11.9 |
| self-spread-group | 0.1 / 0.1 / 128.1 | 1,743.5 / 1,734.0 / 1,519.5 | 0.0 / 0.0 / 0.0 | 4.7 / 2.4 / 5.1 |

[Order A](pilotspace47-a.csv) · [Order B](pilotspace47-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [pilotspace47-a-load](pilotspace47-a-load.csv) | 18 | 0 | 464 | 2 | 2,202 | 1,955 | [Before](pilotspace47-a-load-start.txt) · [After](pilotspace47-a-load-end.txt) |
| [pilotspace47-b-load](pilotspace47-b-load.csv) | 9 | 0 | 162 | 1 | 2,463 | 1,778 | [Before](pilotspace47-b-load-start.txt) · [After](pilotspace47-b-load-end.txt) |
