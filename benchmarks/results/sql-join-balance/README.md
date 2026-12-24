# Who makes better use of the workers?

[Interactive comparison](../../../PROGRESS.html#joinBalance) · [Measurement method](method.md) · [SQL](../../sql/joins/cases.tsv) · [Reproduce](../../sql/joins/balance/README.md) · [Full summary](summary.json)

The [buffered reader](../sql-promotion/README.md) is called **candidate**
in this archived comparison. **Current** refers to the bounded reader.
The [shared reader](../sql-compact/README.md) came later.

**DuckDB distributes CPU work more evenly than the previous ZeroDuck CLI. The buffered reader closes the utilization gap and distributes work even more evenly than DuckDB in this study.** Once both engines keep about 7.6 of eight CPUs busy, total CPU time explains practically the entire difference in elapsed time.

On the ten longer joins, [binaries without probes](plain-8/) used **7.66 busy CPUs for DuckDB and 7.67 for the candidate**. DuckDB took **1,612 ms** and **12,394 CPU-ms**. The candidate took **644 ms** and **4,940 CPU-ms**. That is 2.50× by summed query medians, with 60% less CPU time. On all 18 joins the respective times were 1,832 and 703 ms, or 2.60×. Those numbers include eight very short controls and should stay separate from the single-table benchmarks.

The **current reader** was the CLI at measurement time. **Decoder only** keeps the CLI's whole-file scheduler and reuses the faster Snappy decoder. The **candidate** also allows workers to split files at row groups for up to 16 paths and batches CSV output. These are warm local Parquet reads using DuckDB v2.0.1 on the same eight virtual CPUs, with SQL parsing, binding, planning, execution and output timed. DuckDB uses a resident CLI and ZeroDuck launches a process per statement.

## Work distribution

In the [instrumented run](profile-8/), a process clock and per-worker counters let us see where each engine spent its CPU budget.

| Ten longer joins | Time ms | CPU ms | Busy CPUs | Busiest vs mean | CPU variation | Fixed-work ceiling |
|---|---:|---:|---:|---:|---:|---:|
| DuckDB | 1,557 | 11,961 | 7.64 | +8.4% | 5.6% | 4.5% |
| Current | 1,061 | 6,374 | 6.03 | +30.0% | 24.4% | 24.6% |
| Decoder only | 797 | 4,775 | 6.02 | +30.2% | 23.8% | 24.8% |
| Candidate | 646 | 4,970 | 7.60 | +2.1% | 1.5% | 5.0% |

The time and CPU columns sum each query's median. Busy CPUs divide the total CPU time by total elapsed time across **all** calls. For each call compare the busiest query worker with the average, and separately calculate the coefficient of variation of worker CPU times. Both columns show the median across calls. A lower percentage means a more even split. The last column is the optimistic fraction of elapsed time recoverable by keeping every CPU busy for the same amount of work. Read it as a ceiling, never a forecast.

Across the middle half of the long calls, the busiest worker exceeded the average by 25–41% for the current reader, 5–16% for DuckDB and 1–5% for the candidate. DuckDB’s lead thread does additional work. Excluding it gives +6.2% among its seven other query workers. The candidate uses a separate parent, excluded from the load distribution and included in total CPU time. We measure time distribution, without assuming that every worker processed the same rows or got the same physical CPU. See [measurement details](method.md).

On the same instrumented calls, the **2.416× ratio in total CPU work** multiplied by a **0.995× ratio in utilization** gives **2.403× by total elapsed time**. Summed medians give 2.409×. The order of magnitude is stable across timing methods. Treat hundredths as descriptive of a run.

The [independent child-accounting run](usage-8/) collected full worker CPU times without changing worker code. The busiest worker exceeded its mean by 9.3% for DuckDB, 30.3% for the current reader and 1.8% for the candidate. The ordering held when counting the entire worker lifetime.

**This held query by query.** On both eight-CPU measurements DuckDB split work more evenly than the current reader on nine of the ten longer joins. The exception was the 100-file ClickBench scan, where even a whole-file queue has many opportunities to redistribute work. The candidate had a lower median busiest-worker excess on all ten in both measurements, even comparing with just DuckDB's seven non-lead workers. A tighter distribution does not guarantee higher CPU utilization. On the ten-file supplier total, candidate workers were within +0.9% at the top, yet the candidate used 7.31 busy CPUs to DuckDB's 7.75. Both the duration of serial phases and work outside the measured worker windows matter.

Four individual clocks on the short probes read zero and four whole-query totals were slightly below the sum of worker clocks. These discrepancies are [retained and quantified](method.md#clock-cross-check).

## Accounting for the difference

- **Whole-file work runs out unevenly.** Ten similar supplier shards land on eight workers. Two workers can need a second file while six sit idle. The current reader used about 5.3 busy CPUs. Holding the decoder fixed, row-group sharing plus buffering cut the total from 156.7 to 118.1 ms, about 25%. The worker finish spread fell from 67.7 to 1.3 ms. This query emits one row. The time between first and last finish overstates what could be saved, since useful work continues during that interval.
- **The loss on a missing key was real.** Inserting a hole in the supplier dimension took the current reader to 261 ms, behind DuckDB at 194 ms, even though it used less CPU. The candidate finished in 130 ms, keeping the missing-key check. This is one of four controls outside the 18.
- **Equal CPU time can buy different latencies.** The duplicate-key taxi join used 273.5 CPU-ms with the decoder alone and 273.6 CPU-ms in the candidate. Its median fell from 44.3 to 36.0 ms, a 19% improvement.
- **More parallelism can consume extra CPU.** In the uninstrumented 18, switching from the decoder alone to the candidate saved 16.9% elapsed time and consumed 4.8% more CPU time. On a saturated service with no other bottlenecks that CPU increase would imply about 4.6% fewer queries per CPU-hour. The two-client bursts below test four of these queries. Sustained throughput across the full 18 remains unmeasured.
- **Short probes and large outputs behave differently.** On the eight short probes, DuckDB used 5.94 CPUs and the candidate 4.20 in the instrumented run. Still, the candidate used only 245 CPU-ms versus 1,204 CPU-ms and finished in 59 versus 206 ms. For 131,072 sorted groups, 45 of 98 ms elapsed after the final worker marker. A fifth off that phase would save about 9 ms or 9% overall. The corresponding tail on the supplier total was 0.23 ms.

## Can scheduling alone get each join to 2×?

Here are all the candidate medians below 2× in the separate [run without probes](plain-8/). The first three are part of the 18. The last three are additional checks. Query-level timings vary between runs. For example, taxi grouped by a duplicate-key attribute falls just above 2× here and below 2× in the instrumented run.

| Join below 2× | Candidate ms | DuckDB ms | Time cut needed | Fixed-work ceiling | Minimum CPU cut |
|---|---:|---:|---:|---:|---:|
| Taxi · unique keys | 26.0 | 48.9 | 5.9% | 3.4% | 2.6% |
| Taxi · duplicate keys | 34.9 | 54.2 | 22.4% | 2.8% | 20.2% |
| Lineitem · by group | 129.0 | 223.7 | 13.3% | 1.5% | 12.0% |
| Random · 131,072 output groups | 94.4 | 153.4 | 18.8% | 53.6% | 0.0% |
| Random · 131,071 output groups | 93.9 | 136.1 | 27.5% | 54.7% | 0.0% |
| 100k suppliers · one key missing | 128.4 | 179.8 | 30.0% | 3.9% | 27.2% |

For each call, running for half of DuckDB's time is the target. At fixed CPU cost the lowest possible wall time is CPU time divided by eight. The same inequality holds for medians. The third percentage asks how much CPU time would still have to disappear even with perfect parallelism. Zero means that this bound alone leaves room. The parent phases on large outputs still require real work and may be difficult to parallelize.

The busiest-worker figure is **not** recoverable time. On the duplicate-key taxi query, filling every CPU slot falls far short of the required 22% elapsed-time saving. On grouped lineitem, at least 12% less CPU work is required even then. The [adaptive filter](../sql-join-profile/README.md#where-more-work-might-pay-off) cleared that hurdle in an earlier run and remains sensitive to key order.

## Do DuckDB's extra threads explain it?

The [helper-pool control](helpers-8/) rotated three resident DuckDB v2.0.1 sessions and an uninstrumented candidate, one query at a time. All were limited to eight guest CPUs. The DuckDB default in this guest was eight query threads **plus 32 asynchronous helpers**. Roughly 11% of total DuckDB CPU time ran on those helpers.

| Helper threads | Busy CPUs, ten longer joins | Busiest, ten longer joins | Time, ten longer joins | Time, all 18 | Candidate speedup, all 18 |
|---|---:|---:|---:|---:|---:|
| 32, default | 7.64 | +8.3% | 1,548 ms | 1,764 ms | 2.47× |
| 8 | 7.66 | +10.2% | 1,538 ms | 1,751 ms | 2.45× |
| 0 | 7.68 | +3.9% | 1,514 ms | 1,713 ms | 2.39× |

With no helpers, the sum of median per-query thread queue delays fell from **3,679 to 22 ms**. Wall time fell by only **51 ms**, or **2.9%** on the 18. Queue delays across waiting threads overlap with useful work and each other. Query order mattered, with 1.1% and 3.8% reductions in the two directions. The eight short probes saved 8% and the longer set saved 2.2%. These warm local-file numbers give no reason to assume the same effect on remote storage.

**The lead thread changes the interpretation.** With helpers disabled, the busiest of the seven non-lead DuckDB workers used just 1.6% more CPU than their average on the median long call. That is comparable to the candidate's 2.1%. On the 131,072-group output DuckDB's CLI thread was the busiest in **all 24 calls**. Its eight-way excess of 74.1% fell to 10.2% among the other seven. The corresponding ZeroDuck worker figure was 11.2%, excluding its separate parent. Counting the DuckDB coordinator as a worker makes the scan look less balanced than a comparison of the two worker pools suggests. These counters cannot identify the specific DuckDB operators each task executed.

## Scaling and shard sizes

Going from eight to four workers changes how the file boundaries line up. In the [four-worker profile](profile-4/) DuckDB kept 3.93 of four CPUs busy, the current reader 3.64, and the candidate 3.92. On the five twelve-file queries, moving from the decoder alone to the candidate cost 2.8% at four workers and saved 17.3% at eight. On the two ten-file SF10 supplier queries, the candidate saved 14–15% at four workers.

On four CPUs the current reader looks quite even on the median call (+2.4% versus DuckDB's +3.9%). The long, uneven supplier queries cost enough to reverse that comparison when weighting by query-worker CPU time (+8.75% versus +3.03%). This second measure sums the busiest worker's CPU time across calls and divides it by the sum of the worker means. The candidate measures +0.53% by median and +0.85% weighted.

### What extra cores actually buy

The [width test](scale/) rotates one, four and eight virtual CPUs in each round and uses the binaries without markers. A speedup compares each reader against itself. The CPU cost column compares the sum of median CPU times at eight versus one. These are separate measurements from the worker probes above.

| Ten longer joins | 1 CPU ms | 4 CPU ms | 8 CPU ms | 1→8 speedup | 4→8 speedup | CPU cost change 1→8 |
|---|---:|---:|---:|---:|---:|---:|
| DuckDB | 9,221 | 2,553 | 1,897 | 4.86× | 1.35× | +56.1% |
| Current | 5,221 | 1,483 | 1,124 | 4.65× | 1.32× | +29.0% |
| Decoder only | 3,831 | 1,089 | 790 | 4.85× | 1.38× | +23.3% |
| Candidate | 3,833 | 1,018 | 691 | 5.55× | 1.47× | +37.9% |

The candidate reached 69% of ideal eightfold speedup on these ten queries, versus 61% for DuckDB. In the two orders separately, its speedups were 5.45× and 5.27× compared with 4.89× and 4.89× for DuckDB. The aggregate direction holds. The eight short controls show the opposite, with 2.76× for the candidate and 4.27× for DuckDB. The pooled median of a query can fall at a different point than either order's median, so ratios of summed medians need not sit between the two order ratios.

DuckDB gained more from extra CPUs on the 100-file ClickBench join in both orders. Its combined speedup was 5.52× versus 4.77× for the candidate. The latter still finished in 97 ms versus 261 ms at eight CPUs. On the 100,000-group supplier result, the combined ratios were 3.35× versus 2.92×. On that result the scaling winner flipped across orders. The individual orders were 2.91× versus 3.16× and 3.44× versus 2.79×. Treat that ordering as inconclusive.

These measurements show why occupancy alone cannot establish scaling. Total CPU cost rose as the pool grew. This can reflect additional work, memory stalls or changing CPU speed in the guest. No hardware performance counters were available to separate these effects. The host swapped out 573.9 MiB during the reverse order. Each engine and width appeared in every timing position across the two orders.

### When extra workers slow a query down

The two random-key outputs showed a repeatable exception. The candidate with four workers beat eight in all 24 matched comparisons. With 131,072 groups it took 76.0 ms versus 99.4 ms and used 169 versus 395 CPU-ms. Excluding one key gave 78.7 ms versus 93.3 ms and 170 versus 345 CPU-ms. That is **16–24% less time and 51–57% less CPU**. DuckDB favored eight over four in 20 of those 24 pairs. On the same random inputs grouped into 98 outputs, eight candidate workers were slightly faster, 8.6 versus 9.3 ms.

The [90 separate counter checks](method.md#counting-the-group-records-actually-sent-to-the-parent) give a concrete explanation. Each worker has [private group state](../../../engine/MEMORY.md#join-grouped-by-an-independent-attribute). It hands one 64-byte record per occupied non-NULL group to the parent, which combines matching keys and sorts the result. These are medians of the total records per query. Fractional counts come from the two middle repetitions.

| Grouped result | 1 worker | 4 workers | 8 workers | 8-worker record payload |
|---|---:|---:|---:|---:|
| Random · 98 groups, one NULL | 97 | 388 | 776 | 48.5 KiB |
| Random · 131,072 keys | 131,072 | 524,053.5 | 1,022,613.5 | 62.4 MiB |
| Random · 131,071 keys | 131,071 | 524,081 | 1,014,333 | 61.9 MiB |
| Supplier · 25 nations | 25 | 100 | 200 | 12.5 KiB |
| Supplier · 100,000 keys | 100,000 | 400,000 | 800,000 | 48.8 MiB |

On the 131,072-key case, the parent saw **7.8 partial records per output key** at eight workers. This grows initialization, publication and merge work. The payload column excludes private storage, the pointer list and reserved NULL slots. It is neither a physical memory measurement nor a count of bytes read from Parquet.

The 100,000-key supplier counterexample produced eight partials per key too, but has roughly 600 input rows per group instead of 32. Eight workers beat four in ten of 12 pairs, taking 356 versus 452 ms by median. The shrinkage of the scan phase can justify the extra work. The number of output groups alone cannot choose a worker count.

### Same eight CPUs, different numbers of workers

This [seven-query control](caps-8/) holds the CPU mask fixed. The three ZeroDuck columns vary just the candidate worker count. DuckDB always has eight query threads.

| All eight CPUs available | DuckDB ms | 2 workers ms | 4 workers ms | 8 workers ms | 4 vs 8, time saved |
|---|---:|---:|---:|---:|---:|
| 131,072 keys · random by group | 31.7 | 12.9 | 9.2 | 8.5 | -8.5% |
| Random · 131,072 output groups | 152.3 | 78.4 | 79.1 | 99.1 | +20.1% |
| Ordered · 131,072 keys | 108.6 | 70.5 | 65.2 | 79.7 | +18.2% |
| Random · 131,071 output groups | 140.4 | 76.7 | 78.1 | 95.8 | +18.5% |
| Random · 131,072 keys, LIMIT 1 | 97.0 | 62.6 | 66.2 | 81.0 | +18.2% |
| TPC-H · 100k by nation | 391.6 | 358.1 | 191.3 | 119.4 | -60.3% |
| Suppliers · 100,000 output groups | 1106.5 | 586.1 | 384.9 | 335.1 | -14.9% |

The four 131,071–131,072-key output and limit controls saved **18–20% elapsed time and 52–56% CPU** with four workers. Four won 89 of 96 pairs against eight, including all 48 on the two full random-key outputs. This held on sorted input and when returning only the first group. Reducing the bytes written cannot by itself explain the result. Two workers were close on random keys, yet slower than four on ordered keys.

The small attribute result went the other way. Four workers took 8.5% longer than eight. On the much larger supplier input they took 14.9% longer grouped by key and 60.3% longer grouped by nation. For similar 4.2-million-row, high-cardinality joins, four workers offer a realistic 15–20% time saving versus eight. A global limit would penalize the larger scans. Reducing the number of duplicate partial records is the opportunity these results point to. The 15–20% estimate is for changing the worker count, with no prediction for an untested merge algorithm.

### Does the file count tell us when to share work?

The [eight-worker](layout-8/) and [four-worker](layout-4/) sweeps hold the SQL, dimension, decoder and output implementation fixed for this comparison. The relative change is **time saved** by switching from whole files to shared row groups. Positive is faster. "Predicted idle" uses only the order and number of row groups per file. Each large file has 49 groups and roughly 6 million rows, each small file five groups and roughly 600,000 rows.

| Layout | Files | Predicted idle, 8 | Share gain, 8 | Predicted idle, 4 | Share gain, 4 |
|---|---:|---:|---:|---:|---:|
| equal8 | 8 | 0% | +5.6% | 0% | +0.4% |
| equal9 | 9 | 44% | +30.9% | 25% | +23.7% |
| equal10 | 10 | 38% | -1.8% | 17% | +15.3% |
| large1 | 10 | 76% | +69.5% | 52% | +52.1% |
| large2-first | 10 | 65% | +57.3% | 30% | +35.4% |
| large2-last | 10 | 68% | +57.6% | 42% | +39.4% |
| split16-front | 16 | 0% | -2.0% | 0% | -0.9% |
| split16-back | 16 | 0% | +5.8% | 0% | -7.5% |
| split16-mixed | 16 | 16% | +19.1% | 8% | +4.1% |
| balanced17 | 17 | 7% | -6.2% | 3% | +3.3% |
| uneven17 | 17 | 39% | +30.5% | 18% | +15.8% |
| split20-front | 20 | 31% | +29.6% | 8% | +7.0% |
| split20-back | 20 | 34% | +27.3% | 14% | +15.8% |

- With one large file plus nine small files, sharing won **all 16 pairs at each width**. At eight CPUs it took 21.6 ms versus 71.0 ms while consuming 14% more CPU. Files alone used 1.72 busy CPUs. DuckDB took 48.8 ms. At four CPUs sharing took 34.9 ms versus 72.8 ms.
- The two 17-file layouts demonstrate the weakness of a hard cutoff. With nine large files, sharing saved 30.5% on eight CPUs and 15.8% on four. With eight large files, it cost 6.2% on eight CPUs and saved 3.3% on four.
- On ten equal files, the first eight-worker comparison was noisy. Median elapsed times favored files by 1.8%, while the median of paired ratios favored sharing by 22.6% in time saved. Sharing won ten of 16 pairs. The host swapped out 249.5 MiB over the reverse order. The swap observation is system-wide and does not identify which query was affected.

A fixed [20% projected-idle rule](method.md#forecasting-file-imbalance) was specified before these runs. In an offline replay we select one of the two measured medians for each layout. The rule saved 8.6% versus the 16-file cutoff on the initial eight-CPU sweep, cost 1.4% on four CPUs and cost 0.5% on the [earlier 32 small layouts](../sql-join-profile/layout/). These projections assume free metadata. This limits the case for changing the default on the basis of file sizes alone.

In the [eight-CPU repeat](layout-repeat/) there was no host swap-out. Ten equal files now favored sharing in all 16 pairs, 113.8 versus 147.3 ms (22.8% saved). This agrees with the original paired estimate. The two 17-file layouts again diverged, a 4.7% loss on the balanced layout and a 25.9% saving on the uneven one. The projected-idle rule saved 4.9% across the 13 layouts versus the 16-file rule in this repeat. The benefit held on these eight-CPU layouts but did not transfer to the other two panels.

## When two queries compete

We gave two simultaneous clients the same warm files and the same query, twice each. The four statements covered duplicate-key taxi, grouped lineitem, ClickBench and the ten-file supplier total. Rates are **answers per second during bursts**, calculated from the summed median time to finish all 16 answers. Each column uses the same eight-CPU guest. The last column combines the change in worker count and placement.

| Four queries, two clients | Both use 8 | Both use 4 | Separate sets of 4 | Change, separate vs 8 |
|---|---:|---:|---:|---:|
| DuckDB | 3.87 | 4.20 | 4.05 | +4.5% |
| Current | 7.48 | 7.59 | 7.63 | +2.0% |
| Decoder only | 10.02 | 10.26 | 10.01 | -0.1% |
| Candidate | 10.28 | 10.62 | 10.77 | +4.8% |

**The worker budget mattered more than pinning.** Giving each client four workers instead of eight raised throughput by 8.3% for DuckDB and 3.3% for the candidate. Both orders favored four, by 5.3% and 1.5% for DuckDB, and 1.1% and 7.6% for the candidate. The pooled ratios use the medians of all rounds for each statement. The two per-order ratios use only six rounds each.

Clients finished more closely together with four workers each. The median gap between finishes as a share of the time for both clients fell from **5.1% to 1.8%** for DuckDB and **5.3% to 1.3%** for the candidate. Giving each client its own four guest CPUs brought those to 1.2% and 1.1%. Median start gaps were below 0.03 ms. This measures completion times for identical work. It cannot establish how the clients would fare if one submitted a more expensive request.

**Pinning alone changed candidate throughput by +1.4% and DuckDB by −3.6%**, compared with four workers free to run anywhere in the guest. The two orders gave +9.0% and −2.8% for the candidate, and −4.1% and −3.1% for DuckDB. Host load and memory pressure changed during this run. The CPU sets refer to virtual CPUs, so this does not test physical cache placement.

On these same four queries with [one client](plain-8/), switching from decoder reuse to the candidate reduced 431 ms to 356 ms (17.3%) at a cost of 1.9% more CPU time. At equal occupancy, that cost alone would imply 1.8% fewer answers per CPU-hour on this mix. The full 18-query estimate was 4.6% fewer.

The CPU-capacity estimates did **not** predict the four-query burst outcome. With eight workers per client, the candidate used 4.7% more CPU time than decoder reuse alone, yet kept 7.82 CPUs busy versus 7.33. Burst throughput rose 2.6% overall. The two orders gave −3.0% and +3.0%. The CPU-hour estimate assumes equal occupancy and a saturated service. The measured bursts do not satisfy those assumptions.

## Where to spend effort

1. **Start with decoder reuse.** In the 18-join run without probes that one branch saved 25.6% against the current CLI. The [prior decoder trial](../sql-join-profile/decoder-only/) saved 26.2%. It also saves CPU time, without requiring a scheduling threshold.
2. **Share row groups when files leave workers idle.** On the 18 joins the tested candidate saved another 16.9% versus just the decoder at eight workers, including the effect of its output buffer. The four-CPU profile saved 4.6% on the 18. Use the layout results above to estimate other file mixes. The gains combine multiplicatively.
3. **For already balanced scans, expect about 0–2% from further balancing.** This is a planning estimate. The summed worker finish spread on the ten longer candidate queries was 13.7 ms out of 646 ms and only part of that interval was idle. Even perfect use of all eight CPUs at fixed cost would cut the pooled time by at most 5.0% on this set. The same ceiling is 4.5% for DuckDB.
4. **For grouped filters, the tested adaptive loop has more headroom.** The [separate filter experiment](../sql-join-profile/README.md#where-more-work-might-pay-off) saved about 38% on grouped lineitem and 4% across the 18. It cost 1–5% on ordered keys. Keep this experimental while checking clustered keys.
5. **Duplicate-key lookup is worth a bounded experiment.** Probes and measure updates account for [74% of worker samples](../sql-join-profile/README.md#where-more-work-might-pay-off) on the duplicate taxi scan. If those phases take 10–20% less time, the optimistic query gain is roughly 7–15%, about 3–5 ms and under 1% across this whole suite. This is a sensitivity calculation. Duplicate multiplicities and NULLs still have to match.
6. **For high-cardinality results, focus on the parent after the scan.** A 20% cut to the remaining tail would save about 9% on the 131,072-group case. A similar change to the supplier total would save less than 0.1%. These are what-if estimates, without a new implementation.
7. **For two equally active clients, start with four workers each on this eight-CPU guest.** I would budget 0–5% more candidate throughput than using eight per client, with a finish gap around 1–2% instead of 5%. The measured throughput gain was 3.3%. For pinning alone I would budget 0–2% at best and allow for a regression. The two orders disagreed on the direction.

## Evidence and limitations

**17,088 timed SQL calls**, plus warm-ups and 90 separate checks on the number of partial groups. The [offline audit](../../sql/joins/balance/report.py) checks the raw timings, run order, input identities and answer digests.

| Run | Timed calls | Median host load | Host swap in / out MiB |
|---|---:|---:|---:|
| [profile-8](profile-8/) | 2,112 | 21.9 · 21.4 | 163.0 / 0.0 |
| [helpers-8](helpers-8/) | 2,112 | 26.4 · 20.3 | 123.8 / 0.0 |
| [plain-8](plain-8/) | 1,408 | 29.5 · 29.0 | 57.4 / 0.0 |
| [profile-4](profile-4/) | 1,408 | 18.1 · 21.6 | 36.0 / 0.0 |
| [usage-8](usage-8/) | 1,408 | 16.1 · 23.2 | 47.3 / 0.0 |
| [layout-8](layout-8/) | 832 | 28.7 · 28.8 | 435.0 / 249.5 |
| [layout-4](layout-4/) | 832 | 17.5 · 11.8 | 24.4 / 0.0 |
| [caps-8](caps-8/) | 672 | 26.0 · 26.9 | 37.3 / 23.3 |
| [layout-repeat](layout-repeat/) | 832 | 19.7 · 35.7 | 80.3 / 0.0 |
| [scale](scale/) | 3,168 | 11.1 · 14.2 | 360.9 / 573.9 |
| [burst](burst/) | 2,304 | 22.3 · 36.0 | 192.0 / 272.5 |

Work stayed on one eight-vCPU Linux ARM64 guest on a ten-CPU Apple host with other work running. Host load is the median one-minute load average per direction. Swap counts are system-wide over both directions. No completed run or observation was filtered by timing. The initial reverse helper script changed on disk during the run and failed its completion check. The archive uses a complete rerun of that order. Every recorded SQL result was checked against the reference. These tests give differential evidence. The whole-reader correctness proof remains open.

This study left the CLI unchanged at measurement time. The [later default change](../sql-promotion/README.md) includes a fresh single-table comparison. The [optimization study](../sql-join-profile/README.md#how-much-each-change-bought) describes the individual changes. These measurements establish no general speedup for arbitrary SQL, storage or hardware.
