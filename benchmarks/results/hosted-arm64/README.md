# Direct Parquet reads on GitHub-hosted ARM64

[Run settings and verification](../../hosted/README.md) · [Dashboard](../../../PROGRESS.html#hosted) · [Original Apple VM results](../sql-compact/README.md)

25 December 2026 · ZeroDuck Shared · DuckDB 2.0.1 · Local Parquet after warmup

**The join panel cleared 2× on all four GitHub VMs. Neither single-table
panel cleared 2× on any VM by summed medians.** On the primary 18, the
released reader won 1,151 of 1,152 direct pairs and all 48 back-to-back
passes. Just one complete pass reached 2×.

| Workload | Median GitHub VM | VM range | Geometric mean¹ | Back-to-back¹ | Apple VM² |
|---|---:|---:|---:|---:|---:|
| 18 primary SQL cases | **1.90×** | 1.85–1.95× | 2.36× | 1.91× | 2.02× |
| 14 additional cases | **1.62×** | 1.53–1.69× | 1.76× | 1.61× | 1.52× |
| 18 aggregate joins | **2.54×** | 2.33–2.87× | 2.50× | — | 2.47× |

¹ Calculate each metric within each VM, then take the median of its four
values. The headline and range use the sums of per-query medians.
Back-to-back passes were measured only for the single-table workloads.

² The earlier Apple result pooled the timing samples for each query
before taking medians. Applying that method to GitHub yields **1.87×,
1.64× and 2.51×** respectively. The [dashboard](../../../PROGRESS.html#hosted)
shows both ways of combining the data. [Per-case timings and ratios](queries.csv)
include the two additional cases where DuckDB's median paired result was faster.

## How repeatable were the measurements?

| VM and raw measurements | CPU reported | Primary | Additional | Joins | Primary full passes | Primary time to save for 2× |
|---|---|---:|---:|---:|---:|---:|
| [Reference](reference/release/) | [Neoverse-N2](reference/machine.txt) | 1.946× | 1.694× | 2.720× | 1.970× | 129 ms · 2.7% |
| [A](a/release/) | [Neoverse-V3](a/machine.txt) | 1.847× | 1.528× | 2.351× | 1.825× | 300 ms · 7.7% |
| [B](b/release/) | [Neoverse-N2](b/machine.txt) | 1.916× | 1.687× | 2.866× | 1.950× | 213 ms · 4.2% |
| [C](c/release/) | [Neoverse-V3](c/machine.txt) | 1.875× | 1.544× | 2.330× | 1.863× | 234 ms · 6.2% |

Within a primary query block, typical timing variation fell from **17.4%
to 1.6%** for ZeroDuck and **11.5% to 1.9%** for DuckDB. We used the
[median absolute deviation relative to the median](../../hosted/README.md#recheck-the-saved-study)
of eight repetitions, then took the median across the 144 GitHub blocks
and, separately, the 72 Apple blocks. The Linux guest counters recorded
zero swap-ins, swap-outs and CPU steal ticks during all timing blocks.
They cannot rule out contention on the host. Some disk reads occurred,
particularly in the opening blocks, which include warmups.

The common runner label returned two CPU models. Both engines completed
the primary workload sooner on the V3 machines. DuckDB gained more.
The model groups also differed in starting query order, with the N2s
starting forward and the V3s starting in reverse. Every VM completed
both directions. This small sample cannot isolate the cause of the
between-machine variation. Use the range as a description of these runs.

Counting each case's median time once on each VM gives a median **1.84×**
for the 32 single-table cases. Including the joins gives **1.96×**
(1.88–2.03×). Those two calculations combine panels with different
data sizes and join setup. We did not measure a continuous 50-case pass.

## Same pooling method as the original report

| Workload | Pairs | ZeroDuck ms | DuckDB ms | Summed | Geometric | Faster | At least 2× |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary | 1,152 | 4,458.18 | 8,319.48 | 1.866× | 2.362× | 18/18 | 7/18 |
| Additional | 896 | 1,109.96 | 1,822.84 | 1.642× | 1.767× | 12/14 | 3/14 |
| Joins | 1,728 | 1,103.14 | 2,768.07 | 2.509× | 2.478× | 18/18 | 12/18 |

All 3,776 direct pairs and all 96 full-list pairs passed the answer
checks. ZeroDuck won all 48 passes on each single-table panel. None of
the 48 passes on the additional panel reached 2×.
An [independent DuckDB query](../../hosted/totals.sql)
reproduced all five aggregate rows from the timing CSVs. The
[audit tests](../../../tests/check_hosted.py) also rejected seven
deliberately altered records in temporary copies.

- **The URL substring scan still matters.** Q21 took 680 ms in ZeroDuck
  and 1,943 ms in DuckDB. This accounts for 32.7% of the primary time
  saved. Removing it lowers the pooled score from 1.87× to **1.69×**.
  Removing the eight short synthetic joins leaves **2.48×** on the
  longer ten joins.
- **The largest remaining time is in phrase processing.** Q6, Q13,
  Q14 and Q15 use `SearchPhrase` and account for 60.9% of the pooled
  ZeroDuck primary time. A hypothetical 10% time reduction across those
  four, with all other timings fixed, would yield 1.96–2.07× across
  the four VMs. This calculation does not identify a specific code change.
- **Two additional cases favored DuckDB.** Distinct users by campaign
  source scored 0.891× and grouping by user-agent minor version and OS scored
  0.996× by median paired speedup. The first lost on all four VMs.
  The second split two each. Its pooled time medians favor ZeroDuck,
  illustrating why a ratio of medians can differ from the median ratio.
- **Engine order mattered.** Within each VM, the primary score was
  0.07–0.08× higher in pairs starting with ZeroDuck. We alternated the
  order equally and kept both halves.

## Do worker settings explain it?

The released reader can use eight workers. DuckDB defaults to four
threads on these four-vCPU machines. To compare like settings, we
rotated three configurations on A, B and C and checked worker counts
outside timing on a scan and a join. These numbers use only those
three VMs, one N2 and two V3s. Each cell is the median VM speedup.

| ZeroDuck cap / DuckDB threads | Primary | Additional | Joins |
|---|---:|---:|---:|
| 8 / 4 · unmodified release | 1.875× | 1.544× | 2.351× |
| 4 / 4 · [four-worker control](../../hosted/control.sh) | 1.845× | 1.561× | 2.411× |
| 8 / 8 · original Apple settings on four vCPUs | 1.919× | 1.632× | 2.404× |

Reducing ZeroDuck's cap to four changed its primary time by −0.1%,
−2.6% and +2.0% on A, B and C. Join times were 2.6–4.4% lower in
those blocks. Forcing DuckDB to eight threads increased its observed
primary time by 1.2–3.1% and its additional time by 3.0–7.1%.
The two control configurations had half as many direct pairs and no
full lists. These are between-block observations. Keeping DuckDB at
its native four-thread default is the basis for the main comparison.

[A controls](a/) · [B controls](b/) · [C controls](c/) · [Rebuild and audit the tables](../../hosted/README.md#recheck-the-saved-study)

## What changed

The first benchmark ran in a Linux ARM64 guest on a Mac. This experiment
replays the same work in fresh GitHub Actions VMs. The operating system
family and instruction set stay the same. CPU model, vCPU count, RAM,
page cache, storage, kernel and any other activity on the physical host
can all change together.

The unmodified reader and DuckDB CLI have the original hashes. Both parse
and plan the same SQL and write CSV. Each ZeroDuck statement starts a
fresh process. DuckDB uses a resident CLI with prebound views for joins.
We exclude data preparation, warmups and result verification from the
timings. The 50 cases comprise 32 single-table statements and nine join
statements across 18 input combinations. Only the supported subset of
SQL and Parquet is covered.

## How to read the numbers

A ratio of 2× means ZeroDuck used half as much elapsed time as DuckDB.
**Summed** divides the two sums of per-query medians. **Geometric** uses
one median paired speedup per query and weights each equally. **Full
lists** time back-to-back query passes, one engine at a time. Per-VM
values expose variation that pooling all samples together can hide.

The [reference run](https://github.com/kamikaz1k/zeroduck/actions/runs/51722237110)
and [three repeats](https://github.com/kamikaz1k/zeroduck/actions/runs/51722940107)
use a four-vCPU VM budget. A separate [pilot](https://github.com/kamikaz1k/zeroduck/actions/runs/51721854229)
validated setup on eight ClickBench shards. The pilot does not contribute
any timing samples here.

## First VM

This is the first complete run, retained regardless of the later repeats.
All 200 Parquet hashes and answers matched. Across the primary panel
the reader won every one of the 288 timed pairs. Each back-to-back pass
landed between 1.949× and 1.988×. No pass reached 2×.

| Panel | Timed pairs | ZeroDuck ms | DuckDB ms | Summed | Geometric | Faster | At least 2× |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary SQL | 288 | 4,785.80 | 9,314.44 | 1.946× | 2.445× | 18/18 | 9/18 |
| Additional SQL | 224 | 1,206.25 | 2,043.26 | 1.694× | 1.842× | 13/14 | 5/14 |
| Aggregate joins | 432 | 1,149.14 | 3,125.22 | 2.720× | 2.647× | 18/18 | 12/18 |

[Reference machine](reference/machine.txt) · [Raw timing blocks](reference/release/) · [Actions artifact receipt](reference/artifact.json)
