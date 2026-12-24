# Buffered SQL reader and single-table regression checks

[Dashboard](../../../PROGRESS.html#sqlStudy) · [Reproduction](../../sql/README.md) · [Raw measurements](controls/) · [Machine-readable summary](summary.json)

This is the historical promotion of the buffered reader. The
[shared-routine comparison](../sql-compact/README.md) uses that exact
executable as its control. The numbers below refer to the earlier run.

On 24 December 2026 we checked the buffered reader against the previous
bounded reader. Both are 82,576-byte Linux ARM64 executables. The same
SQL interfaces and data limits apply to both. The benchmark driver
passes text, files and an optional dimension to the packed executable.
ZeroLang handles the query.

| SQL build | Exact SHA-256 | How to run |
|---|---|---|
| Buffered | `b6b6f4f7a2abbc151942f8616f14164e37f998ee26e4cf3eb56487b6093ef9e6` | `ZERODUCK_SQL_READER=buffered ./zeroduck` |
| Bounded | `8cd67b20ac38fdcf9e8f57ccb9611c93e155dc25eee928ce92425f2808a38921` | `ZERODUCK_SQL_READER=baseline ./zeroduck` |

## Direct pairs with DuckDB 2.0.1

The single-table runs are new. The join numbers come from the
[separate two-engine repeat](../sql-join-profile/repeat/) with the
same buffered image. The [auditor](../../sql/joins/promotion.py)
compares the executable digest, SQL text hashes, input manifests,
answer hashes, timer, query order and complete rotation for every run.

| Workload | Timed pairs | ZeroDuck ms | DuckDB ms | Summed | Geometric | Faster queries | At least 2× |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Primary 18](../sql/archive.tsv) | 288 | 3,455.34 | 7,052.50 | **2.04×** | 2.72× | 18/18 | 13/18 |
| [Other 14](../../sql/other.tsv) | 224 | 1,128.58 | 1,829.07 | **1.62×** | 1.85× | 14/14 | 5/14 |
| [Joins](../../sql/joins/cases.tsv) | 432 | 746.05 | 1,951.91 | **2.62×** | 2.76× | 18/18 | 14/18 |

Times sum the per-query medians for each engine. Summed speedup divides
DuckDB's total by ZeroDuck's. The geometric mean and query counts use
each statement's median paired ratio. The panels are independent.
Queries ran in both directions on warm local Parquet in one Apple
Silicon Linux VM with eight vCPUs and 5 GiB of RAM. DuckDB used a
resident CLI with eight threads. ZeroDuck started a new process for
each statement. The monotonic timer covers SQL parsing, binding,
planning, execution and output. Every call, including each untimed
warm-up, had its full output checked. Ranking checks allow reordering
within equal counts while requiring the same result membership.

The 18 primary statements scored **1.95× forward and 2.11× in reverse**.
When DuckDB ran first the score was 1.92×. With ZeroDuck first it
was 2.10×. Excluding Q21, the URL substring scan, leaves **1.70×**.
The other 14 scored 1.57× forward and 1.56× in reverse. The pooled
ratio can be outside both of these because we pool each statement's
observations before taking its median.

## Full lists under host pressure

In a separate run each engine finished the entire list before the
other ran. These figures use the median of the 12 paired list ratios,
six per direction. A full-list speedup is sensitive to a single stall.

| Workload | Median | Range | Faster passes | At least 2× |
|---|---:|---:|---:|---:|
| Primary 18 | 2.31× | 1.07–4.60× | 12/12 | 6/12 |
| Other 14 | 1.39× | 0.40–4.19× | 9/12 | 3/12 |

The ten-CPU host was unusually busy. Its median one-minute load
was 62.6 and 74.4 during the primary pairs, then 80.4 and 88.7
during the primary lists. System-wide swap traffic during those
two list runs was 4,375 MiB in and 4,964 MiB out. This does not
identify the process responsible. Treat the absolute timings and
pass-to-pass differences cautiously. All calls remain in the record.

## Comparing the two readers directly

We retained both directions of the three-engine comparison, with
all six permutations per query. The table sums per-query medians in
milliseconds. Positive elapsed-time changes mean slower execution.

| Panel | Previous | Buffered | DuckDB | Change | DuckDB ÷ buffered |
|---|---:|---:|---:|---:|---:|
| Primary 18 | 3,242.30 | 3,720.03 | 7,037.24 | **+14.7%** | 1.89× |
| Other 14 | 707.22 | 720.38 | 1,425.21 | **+1.9%** | 1.98× |
| [18 joins](../sql-join-profile/policy/) | 1,165.66 | 730.29 | 1,813.02 | **−37.3%** | 2.48× |

The primary difference favored the previous reader in both directions
and all six order summaries. Q15, Q13, Q5 and
Q9 account for most of the gap. The smaller difference on the other
14 changed sign when we reversed the list. This is why we ran a
separate control before choosing the default.

### Did the changed instructions execute?

All bytes up to the join planner at file offset 57,008 match. The only
differences are 23 join planner words and one join kernel word. To test
whether a single-table query actually visited them, we packed an
[untimed diagnostic](../../sql/joins/guard.sh). Each of those 24 words
branches directly to the normal status-2 exit. The audit checks each
target and every other byte. The diagnostic digest is
`9262d7d278fd5b001cf9eff546e225a15bf18637b1a32f5dc7268fd9a7a32a9f`.

Both readers had to return 4 on a bundled self-join. The diagnostic
had to reject that same join with no output. We then ran all 32
single-table statements through the diagnostic in both directions.
All 64 outputs matched. This tests a specific set of executions.
It does not prove that every possible single-table plan avoids every
join instruction.

### Swapping the launch names

A separate [four-way run](isolation/) used two copies of each executable.
Each binary appeared as both `sql` and `base`. Each occupied every timing
position once per four measured rounds. We reversed the statement order,
checked outputs after every call and excluded warm-ups. The resulting
1,024 timings have no DuckDB calls and do not contribute to the
headline speedups. We compute the pooled ratio from 16 observations
per reader per statement. Within-name comparisons use eight each.
For the last two columns, we compare two names for the same binary.

| Change in elapsed time | Pooled | Forward | Reverse | Both as `sql` | Both as `base` | Same buffered, `sql` vs `base` | Same bounded, `sql` vs `base` |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary 18 | −2.1% | +0.8% | −8.4% | −12.8% | +0.9% | −5.2% | +9.7% |
| Other 14 | −1.4% | −8.8% | −5.9% | −4.4% | +2.8% | −2.5% | +4.9% |

The primary pooled medians summed to **3,580 ms buffered vs. 3,657 ms
bounded**. For the additional 14 they summed to 1,071 vs. 1,087 ms.
Even two copies of the same binary differed by up to 9.7% under the
two launch names. The labels and host variation are intertwined. These
observations do not establish that the name itself caused a slowdown.

**Decision.** Promote the buffered reader for the matched join improvement.
The single-table answers agree, the diagnostic found no visits to the
changed instructions, and the initial 14.7% slowdown did not carry over to
the balanced comparison. We have no basis for claiming a single-table
speedup or for treating 2% as a reliable bound on future differences.
The 2× goal still depends on the query mix and machine.

## Why joins improved

- **Reusing the single-table decoder.** In the [decoder-only test](../sql-join-profile/decoder-only/)
  a single branch replaced the slower Snappy loop for joins. Summed
  medians fell by about 26% with the same whole-file scheduler. The
  decoded length is checked before reading the first tag.
- **Sharing row groups.** Eight workers divide ten similar files
  unevenly when a worker owns a whole file. The default lets them
  claim row groups for up to 16 files and retains whole-file claims
  above 16. On five 12-file joins the [worker study](../sql-join-balance/README.md)
  measured 17% less time at eight workers and 3% more at four
  compared with decoder reuse alone. The cutoff is fixed, and this
  tradeoff may differ on another CPU allocation or file layout.
- **Batching CSV output.** The parent appends complete rows and
  flushes at 32 KiB, the final row, LIMIT or a scalar result. A short
  write still reports failure. In the [output check](emulation.log)
  1,543 writes fell to five. The [memory map](../../../engine/MEMORY.md#sql-join-extension)
  explains why room for one more full row remains after a prefix.
  These gains overlap and cannot be added.

The join repeat still has four cases below 2×. They are the unique-key
taxi join, two duplicate-key taxi joins and grouped lineitem. Excluding
the eight short synthetic queries, the other ten reach 2.55×. A separate
[12-query check](../sql-join-profile/check-extra/) with gaps and large
outputs measured 2.55×. The adaptive filter and scalar-loop experiments
remain separate.

## Correctness evidence and limits

- All 1,180 generated queries matched DuckDB. Each of five seeds
  tested 236 queries on 27 generated shards. All 260 deliberate
  rejections returned status 2 with no output. The seeds were
  [918284](single-918284.json), [295017](single-295017.json),
  [44709](single-44709.json), [778991](single-778991.json) and
  [1288339](single-1288339.json).
- Both launch paths ran [72 single-table checks](cli.log) and
  [60 join checks](join-cli.log) including the 12 additional joins.
  The [40 capability examples](capabilities.json) have the same
  answers and support boundaries as the previous build.
- [Two](../sql-join-profile/buffered-policy-93811.json) [join seeds](../sql-join-profile/buffered-policy-271828.json)
  cover 800 join comparisons, two single-table controls, four
  closed-form checks and 174 expected rejections on this exact
  image. Repeating a seed does not add new cases to these totals.
- [ARM64 emulation](emulation.log) checked 520 valid and 216 invalid
  Snappy blocks per reader, scheduling boundaries, scalar and grouped
  CSV, repeated fields, LIMIT and short writes. The build checks
  both ELF layouts and 15 disjoint workspace regions.
- [24 local claims](proofs.json) were checked on the default with
  two solvers and 2,063 ARM64 executions. Three more
  [local claims](../sql-join-profile/proofs.json) on the same image
  concern the scheduling decision, output cursor and a short literal
  step. The remaining three in that file concern other experiments.
  The [whole-reader check](../../../verification/README.md#sql-inner-joins)
  still stops at inline data at ELF file offset 976. Local results
  do not certify the loops or all possible inputs. Use trusted files.

## Reproduce

Run these from the project root. The two Python audits need only
the checked-in source and results plus a standard Python 3.10+ install.

```sh
python3 -B benchmarks/sql/joins/promotion.py
python3 -B tests/sql/check_report.py
```

For new runs, follow the [benchmark setup](../../sql/README.md).
The commands below use the existing isolated Apple guest and keep
measurements outside the published results. Run one timing job at a time.

```sh
bash tests/sql/layout.sh --stages
for seed in 918284 295017 44709 778991 1288339; do
  .venv/bin/python -B tests/sql/check_queries.py --apple --reader .build/zeroduck-joins --seed "$seed"
done
bash benchmarks/sql/joins/control.sh --promote
bash benchmarks/sql/joins/check_isolation.sh
SQL_READER=.build/zeroduck-joins HASH_READER=.build/join-bounded bash benchmarks/sql/joins/run.sh
SQL_READER=.build/zeroduck-joins bash benchmarks/sql/joins/run.sh
ZERODUCK_SQL_READER=buffered bash benchmarks/sql/check_cli.sh
ZERODUCK_SQL_READER=buffered bash benchmarks/sql/check_cli.sh --joins
.venv/bin/python -B tests/sql/check_capabilities.py --apple --reader joins
```
