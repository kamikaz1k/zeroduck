# Direct analytical reads from Parquet

The [plan](../../../PLAN.md) sets a 2× DuckDB objective. Each query has
equal weight in the geometric mean. The ratio of summed medians captures
the cost of running each query once. The most expensive queries can
dominate that second measure. A suite result does not guarantee the
same speedup for any individual query or for arbitrary SQL.

## Local decision

**Keep v47 installed.** On a single Apple Silicon Mac, this ZeroLang
reader beat DuckDB 2.0.1 on all 18 individually timed query medians.
It cleared 2× on 13 of those 18 and reached [2.13× summed](v47-pooled-expanded.md).
That does not establish a 2× replacement for a changing queue of queries.
On back-to-back lists the installed CLI cleared 2× on 78 of 168 passes
of the same 18 and 42 of 204 passes of 14 other queries.

The tests share an eight-vCPU Linux ARM64 guest, 5 GiB of memory and
local Parquet files. Experiments used the same machine repeatedly.
In the [load comparison](orders48.md), the unchanged reader took 4.95 s
in the lower-load group and 5.68 s in the higher-load group on the 18.
The median of the per-order speedups nonetheless rose from 1.86× to
2.06×. The comparison pools different times of day, cache states and
other readers. It cannot assign the difference to any one application.

Use the [three example commands](../../../README.md#which-reader-to-use)
to try v47, the optional CLI and a session for a single trusted client.
The optional CLI uses direct offsets for groups, compact reducer slots
and prefetch. It beat v47 on [35 of 48 passes](target48.md) of the 18
and [27 of 48](transfer48.md) of the other 14. Keep both alternatives
experimental. A useful next test would keep the binaries fixed and
change the hardware and workload before resuming local tuning.

## Whole workloads and reader lifetime

The [dashboard](../../../PROGRESS.html#reuse) separates repeated queries,
back-to-back lists and changing requests. A complete pass adds the measured
times for a whole list. The median pass gives the middle paired speedup
over those actual lists. Summed times use a separate median per query.

| Workload and startup | Passes | Summed | Median pass | At 2× |
|---|---:|---:|---:|---:|
| [18 queries, one v47 process per query](distance48.md) | 168 | 1.96× | 1.98× | 78 |
| [Other 14, one v47 process per query](distance48.md) | 204 | 1.69× | 1.71× | 42 |
| [18 queries, one process per two lists with key storage reuse](session-pool48.md) | 120 | 2.38× | 2.52× | 85 |
| [Other 14, one process per two lists with key storage reuse](session-pool48.md) | 96 | 2.06× | 2.05× | 55 |

The first pair pools v47 from all three-engine CLI rotations. The second
pair uses separate experiments with six participants. Compare against the
v47 controls in [those same runs](session-pool48.md) to estimate the effect
of reuse. The 18-query summed times were almost identical, while reuse
cut 72 ms from the other 14. Dropping a single study brought the latter
summed result as low as 1.975×. The [host activity report](orders48.md)
shows how ratios and absolute elapsed time can move in opposite directions.

Every pass reopens the Parquet inputs. The session reader reuses space
for **key bytes**, and recomputes all answers. It can retain old data.
Use one trusted caller. The [four-request example](../../../examples/session.sh)
shows the transport. The [session smoke test](frozen-example.log) checks
a small file and includes tied grouped counts. The [CLI checks](frozen-cli.log)
cover the packed layout, both CLI choices and rejected inputs.

## Both engines open

Each engine ran a full warmup, then 12 forward and 12 reverse lists.
Both processes stayed open for a direction. Startup and shutdown are
separate. Each row has its own DuckDB comparison. Use the [paired
two-pass studies](session-pool48.md) above to estimate the effect of
reuse relative to the CLI. The DuckDB times below also changed between
trials, so comparing the two ratios alone would overstate some gains.

| Workload and reader | ZeroLang ms | DuckDB ms | Summed | Median pass | At 2× |
|---|---:|---:|---:|---:|---:|
| [18 · release pages](open-full48.md) | 4374.62 | 8884.56 | 2.031× | 2.142× | 13/24 |
| [18 · reuse records](warm-expanded48.md) | 5037.57 | 9805.98 | 1.947× | 1.994× | 12/24 |
| [Other 14 · release pages](open-other48.md) | 595.73 | 1011.98 | 1.699× | 1.637× | 6/24 |
| [Other 14 · reuse records](warm-other48.md) | 575.54 | 1145.42 | 1.990× | 2.162× | 14/24 |

On the 18 with reuse, summed speedup was 2.295× in the rounds where
ZeroLang ran first and 1.720× where DuckDB ran first. Each order has
12 passes. The reported totals include all 24. The difference between
orders is large enough to change which side of 2× the reader lands on.

The [failed warmup](connection-labels48.md) caught a benchmark label
collision. All 18 original ZeroLang answers matched in sequence. The
corrected runs start with fresh warmups. No measured timings came from
the incomplete run. The [dashboard](../../../PROGRESS.html#connections)
shows all passes, including the slower order.

## What changed the decision

* **Keep the faster paths optional.** The [two extra file lists](sample48.md)
  gave the experimental CLI 17 wins over v47 on adjacent shards and 12 on
  spaced shards out of 24 passes each. Both sets have 8 million rows.
  The paired speedup against DuckDB for grouping by original URL and
  search engine changed from 1.166× to 0.889×. Filtering referrers with
  `contains` held up much better at 2.983× and 3.575×.
* **Be selective about reuse.** Reusing key records saved time on the
  other 14 in the two-pass trials. Retaining a [grouped DISTINCT log](log-changes48.md)
  prevented about 92,000 minor faults per 18-query pass. It also kept
  about 339 MiB more memory, increased reads by 417 MiB and lost 9 of
  12 sessions to plain record reuse.
* **Keep the timing controls.** Across 24 matched passes, [two identical
  copies of v47](controllists47.md) scored 1.942× and 2.077× summed
  against the same DuckDB timings. They shared a digest in the [forward
  log](controllists47-a.log) and the [reverse log](controllists47-b.log).
  A small change crossing 2× on this machine needs independent confirmation.

## Two further file lists

We recorded the [command-line binaries](sample48-selection.json) and
[session reader](sample48-open-selection.json) before the first timing
on these lists. Both run the same other 14 queries. The first list uses
shards 61–68, the second 5, 16, 27, 38, 49, 60, 71 and 82. Neither shares
a file with shards 92–99. All were part of the 100-shard ClickBench runs.
These tests check different file lists on one host. A separate dataset
and machine are still needed to measure portability.

| Files and reader | Summed | Median pass | At 2× |
|---|---:|---:|---:|
| [Adjacent · v47 CLI](sample48.md) | 1.547× | 1.528× | 2/24 |
| [Adjacent · opt-in CLI](sample48.md) | 1.690× | 1.739× | 4/24 |
| [Adjacent · session](sample48-live-adjacent.md) | 1.971× | 2.052× | 12/24 |
| [Spaced · v47 CLI](sample48.md) | 1.883× | 1.863× | 6/24 |
| [Spaced · opt-in CLI](sample48.md) | 1.851× | 1.866× | 9/24 |
| [Spaced · session](sample48-live-spaced.md) | 1.859× | 1.890× | 7/24 |

With both processes open, the session reader reached 2× in 12 of 24
passes on adjacent files and seven on spaced files. The referrer filter
reached 3.347× and 3.569× on paired medians. Grouping by original URL and
search engine changed from 1.512× to 0.812×. Maximum observed resident
memory after replies changed from 409 MiB to 159 MiB despite equal row
counts. Changes in the files and host conditions can both affect elapsed
time.

The two CLIs ran in the same rotations. The session ran separately with
both engines open. The checks compare file digests, cardinalities and
answers. A tied top ten must include all winners above the cutoff and
exactly ten distinct eligible pairs. No result here contributes to the
original scores or to reader selection. [See all six comparisons](../../../PROGRESS.html#validation).

### Evidence checks

Both the [release layout tests](consolidated-layout.log) and the
[experimental reader checks](consolidated-trials.log) passed. The
three selected images matched their recorded digests and each passed
the nine-region decoder check. The layout test also rejected the old
overlapping layout and the wrong allocation path for each image.

Run these from the project root with the recorded binaries and raw data
present. They check earlier runs without launching new benchmarks.

```sh
.venv/bin/python benchmarks/vm/sample_open.py sample48-live --selection sample48 --audit
.venv/bin/python tests/check_connected_names.py open-full48 warm-expanded48
.venv/bin/python tests/check_progress.py
```

## Release measurements

The [history](history.md) covers the earlier prototypes as well as all
reader versions from v1. The [v47 local audit](v47-local-audit.md),
[predeclared repeat](v47-repeat-audit.md) and
[third campaign](v47-third-audit.md) cover two panels on the Apple Linux guest.
The core still includes all 14 original queries. The expanded panel adds
four reports once each. Every query uses direct Parquet input, eight
cores, the same CLI and a monotonic timer. Each panel runs in both orders.

| Panel | Paired rounds | Faster | At least 2× | Geometric | Summed |
|---|---:|---:|---:|---:|---:|
| [v44 core](v44-direct.md) | 20 | 14/14 | 12/14 | 2.91× | 2.15× |
| [v45 core](v45-direct.md) | 20 | 14/14 | 10/14 | 2.84× | 1.93× |
| [v46 core](v46-direct.md) | 20 | 14/14 | 11/14 | 2.77× | 2.30× |
| [v47 core](v47-direct.md) | 20 | 14/14 | 11/14 | 3.00× | 2.51× |
| [v47 core repeat](v47-repeat-direct.md) | 20 | 14/14 | 9/14 | 2.84× | 1.68× |
| [v47 core third run](v47-third-direct.md) | 20 | 14/14 | 11/14 | 3.03× | 2.48× |
| [v47 core pooled](v47-pooled-direct.md) | 60 | 14/14 | 11/14 | 2.98× | 2.35× |
| [v43 expanded](v43-expanded.md) | 8 | 14/18 | 12/18 | 1.98× | 1.11× |
| [v44 expanded](v44-expanded.md) | 16 | 17/18 | 12/18 | 2.41× | 1.62× |
| [v45 expanded](v45-expanded.md) | 16 | 18/18 | 12/18 | 2.53× | 1.62× |
| [v46 expanded](v46-expanded.md) | 16 | 18/18 | 12/18 | 2.47× | 1.99× |
| [v47 expanded](v47-expanded.md) | 16 | 18/18 | 13/18 | 2.75× | 2.18× |
| [v47 expanded repeat](v47-repeat-expanded.md) | 16 | 18/18 | 12/18 | 2.67× | 2.04× |
| [v47 expanded third run](v47-third-expanded.md) | 16 | 18/18 | 14/18 | 2.72× | 2.23× |
| [v47 expanded pooled](v47-pooled-expanded.md) | 48 | 18/18 | 13/18 | 2.70× | 2.13× |

**v47 reached 2× by both summaries on all three expanded runs.**
It did so twice on the core. The [repeated expanded run](v47-repeat-expanded.md)
still had six misses. The largest were Q13, Q15, Q9 and Q6. The core
repeat lost 503 ms against half of DuckDB's summed time despite every
paired median favoring v47. The [pooled report](v47-pooled.md)
recomputes medians from 1,704 pairs, preserving all three campaigns and
their host load measurements.

### Running queries back to back

The dashboard shows a separate [complete-pass comparison](distance48.md).
Each engine executes the whole list once before switching. Divide DuckDB
time by ZeroLang time within that round and take the median over rounds.
The separate 14 queries exercise different columns on shards 92–99.
They are distinct from the original 14 inside the 18-query release panel.

With direct offsets, a four-byte reduction index and a second prefetch,
the experimental reader reached [2.349× by median pass on the 18](target48.md)
and [1.735× on the other 14](transfer48.md), with 48 paired passes each.
The comparison includes v47 in the same rounds. When each reader ran
alone against DuckDB, the same experiment measured [2.282× on the 18](solo48.md)
and [1.604× on the other 14](standalone48.md). The two protocols put
different pressure on file cache and memory. Keep their totals separate.

With [four, six and eight workers](crew48.md) the eight-worker reader
finished both panels fastest. Six workers used less CPU, but elapsed time
rose by 16% on the main set and 14% on the other set. The eight-thread
DuckDB reference stays fixed for the decision.

In the [complete sweeps](sweep47.md), each engine ran all 18 queries
before switching. The median speedup of the 12 complete passes was
2.33×. Eight passes reached 2×. The sum of query medians was 3.494 s
for ZeroLang and 7.798 s for DuckDB, a ratio of 2.23×. The same
measure gave 2.42× for the first 14 and 1.99× for the additional four.
All 216 measured answers matched, with reads allowed between queries.
This checks a mixed workload with different cache reuse. These numbers
stay separate from the back-to-back query measurements.

The [same workload with CPU and memory counters](press47.md) met the
goal on five of 12 complete passes. The median of the actual passes
was 1.93×. Summing individual medians gave 2.08× (4,270 vs 8,903 ms).
Slow calls can occur on different queries across passes. A per-query
median can therefore miss time that accumulates during one real pass.
The [dashboard](../../../PROGRESS.html#queries) shows each of the 24
passes under **In sequence**, with the two experiments kept separate.

The slowest Q6 had no guest block reads. It spent 6,894 ms in guest
user mode and 1,509 ms in the kernel, summed across workers. It had
193,924 faults, within four of the median. On Q9 the slowest call read
215 MB, reclaimed 198,187 pages and had 4,745 ms of kernel time.
Q15 slowed to 1,640 ms on ZeroLang and 3,358 ms on DuckDB in different
passes with modest block reads. The guest did not expose pressure
stall counters. Read-ahead alone cannot account for all these changes.

An [independent arithmetic check](work47.md#fixed-work-around-each-call)
bracketed 192 measured queries with a verified loop on eight CPUs.
All 3,072 timed sums were correct. Higher probe costs usually accompanied
slower queries for both engines. They captured only part of the changes.
Between the fastest and slowest ZeroLang Q13, the median probe CPU time
went from 1.41 to 1.58 ms while the query went from 243 to 1,839 ms.
Q6 on ZeroLang had just 0.03 rank correlation between the measurements
before and after each call. The reports retain all measured times.

The [pass budgets](pass-budget47.md) calculate the uniform time cut
required to get 9 of 12 or all 12 passes over the line. For example,
the first set would need about 4.4% less time across all queries to
reach nine passes. The second would need 6.2%. If only Q6, Q13, Q14
and Q15 changed, they would need 8.2% and 13.4% cuts respectively.
The [dashboard](../../../PROGRESS.html) lets you select other pass
counts and queries. These estimates hold every other time fixed.

The [variation report](v47-variation.md) includes every measured pair.
The repeat started with a one-minute host load below 25, then rose to
91 on the expanded panel and 350 on the core. The repeat's resampled
central 95% range for summed speedup was 1.71–2.34× on the expanded
panel and 1.18–2.15× on the core. Neither establishes a stable 2×.
For Q14 only two pairs in the first panel and four in the second
avoided guest reads by both engines. Using only those pairs would
discard most of the measurements.

v47 [passed the build checks](v47-validation.log) and
[22 guest checks](v47-checks.log). The reader preserves the byte
statistics flag through mixed dictionary and plain pages, converts
four references together, and records the existence of groups with
only NULL measures without a presence check for each non-NULL row.
The [reservation cases](v47-preflight.log) checked empty strings, an
inline zero, irregular key sizes through 1 MiB and both page versions.
The [full keys](v47-keys.csv), [grouped counts](v47-pairs.csv) and
[rank cutoffs](v47-rankings.log) matched DuckDB.

The [five-panel audit](v47-audit.md) verifies both orders, the complete
engine rotations, the result fingerprints and the individual executable
digests. The storage controls resumed after an edit interrupted the
driver between panels. The two saved local panels passed a separate
audit and were checked again on resume. The [timing scripts](v47-drivers/benchmarks/)
are the ones used for these results.

The [interleaved check](balanced47.md) ran all six permutations of v46,
v47 and DuckDB four times on each of the 18 queries. Across the 24
measured rounds, v47 won all 18 paired medians, 15 at 2×. Its geometric
and summed ratios against DuckDB were 2.92× and 2.21×. Q15 (1.27×),
Q6 (1.54×) and Q9 (1.69×) remained below 2×. The geometric improvement
over v46 was 9%, including a 2.53× improvement on the nonempty URL
count. The two readers were close on summed time. Three-engine runs
change cache behavior, so this check stays separate from release panels.
[Host paging](balanced47-paging.md) ranged from 1,021 to 6,159 MiB of
swap-ins per order. These are system-wide counts.

The [installed reader](v47-installed.log) matched the staged v47 image
and three DuckDB results in the persistent Apple guest. For work after
v47, the [diagnostic schedules](../../vm/trials48.tsv) and
[run instructions](../../vm/README.md#two-order-experiments) describe
the inputs and the verification steps. Each partial comparison has
its own control and is kept outside the two release panels.

| v47 storage control | Rounds per query | Faster | At least 2× | Geometric | Summed | One-minute Mac load |
|---|---:|---:|---:|---:|---:|---:|
| [Docker, host files, also v32](v47-docker.md) | 12 | 14/14 | 10/14 | 2.77× | 1.60× | [31–113](v47-docker-load.csv) |
| [Apple, host files](v47-mounted.md) | 8 | 13/14 | 10/14 | 2.31× | 1.42× | [29–139](v47-mounted-load.csv) |
| [Apple, cold guest files](v47-cold.md) | 8 | 7/8 | 4/8 | 1.90× | 1.83× | [139–167](v47-cold-load.csv) |

Q21 alone accounted for 7.16 of v47's 9.17 summed seconds on
[Docker](v47-docker-io.md). On the [Apple mount](v47-mounted-io.md),
v47 recorded 6,416 median major faults on Q21 and the guest disk
counter recorded no reads. That counter misses host filesystem traffic.
On the [cold guest files](v47-cold-io.md), Q21 read 2.63 GB for
v47 and 4.21 GB for DuckDB. Q6 went the other way on time, at 2,333 ms
for v47 and 1,388 ms for DuckDB. Load changed during the run. Use these
numbers to choose experiments and keep all storage controls separate
from the local warm history.

### Experiments after v47

See [all candidate comparisons](candidate-evidence.md) for separate
results in each order and the full set of controls.

* [Read hints](read48-summary.md) on the local block device showed
  an apparent 22% improvement on Q6 for a change that affects only
  virtual mounts. In the [mounted run](host48-summary.md) neither
  variant beat v47 in both directions on any query. The separate
  [cold run](cold48-summary.md) reached 0.81× and 0.85× v47 by
  summed time. Keep the current routing.
* [Probing one slot first](starts48-summary.md) lost 16–17% on Q37.
  The [resource check](starts48-faults.md) showed 36,427 minor faults
  against 24,875 for v47. Entering the larger index sooner spread
  the same strings over more pages. Two probes improved a large
  synthetic grouping control but also lost on Q6 and exact URL.

The [worker sample](v47-profile.md) and [byte counters](keys47-tallies.md)
show different bottlenecks. Q6 averages 2.49 probes for each lookup, but
only 0.31% reach the third range. Q9 spent about 46% of the sample in
the partition log and its reduction. Q21 spent 86% in Snappy. Sampling
includes time interrupted by the kernel and is separate from timing.

* [Skipping the padding write](gap47-summary.md) or [writing once per
  reservation](seal47-summary.md) shifted samples to other stores.
  [Q6 faults](gap47-faults.md) remained near 194,000. Keep the original
  walk and the checks on padding, empty strings and abandoned records.
* [Storing the first value with its group](first48-summary.md) skipped
  [56% of Q14 log appends](first48-tallies.md) but barely changed Q11
  traffic. Q14 gained 10%, while the small 256-key set lost 10%.
  [Checks of every group](first48-all.csv) include both worker schedules.
  This is the reason for the second experiment on admission.
* [Overflow placement](seven47-summary.md) shows why structured keys
  belong in the controls. At 25 million values, choosing the start
  entirely from upper bits took more than 12 seconds in both orders.
  Seven banks took less than 700 ms at the median but still trailed
  DuckDB. See the [distribution check](overflow48-spread.csv) and
  [arena limits](seven47-dense.log). Both trials used v46 as control.
* [Two or four comparison vectors](strings47-summary.md) gave little
  improvement on the additional 21 controls. Four vectors gained
  3–4% in both orders on URL and lost on Referer. The
  [collision checks](long48-bytes.log) force every changed byte
  through full equality.
* [Filtering repeated pairs](active48-summary.md) put grouped taxi
  DISTINCT at 1.18× DuckDB and 1.94× v47. [Minor faults](active48-faults.md)
  dropped 61% on taxi and barely changed on Q9. The quantity control
  regressed by 5%. A separate experiment checks the sampling policy
  when the cache is dormant across a page boundary.
* [Skipping four identical pairs](span48-summary.md) gained 4–5% on
  Q11, but Q9 went from gaining 7% to losing 7% when the order reversed.
  Both the key and 64-bit value must match the preceding pair.
* [Where equality costs time](long48-share.md) separates comparing the
  actual bytes from reading lengths and probing for a record. Exact
  byte comparisons represented 1.33–1.56% of sampled instructions on
  full Q6, Q13 and Q15. On the eight-shard exact Title query this
  reached 10.56%. The sample counts identify imprecise small controls.
* [Worker timelines](phases48.md) show Q9 scanning for 123 ms and
  reducing for 58 ms. The reducers finished within a few milliseconds
  of one another. In contrast the Q37 producers finished as much as
  20 ms apart in a 23 ms interval. A producer can release its CPU
  budget for a page helper, so this difference cannot all be treated
  as unused capacity.
* [Waiting for larger groups](late48-summary.md) and prefetching the
  first value did not reproduce the initial Q14 gain. Even the first
  trial lost 2% in one order and 6% in the other against v47.
  All [6,019,102 groups](late48-all.csv) agreed on both schedules.
  Reducing [minor faults](late48-faults.md) by about 32,000 did not
  translate into lower elapsed time.
* [Four-byte pair slots](slots48-summary.md) retain a 25-bit record
  number and seven tag bits. Matching tags still require all original
  fields to agree. With four million starting slots, the wide composite
  case improved by 16–17%. Halving that range again cost 18–21% on the
  same data. Each variant hit [forced collisions](slots48-clash.log)
  and passed [replay checks](slots48-reduce.log). The gain on Q15 at
  full scale reversed with run order.
* [Counting at first claim](claim48-summary.md) helped Q15 by 3.9%,
  reaching 1.70× DuckDB. On this path a record with an unused key has
  a provisional count of one. Both rankers must exclude it. The
  [corner cases](claim48-corners.log) include lost publication races
  and a numeric value equal to the unclaimed pointer.
* [Saturating subtraction](offset48-summary.md) in groups of eight
  slowed Q14 in both orders even though the [page fault counts](offset48-faults.md)
  barely changed. Retain the existing four-pointer conversion.
* [Compact dictionary references](byteid48-summary.md) avoided
  expanding every ID to a full pointer on qualifying pages. On Q11
  the half-page rule gave 1.17× v47, 2.84× DuckDB and about 10% fewer
  [minor faults](byteid48-faults.md). The same rule cost 9% on Q14.
  The variant covering all dictionaries up to 65,536 entries recovered
  that loss, but Q15 changed direction. The [independent IDs](byteid48-refs.log)
  exercise padding, repeated runs, all widths up to 24 and bad tails.
* The first recent-pair rotation across page boundaries is
  [withdrawn](window48-withdrawn.md). A runtime alignment guard
  detected an invalid cursor despite correct-looking output.
  The installed v47 image does not contain the hook.
* [Opening four slots](bank48-summary.md) with a tag check and a
  separate acquire gained 4–7% on Q13 and 7–10% on Q15 but lost
  5–7% on Q14. [Capacity checks](bank48-dense.log) verified
  28,311,562 distinct keys. Rejecting several tags at once improved
  throughput there, but DuckDB still finished in less than half the time.
* [Writing group offsets directly](stream48-summary.md) gained 13%
  in both orders for Q14 and changed little on Q15. The
  [single-page cases](stream48-cases.log) exercise empty and missing keys,
  physical bounds and mixed pages. Unchanged code also moved by more
  than 10% on some runs. Use the identical-binary check below before
  attributing the full gain to the changed path.
* The [identical copy of v47](noise48-comparison.md) was within 0.1%
  on summed medians of eight panel queries. In blocks of twelve rounds
  its speed relative to the other copy ranged from 0.92× to 1.08×.
  Direct offsets beat both controls on Q14 and Q15 in three of the
  four blocks each and in all four blocks on eight shards. On 100
  shards their ratios to DuckDB were 2.26× and 1.69×. The changes
  in [guest CPU](noise48-summary.md) were similar. Both orders
  recorded [zero swap-outs](noise48-paging.md).
* [Four-byte pair indexes](index48-summary.md) reduced the
  [median page faults](index48-faults.md) on Q9 by 12%, with Q9 and
  Q14 at 2.15× and 2.35× DuckDB respectively. Host load exceeded 500
  and total [system swap-outs](index48-paging.md) exceeded 5 GiB
  across the two orders. In the [repeat](repeatindex48-summary.md)
  the three grouped reports reached 2.33× DuckDB by summed time
  with [no host swap-outs](repeatindex48-paging.md). Q9 and shuffled
  pairs improved in both tests. Q14 went from a 4% loss to an 11% gain.
* With the [corrected cursors](cycle48-summary.md) all three recent-pair
  filters improved the grouped taxi and shuffled inputs in both orders.
  The original filter reached 2.170× v47 and 1.16× DuckDB on taxi.
  [Measured hits](cycle48-counts.md) were near 70% there and under 1%
  on the large ClickBench Q9 and Q14 reports. Quantity filled every
  partition and retried over 26 million times. Keep the filter disabled
  while testing exhaustion independently. This grouped taxi diagnostic
  is separate from the filtered aggregate in the release panels.
* [Smaller ranking records](head48-summary.md) saved about 11,700
  [minor faults](head48-faults.md) on Q13. Against v47 its speedup
  fell from 1.050× in one order to 0.933× in the other. Keep the
  ordinary length and pointer layout.
* The [measure inventory](measure48-rows.csv) distinguishes how many
  rows need a value from how many lookups the current decoder makes.
  Of 100 million SearchEngineID rows, Q15 keeps 13.17 million. Runs of
  repeated IDs encode 61.75 million of the original values with just
  1.45 million lookups. The [Snappy tag oracle](follow48-tags.log)
  checks each ordered pair of tags and both exact-size guards.
* [Passing the hash through the log](carry48-summary.md) kept the
  full integer and used a relative group address. The three full
  reports reached 2.05× geometric vs DuckDB but regressed slightly
  vs v47 in both orders. Using the new layout and recomputing the
  hash gave a similar result. Q9 still had about 200,000
  [minor faults](carry48-faults.md) under all three readers.

### Reuse across queries

The [fixed-argument comparison](space47.md) starts a resident ZeroLang
reader and runs the same query three times. It closes that reader before
switching to another. It also includes a fresh CLI v47 and a persistent
DuckDB process. The fresh session and both retained variants use
the same client. One resident variant keeps anonymous key record pages.
The other also keeps 128 MiB of slot storage, clearing all entries at the
end of each eligible query. All versions reopen the inputs on each call.

| Q6, Q13, Q14 and Q15 | Repeat sum | vs DuckDB | Including startup and exit | Memory retained |
|---|---:|---:|---:|---:|
| Fresh v47 | 1,291 ms | 1.67× | 1.69× | 0 MiB |
| Fresh workspace | 1,296 ms | 1.66× | 1.64× | 0.1 MiB |
| Retain record pages | 1,190 ms | 1.81× | 1.80× | 510 MiB |
| Retain records and slots | 1,130 ms | 1.90× | 1.88× | 638 MiB |

Each sum uses four repeat medians. The next-to-last column compares
three calls together. The full-index version lost 20% against v47 for
the hot-key control. In the 28.3 million distinct-key test, median guest
kernel CPU fell from 396 ms in the resident control to near zero with
retained slots, yet latency rose from 851 to 861 ms. Avoiding page
faults alone cannot close that gap. The [generated cases](session48-fixtures.log),
[file replacements](session48-change.log) and [mixed requests](channel48-control.log)
check the variants separately from the release.

In a changing-query connection, [retaining key records](reclaim-pressure48.md)
avoided many faults but sometimes displaced input data. An unrelated
parallel filter [increased the next writer’s cost](idle48.md) even when
it never touched those records. Excluding the idle pages from child
address spaces cut almost all the extra minor faults in that control.
The [other 14](idleOther48.md) reached 1.941× summed and 1.874× by
median pass. That reader held about 341 MiB of memory after requests.
The timing advantage over the control issuing both advice calls was
uncertain. See the [dashboard](../../../PROGRESS.html#reuse) for paired
ratios by query. The [scratch inventory](areas48.md) and
[fault-counter audit](fault-check48.md) are separate diagnostics.

For long strings the [scalar DISTINCT model](deferred48.md) needs to
revisit most of the decoded pages to guarantee exact membership. The
[top-ten model](topk48.md) has a different bound. Each group can miss
at most one row, so only groups within one of the current cutoff and
those above it can still affect the answer when the cutoff exceeds one.
On the original URL and engine report this leaves nine rows to recheck
in either order at a 32-byte minimum and 2²¹ buckets. The model estimates
storage savings. Measuring elapsed time requires implementing the lookup
and synchronization in the reader.

### Previous release

v46 took 2,686.7 ms against 5,339.8 ms in the expanded run. The six
misses were Q15, Q13, Q6, Q9, Q14 and the Title count. The total gap
was 16.8 ms. The contributions to that gap have opposite signs, with
Q21 alone finishing about 249 ms under its half-DuckDB target.
The [host trace](v46-expanded-load.csv) and
[resource measurements](v46-expanded-io.md) show substantial variation.
Use three-engine comparisons before attributing the differences across
campaigns to the reader. The [packed tests](v46-validation.log),
[guest checks](v46-checks.log), [cutoff checks](v46-rankings.log) and
[preserved scripts](v46-drivers/benchmarks/) accompany the timings.

The [v46 audit](v46-audit.md) covers both orders on all five panels
and the influence of resampling complete engine rotations. The central
95% of the expanded summed speedups spanned 1.87–2.17×. Its forward
and reverse runs measured 2.06× and 1.99×, respectively.

The [three-engine comparison](v46-balanced.md) balances the order of
v45, v46 and DuckDB. Across 24 rounds, v46 improved summed speedup from
2.19× to 2.38× while geometric speedup fell from 2.68× to 2.63×.
Engine order matters even on a warm guest. The [CPU samples](v46-profile.md)
separate lookup, page decoding and pair costs. A [page skip repair](page-order-bounds.md)
in the next candidate restored metadata skipping on mixed dictionary and
plain chunks. It reduced median URL time from 24.33 ms to 10.46 ms.

| Storage control | Paired rounds | Faster | At least 2× | Geometric | Summed |
|---|---:|---:|---:|---:|---:|
| [Docker, host files, also v32](v46-docker.md) | 12 | 14/14 | 10/14 | 2.64× | 1.81× |
| [Apple, host files](v46-mounted.md) | 8 | 14/14 | 7/14 | 2.02× | 1.43× |
| [Apple, cold guest files](v46-cold.md) | 8 | 8/8 | 5/8 | 2.08× | 1.94× |

Q21 on the Apple guest measured 470 ms on [local files](v46-direct-io.md)
and 1,339 ms on the [host mount](v46-mounted-io.md), where the median
was 6,141 major faults. On [Docker](v46-docker-io.md) it took 1,676 ms.
The cold test advises away clean guest file pages for each input and
can still benefit from the host file cache. Keep the results separate.

v45 took 3,687 ms against 5,956 ms for DuckDB on the expanded panel.
The gap to 2× was 708 ms. Q6, Q9, Q11 and Q13–15 each fell short.
On Q6 the engines each won eight rounds. Its absolute time varied
substantially between the two panels. The ratio of sums moved from 1.86×
forward to 1.44× in reverse on the expanded panel. The
[earlier run under load](v45-busy-audit.md) is tracked separately. See
the [core](v45-direct-load.csv) and [expanded](v45-expanded-load.csv)
host samples, [guest resource measurements](v45-expanded-io.md),
[timing drivers](v45-drivers/benchmarks/) and [dashboard](../../../PROGRESS.html).
Use paired candidate comparisons to judge small changes.

### Earlier cross-runtime checks

On the fixed suite, [v42 against DuckDB 2.0.1](v42-direct.md) reached
**2.91× by geometric mean**. Running each query once took 1,307 ms
versus 2,898 ms by summed medians. All 14 paired medians favored v42.
The three below 2× were projected regions (1.99×), Q6 distinct search
phrases (1.24×) and Q13 phrase ranking (1.30×).

| Test | Paired rounds per case | Geometric mean | Summed medians | Cases at 2× |
|---|---:|---:|---:|---:|
| [Apple guest, local files](v42-direct.md) | 20 | 2.91× | 2.22× | 11/14 |
| [Apple local, v32 also timed](v42-apple.md) | 12 | 2.92× | 2.31× | 12/14 |
| [Docker, v32 also timed](v42-docker.md) | 12 | 2.83× | 2.06× | 11/14 |
| [Apple host mount](v42-host.md) | 8 | 2.19× | 1.49× | 9/14 |
| [Apple cold guest files](v42-cold.md) | 8 | 1.95× | 2.02× | 4/8 |

The [audit](v42-audit.md) checks identities, output digests, complete
rotations and reversal of the query order. The primary result was
2.93× forward and 2.91× in reverse. Resampling rotations gave 2.86–2.96×
for the central 95% of geometric means. This describes these runs on
this Mac. The old v32 reached 0.98× on the same local-file three-engine
run. The [test commands](../../vm/README.md) and [archived timing
drivers](v42-drivers/benchmarks/) accompany the raw data.

Only the eight original-file queries use a host mount in the Docker and
Apple host-mount tests. The six projections are local to each guest.
The [cold comparison](v42-cold-io.md) covers only the original files.
Every cold run registered disk reads in the guest. Mac block-cache
residency is unknown. On local storage even [warm Q21](v42-direct-io.md)
registered disk reads in 3 of 20 calls for each engine. Host files
[produced more faults](v42-host-io.md), and Q21 slowed to 940 ms from
439 ms. Those calls are all included.

## Measurement

The [fixed 14 queries](../../vm/goal_report.py) were selected before the
optimization work. Eight run on all 100 original ClickBench shards,
99,997,497 rows. Three use eight projected Snappy shards. The remaining
three use the yellow-taxi projection, projected ClickBench regions and
balanced SF10 lineitem shards. See the [exact SQL and reader arguments](../../vm/scan_cases.sh)
and [original ranking predicates](../../runtime_cases.sh). Synthetic
controls, smaller scales, alternative storage and cold reads are separate.

The primary system is the [persistent Apple guest](../../vm/README.md),
Linux ARM64 with eight vCPUs, 5 GiB of memory and guest-local files.
The guest reports [4096-byte pages and 8192 KiB of block read-ahead](guest-memory.log).
The stock DuckDB 2.0.1 Linux ARM64 CLI uses eight threads. Its SHA-256 is
`d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627`.
No engine imports or transforms a table between measured calls.

The [harness](../../vm/scan_trials.sh) starts a fresh ZeroLang process
for each call. A resident DuckDB CLI executes the SQL and writes CSV,
then acknowledges completion. Each case begins with an untimed reference
run and one warmup per engine. Timed runs include opening the input and
writing results. The harness compares every byte after each invocation,
including warmups. Engine order rotates by one place each round.
The report checks every rotation, result signatures and binary identities
across pooled runs. Ratios are medians of DuckDB time divided by ZeroLang
time **within each round**. They can differ from dividing the displayed
median times. No outlier trimming or subtraction of timer overhead.

The original Bash wall-clock timer registered a negative interval in
[a cold run](hint-files-io.md) and one [integer warmup](idhold.csv).
These trials stay in the archive. Use [the separate ZeroLang clock](../../monotonic.hex)
for release comparisons. It invokes Linux CLOCK_MONOTONIC in a persistent
process. [Calibration](clock.log) measured 42 µs between consecutive
requests at the median. Both engines pay this cost. The shared Mac's
other workload can still influence latency. Per-call guest CPU and disk
counters provide context for that variability.

## Implementation record

* [Page attribution](page-profile.md) found unused dictionaries and
  fully masked Snappy pages on the busiest workers. The reader can now
  defer a dictionary, skip fully rejected V1 pages and share page work
  with workers that have finished their files. Skipped payloads are not
  fully validated. Input must be trusted, well-formed Parquet.
* [v33 samples](v33-profile.md) and [v34 samples](v34-profile.md)
  motivated vector integer reduction, word-level substring filtering,
  paired Snappy commands and observed-ID tracking. The [scalar-set cost
  comparison](set-vm-cost.csv) records the change in guest page faults.
* [v35 CPU samples](v35-profile.md) still attributed about 41% of both
  full phrase queries to byte-key lookups. The [inventory](key-inventory.csv)
  found 3,360,390 dictionary entries and 30,730,645 PLAIN values in
  SearchPhrase. Of the PLAIN values, 23,400,920 were empty. The engine
  must distinguish those from NULL. The [ten-round comparison](strings-anchor.md)
  also tests URL, Title, Referer, dense, sparse and skewed controls.
* [File-range advice](file-advice.md) improved all 48 cold guest-file
  comparisons with the otherwise identical reader. The [disk counters](file-advice-io.md)
  show Q2 fell from 3.32 GB to 6.62 MB and Q21 from 7.89 to 2.63 GB.
  Before each invocation the harness asks Linux to evict clean pages
  of the selected guest files only. Host cache state remains unknown.
  The reader never drops cache pages or changes a device setting.
* [v36](v36-panel.md) fused eligible PLAIN string predicates and byte
  counting. [v37](v37-direct.md) partitioned exact integer observations
  and retained a shared fallback for skew. [v38](v38-direct.md) let idle
  workers [claim row groups](work-owner.md), [prefetched batches](byte-prefetch.md)
  of validated byte lookups and accelerated [short equalities](byte-short.md).
* [v39](v39-direct.md) can use [page bounds](stat-hold.md) for eligible
  byte counts. Damaged bounds can give a wrong result even with valid
  compressed bytes. See [the oracle checks](../../../BUGS.md). [v40](v40-direct.md)
  shares translations for [page helpers](helper-vm.md) and gives
  [predicate chains](worker-chain.md) private mutable state.
* [v41](reducer.md) removed an intermittent worker launch failure in
  integer reductions by reusing retired stacks and scratch. [v42](lazy41-apple.md)
  treats a zero Linux device major as a hint to restore normal read-ahead
  for large chunks. [Docker](lazy41-control.md) benefited too. For
  [cold guest-local files](hints41-cold-io.md), applying that policy
  everywhere would turn 276 MB of Q5 reads into 2.88 GB. The heuristic
  affects read-ahead only.
* The [v42 regression log](v42-validation.log), [full Q5, Q6 and Q13](v42-keys.csv),
  [full Q37 and Q38](v42-groups.csv), [collisions](v42-rank.log),
  [late failures](v42-balance.log), [predicate chains](v42-chain.log),
  [reducers](v42-reducer.log), [page](v42-checks.log) and [ID](v42-id-checks.log)
  tests passed before [installation](v42-installed.log).
* [Parent-only timestamps](v42-phase.md) put Q13 ranking at 25.6 ms
  of 274.4 ms between launch and selection. [v40 sampling](v40-profile.md)
  measured the same worker code used on these inputs in v42. Q6 and Q13
  spent about a third of samples in key probes, a quarter in Snappy
  and a fifth in reserving and copying keys. First writes on freshly
  mapped pages can include fault costs.
* [v43](v43-members.md) indexes long IN lists. At 4,096 terms on the full
  table it beat v42 by 40× and DuckDB by 3.62×. This is a separate test.
* [v44](combined44-pair.md) assigns logged distinct pairs to reducers
  and keeps one association in each composite-key record. Private counts
  reduce [counter contention](pairs-radix-profile.md). Checked
  [every Q9, Q11 and Q14 group](v44-pairs.csv) at two scales, including
  [high fanout and late damage](v44-fanout.log), [forced fallbacks](v44-forced-fanout.log),
  [late reducer errors](v44-pair-failure.log), [every nonempty phrase](v44-keys.csv),
  [Q37 and Q38](v44-groups.csv) and [the build suite](v44-validation.log).
  [CPU sampling](v44-profile.md) points to byte probes on Q14 and Q15
  and the offset and measure loops on Q11.

* [v45](queue-combined.md) batches primary byte keys before probing,
  skips blocks of rejected keys and prefetches the next partition entries.
  [Complete group checks](v45-pairs.csv), [fanout tests](v45-fanout.log)
  and [generated cases](v45-validation.log) passed. [Samples](v45-profile.md)
  still show high costs for copying keys and the first writes in the
  arena. Q11 spends 43% of sampled time decoding IDs.

## Trials set aside

* [Smaller records](key-room.csv) barely moved Q6 or Q13 and lost all
  nine sparse comparisons. [Delayed probes](key-window.csv) and
  [alternative publication](key-atoms.csv) had mixed results.
* [Immediate shared increments](key-hot.csv) caused contention on the
  90% hot-key control. [Combining updates per worker](key-memo.csv)
  recovered the lost time. [Changing the hash of short keys](key-wide.csv)
  won dense controls and lost every sparse 1,024-key pair.
* [A flat integer table](ids-levels.csv) reduced work at large scales,
  but made the eight-shard read over twice as expensive. [Remembering
  the first empty slot](ids-lane.csv) was a smaller and inconsistent gain.
* [More initial slots](slot-wide.md) helped uniform dense grouping
  but hurt sparse URL grouping. [Additional tags](slot-tags.md) and
  [alternate overflow hashes](slot-second.md) showed similar trade-offs.
  In particular, performance on one distribution does not justify a
  change to the common probing policy.

The [memory map](../../../engine/MEMORY.md) explains the packed bounds
and the [test driver](../../../benchmarks/table.sh) validates the actual
reader. Historical studies here include experimental binaries, unpromoted
changes and raw diagnostics. Only complete, separately identified release
panels should be used as end-to-end scores.
