# Reusing private record pages across changes of query

The Apple guest ran 14 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-advice`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 1.946× | 1.764× | 648.20 | 1143.37 | +76.52 | 1.765× | 4/12 | 0.932× | -92.78 | 2/6 |
| A | channel-advice | 1.796× | 1.804× | 633.89 | 1143.37 | +62.20 | 1.892× | 5/12 | 1.000× | +0.00 | 0/6 |
| A | channel-idle | 1.973× | 2.025× | 564.60 | 1143.37 | -7.09 | 2.051× | 7/12 | 1.084× | +104.16 | 4/6 |
| A | channel-busy | 1.683× | 1.726× | 662.41 | 1143.37 | +90.73 | 1.817× | 5/12 | 0.898× | -145.19 | 2/6 |
| A | channel-next | 2.038× | 2.028× | 563.65 | 1143.37 | -8.03 | 2.015× | 6/12 | 1.091× | +103.19 | 4/6 |
| B | v47 | 2.135× | 1.891× | 634.62 | 1199.95 | +34.65 | 1.840× | 5/12 | 1.030× | +34.82 | 3/6 |
| B | channel-advice | 1.877× | 1.923× | 623.99 | 1199.95 | +24.01 | 1.831× | 4/12 | 1.000× | +0.00 | 0/6 |
| B | channel-idle | 2.144× | 2.037× | 589.07 | 1199.95 | -10.91 | 2.054× | 7/12 | 1.128× | +147.12 | 5/6 |
| B | channel-busy | 1.654× | 1.588× | 755.50 | 1199.95 | +155.53 | 1.701× | 1/12 | 0.805× | -369.60 | 2/6 |
| B | channel-next | 2.110× | 2.051× | 584.97 | 1199.95 | -15.00 | 2.087× | 6/12 | 1.137× | +155.02 | 4/6 |
| Both | v47 | 2.022× | 1.813× | 635.92 | 1152.73 | +59.56 | 1.795× | 9/24 | 0.945× | -73.99 | 5/12 |
| Both | channel-advice | 1.773× | 1.865× | 618.09 | 1152.73 | +41.73 | 1.852× | 9/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-idle | 2.059× | 2.021× | 570.45 | 1152.73 | -5.91 | 2.054× | 14/24 | 1.112× | +136.69 | 9/12 |
| Both | channel-busy | 1.610× | 1.646× | 700.27 | 1152.73 | +123.90 | 1.727× | 6/24 | 0.898× | -145.19 | 4/12 |
| Both | channel-next | 2.102× | 2.048× | 562.83 | 1152.73 | -13.53 | 2.021× | 12/24 | 1.091× | +103.19 | 8/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 1233.79 | 1.000× | 8258.2 | 1307.6 | 0.0 | 290,358 | 1074.7 | — |
| duck | 2 | 1145.07 | 1.000× | 7621.7 | 1026.9 | 0.0 | 228,350 | 1051.6 | — |
| v47 | 1 | 647.98 | 1.855× | 4014.7 | 965.8 | 0.0 | 549,670 | — | — |
| v47 | 2 | 715.39 | 1.742× | 4488.8 | 1103.2 | 0.0 | 549,267 | — | — |
| channel-advice | 1 | 619.41 | 1.892× | 3771.0 | 754.2 | 0.0 | 367,289 | 341.3 | — |
| channel-advice | 2 | 669.59 | 1.563× | 4123.2 | 962.2 | 0.0 | 367,000 | 341.3 | 12.65 |
| channel-idle | 1 | 619.49 | 2.047× | 3967.2 | 774.4 | 0.0 | 367,258 | 341.3 | — |
| channel-idle | 2 | 566.74 | 2.058× | 3517.6 | 520.5 | 0.0 | 280,306 | 341.3 | 13.35 |
| channel-busy | 1 | 734.08 | 1.756× | 4760.5 | 995.5 | 0.0 | 354,984 | 341.2 | — |
| channel-busy | 2 | 845.50 | 1.701× | 5276.9 | 1699.7 | 0.0 | 354,038 | 341.3 | 12.60 |
| channel-next | 1 | 586.76 | 2.015× | 3812.9 | 685.0 | 0.0 | 355,032 | 341.2 | — |
| channel-next | 2 | 567.09 | 2.087× | 3545.9 | 544.1 | 0.0 | 267,740 | 341.2 | 12.90 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-advice | A | 1.091× | 1.082–1.100× | 4/6 | +103.19 | -111,704 | +0 | +0.0 |
| channel-advice | B | 1.137× | 1.050–1.225× | 4/6 | +155.02 | -111,828 | +0 | +0.0 |
| channel-advice | BOTH | 1.091× | 1.082–1.100× | 8/12 | +103.19 | -111,742 | +0 | +0.0 |
| channel-idle | A | 1.054× | 1.016–1.092× | 4/6 | +60.02 | -24,739 | +0 | +0.0 |
| channel-idle | B | 0.960× | 0.893–1.028× | 3/6 | -81.44 | -25,285 | +0 | +0.0 |
| channel-idle | BOTH | 1.022× | 1.016–1.028× | 7/12 | +23.59 | -25,220 | +0 | +0.0 |
| channel-busy | A | 1.304× | 1.173–1.435× | 5/6 | +322.92 | -85,288 | +0 | +0.0 |
| channel-busy | B | 1.425× | 1.282–1.569× | 5/6 | +555.60 | -87,142 | +0 | +0.0 |
| channel-busy | BOTH | 1.359× | 1.282–1.435× | 10/12 | +478.31 | -86,164 | +0 | +0.0 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-advice | channel-idle | channel-busy | channel-next |
|---|---:|---:|---:|---:|---:|---:|
| Users by OS | 49.49 | 19.62 | 25.81 | 22.69 | 28.88 | 20.38 |
| Users by agent | 44.57 | 19.93 | 21.28 | 22.57 | 24.02 | 20.57 |
| Users by language | 53.83 | 21.63 | 22.96 | 23.81 | 24.62 | 21.68 |
| Users by campaign source | 16.08 | 9.25 | 9.95 | 10.74 | 10.94 | 10.26 |
| Top titles by users | 352.25 | 145.58 | 139.28 | 144.11 | 157.01 | 138.01 |
| Country and OS | 26.42 | 19.54 | 22.67 | 22.71 | 26.03 | 20.14 |
| Minor version and OS | 27.04 | 27.52 | 26.41 | 23.96 | 29.01 | 27.60 |
| Original URL and search engine | 117.92 | 119.62 | 94.25 | 90.09 | 117.78 | 91.42 |
| Distinct original URLs | 107.82 | 91.84 | 67.41 | 62.00 | 76.95 | 65.67 |
| Distinct titles | 168.47 | 104.11 | 97.68 | 93.49 | 107.50 | 90.60 |
| Distinct campaigns | 8.84 | 2.05 | 2.00 | 1.93 | 2.15 | 1.97 |
| Distinct client addresses | 34.37 | 11.36 | 12.02 | 11.40 | 14.63 | 11.57 |
| Referer contains www. | 115.61 | 36.69 | 49.92 | 33.31 | 54.19 | 34.99 |
| Original URL starts with https:// | 30.01 | 7.18 | 26.45 | 7.62 | 26.57 | 7.96 |

[Drivers](residentOther48-drivers.sha256) · [Evidence](residentOther48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [residentOther48-a-load](residentOther48-a-load.csv) | 185 | 183 | 1,924 | 12 | 49,594 | 52,094 | [Before](residentOther48-a-load-start.txt) · [After](residentOther48-a-load-end.txt) |
| [residentOther48-b-load](residentOther48-b-load.csv) | 565 | 692 | 1,747 | 11 | 63,766 | 64,795 | [Before](residentOther48-b-load-start.txt) · [After](residentOther48-b-load-end.txt) |
