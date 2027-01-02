# When the distinct set fills up

2 January 2027 · [Native SQL](../../../engine/sql/native/README.md) ·
[Indexed SQL](../../../engine/sql/analytics/README.md) ·
[Resource limits](../../analytics/CAPACITY.md) ·
[All medians and control counts](summary.json) ·
[Rebuild the results](../../single_node/partitioned_report.py)

An exact count needs to see each value once across all files. The
previous native reader could exhaust its table, reread the input and sort
all keys on one CPU. The current reader keeps the first 8 MiB per
partition, appends excess blocks to a single private local file and lets
workers finish different partitions in parallel. A duplicate takes the
same route regardless of file or producer. This applies to integer
distinct values and to pairs of group and integer measure. The output
groups must still fit their own table.

## Matched observations

See the [answer-checked samples](stress.jsonl.gz) for the original
measurements. Physical Snappy Parquet files contain signed keys on a
wide arithmetic progression. The ordered, permuted and larger cases
append a second file repeating 250,003 values. The grouping case
has exactly 4,325 distinct measures per group. The repetition case
reads the same 8,500,013-row file eight times. Each worker sees integer values with
large gaps. Keeping exactly the same values under permutation controls
for physical order.

| Linux ARM64 · median ms | Prior native | ZeroDuck | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|---:|
| 36 original queries · sum of medians | 5,142.22 | 5,444.38 | 14,846.45 | 6,859.41 |
| 68M distinct · ordered | 10,477.80 | 676.19 | 1,142.60 | 451.38 |
| 68M distinct · permuted | 10,018.04 | 543.25 | 1,154.57 | 355.36 |
| 34.6M pairs · 8,000 groups | 9,051.58 | 502.69 | 680.76 | 446.50 |
| 8.5M keys · same file ×8 | 892.10 | 352.03 | 847.83 | 478.46 |
| 100M distinct · ordered | 14,921.03 | 886.44 | 1,977.84 | 3,553.27 |
| Cold startup · first Parquet open | 0.335 | 0.344 | 45.821 | 14.169 |
| Cold five-row answer · process exit | 0.812 | 0.850 | 51.612 | 20.183 |

| Average CPUs used · median per run | Prior native | ZeroDuck | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|---:|
| 68M distinct · ordered | 1.16 | 3.79 | 3.81 | 3.77 |
| 68M distinct · permuted | 1.14 | 3.72 | 3.77 | 3.73 |
| 34.6M pairs · 8,000 groups | 1.48 | 3.66 | 3.66 | 3.79 |
| 8.5M keys · same file ×8 | 3.75 | 3.60 | 3.78 | 3.78 |
| 100M distinct · ordered | 1.10 | 3.61 | 3.83 | 3.94 |

| Local output · MiB | Prior native | ZeroDuck | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|---:|
| 68M distinct · ordered | 520.75 | 8.73 | 0.004 | 0.031 |
| 68M distinct · permuted | 520.73 | 8.73 | 0.004 | 0.021 |
| 34.6M pairs · 8,000 groups | 561.33 | 17.10 | 0.078 | 0.105 |
| 8.5M keys · same file ×8 | 0.004 | 6.82 | 0.004 | 0.008 |
| 100M distinct · ordered | 764.90 | 253.35 | 0.004 | 0.031 |

The first timing row sums per-query medians across the 18 single-table
queries and 18 joins. CPU use is the median of process CPU time divided
by elapsed time. Output is Linux file blocks charged to the command,
including CSV, multiplied by 512 bytes. It records cumulative local
filesystem output. Peak scratch length and physical SSD traffic are
different quantities. All trials made zero object storage requests.

With 68,250,126 records at eight bytes each, 512 MiB of prefix capacity
leaves 8.71 MiB before links and file block rounding. We measured 8.73
MiB. The drop in writes and increased CPU utilization together explain
the improvement over sorted replay. This experiment does not isolate
their individual contributions.

## Did familiar queries regress?

Across the original 36 queries, summed medians increased 5.9% and the
geometric mean of new versus prior query time increased 1.2%. Six
queries crossed the 5% review threshold for elapsed or CPU time. We ran
all four executables for 16 more rounds on each of those queries.
The largest increases in the repeat were 1.5% elapsed and 3.0% CPU.
We kept the original figures above. The repeat covers only the flagged
queries and cannot establish that the entire workload is unchanged.

| Query | First change vs prior | Repeat prior ms | ZeroDuck ms | DuckDB ms | Iceblood ms |
|---|---:|---:|---:|---:|---:|
| adgroups | +7.3% | 4.80 | 4.88 | 128.21 | 13.75 |
| original38 | +12.6% | 16.71 | 15.83 | 126.83 | 21.52 |
| report-Q9-100 | +12.7% | 352.38 | 347.00 | 858.39 | 376.73 |
| report-Q14-100 | +27.9% | 781.65 | 773.50 | 1,867.22 | 812.79 |
| report-Q15-100 | +12.1% | 679.64 | 676.21 | 1,220.08 | 549.96 |
| join-random-groups | +10.9% | 11.15 | 10.90 | 91.95 | 31.33 |

## What limits the benefit

- **Skew.** A partition gets at most 8 MiB of overflow payload. Even
  with more disk available, concentrating enough keys in one partition
  can send it to the shared set. Exceeding that table can still require
  a complete serial replay. Large strings and overflowing output groups
  have their own replay paths. The 100M experiment does not establish
  unlimited parallel capacity. In a separate [order check](check.jsonl.gz)
  over 2,654,208 input rows, more than 98% of keys went to one partition.
  When that skew was visible in the opening sample of 256 values, the
  reader chose the shared set directly and wrote 4 KiB of output.
  Moving the dispersed values to the front of each row group raised
  output to 7.88 MiB. Both orders gave the same exact count on both
  ZeroDuck builds, DuckDB and Iceblood.
- **Memory.** Each active reducer can stage up to 16 MiB and use up to
  32 MiB for its set plus counters. A larger virtual mapping only consumes
  resident pages on access. See [the layout](../../../engine/MEMORY.md#native-partitioned-distinct-and-sql-storage)
  and the process RSS observations in the summary.
- **Duplicates.** Repetition can make the logs fill before deduplication.
  On the repeated file the new reader wrote 6.82 MiB locally while the
  previous one only wrote the answer. Deduplicating before spill has
  potential here. It can add unnecessary hash work on unique data.
- **Admission.** A single scratch grant covers the file, including its
  16-byte block links, and pair pages are charged in full. The file closes
  before any sorted replay begins. `--max-replays 0` bans an extra scan.
  `--scratch-mib 0` bans scratch writes. A short I/O is retried and a
  failed transfer aborts the attempt. All input files must stay immutable.

## SQL limits that changed

Each workload below ran through the Linux ARM64 executables. These are
**correctness** observations. All results matched independent expectations
in ZeroDuck, DuckDB 2.0.1 and Iceblood 0.5.0. The cases test different
edges separately. The widest statements largely repeat expressions.
A distinct 4,097-column input checks physical width.

| Entry point | Tested examples | Remaining bounds |
|---|---|---|
| [Native file arguments](../../../tests/sql/plan_cases.py) | 77 cases including 60,000 integer IN items, 8,193 byte-string alternatives, 10,000 aggregate outputs, 4,096 join outputs and 4,097 conditions on either join key | 128 KiB including NUL, OS argument space and the supported SQL shapes. The simple numeric aggregate plan still uses one input measure. |
| [Counted file list](../../../engine/sql/stream/README.md) | 41 of the same SQL cases. The native file-argument reader also repeated 12 distinct cases with forced sorted runs. | No joins or general DISTINCT in the file-list reader. An additional ZeroDuck-only launch check used a full 131,071-byte argument. |
| [Indexed plans](../../../tests/sql/indexed_plans.py) | 57 cases including 32,720 IN items, 7,201 predicates, 4,097 active fields, a join referencing 1,025 columns on each side, 4,101 aggregate outputs and 32,750 projected values | 65,535 SQL bytes. Pooled names get an independent 192 KiB. Separate reservations cover 32,768 descriptors per array and 1 MiB of scalar instructions. Depth, row, output and exchange grants still apply. |

The direct integer membership path builds an exact set after 16 entries.
A mixed join filter keeps the individual operator and list boundaries.
The indexed engine evaluates the complete filter when more than 16
posting keys would be necessary. That can increase data reads. A partial
union of postings would silently exclude matches. Tests include NULL in
positive and negative indexed lists, empty matches, sentinel integers,
dictionary remaps and a match only at the end.

For a row wider than 64 KiB, the worker sends one complete record at a
time. The executor trades fan-in for width within the same 16 MiB cursor
area. Two local tasks, 3,423 rows, 2,047 aggregate expressions and only
two resident groups forced multiple merge passes. The largest frame was
65,568 bytes. Worker spill files accounted for 375,245,664 bytes and the
merger for 2,229,312 bytes. This is file accounting, separate from Linux
filesystem output. A zero scratch grant refused an overflowing query.

Packing adjacent long-label fragments matters for wide rows. In the
1,030-column example, one continuation per 85-byte label would send
1,033 records totaling 68,095,360 bytes. Packing used five records
totaling 329,600 bytes. This counts local partial data. No R2 requests
or remote writes occurred. A separate HTTP loopback test sends a
65,600-byte row under a 1 MiB exchange allowance.

The [624-case audit](../../analytics/CAPACITY.md) uses a different
one-CPU setup and Iceblood build. The new indexed answers increased
from 603 to 613. DuckDB matched 608, Iceblood 579. Excluding nesting
gives 520, 528 and 528 out of 528. All returned answers agreed. The
audit counts accepted statements and gives no timing ranking.

## Reproduction and interpretation

Use the [provisioned Apple guest](../../../workspace/README.md) with local
DuckDB, Iceblood, PyArrow, the archive and the packer available. No shell
launcher is in the timed path. The prior native CLI is reconstructed from
the pinned core, first entry and [original header](../../../tests/sql/first_cli.hex).
Each engine runs alone on CPUs 0–3 in one 5 GiB Linux guest. The observer
runs on a separate CPU. DuckDB has four threads, 3 GiB engine memory and
a 2 GiB temporary-file limit. Iceblood has four workers and 3 GiB with
no equivalent disk cap. ZeroDuck uses its own arenas and 1,280 MiB of
local scratch for the five pressure tests. Its archive run uses defaults.
The VM limit is shared across configurations. The different engine settings
do not promise identical RSS or disk consumption. Indexed correctness
tests use four CPUs and a 1 GiB configured memory budget.

Check every engine against the complete answer before timing, then check
every measured trial again. Timing includes process creation, binding,
execution and CSV through exit. Each eight-trial block balances engine order.
The startup probe uses one CPU and evicts executable and input pages
inside the guest. Host storage and shared libraries may be warm.
All command lines below run from the repository root.

```sh
.venv/bin/python -B workspace/check.py native-overflow native-spill native-boundaries native-plans indexed-plans
python3 -B -S benchmarks/single_node/partitioned_report.py
python3 -B -S benchmarks/single_node/test_partitioned_report.py
```

To regenerate observations, provision the local benchmark inputs first.
The scripts stop if host free space is below 16 GiB. The stress run
additionally checks for 8 GiB free inside Linux. Save observations apart
from the reviewed receipts and inspect the differences.

```sh
mkdir -p .build/partitioned
for mode in check plans indexed archive stress; do
  bash benchmarks/single_node/partitioned.sh "$mode" >".build/partitioned/$mode.jsonl" || exit 1
done
bash benchmarks/single_node/partitioned.sh startup --cycles 6 >.build/partitioned/startup.jsonl
bash benchmarks/single_node/partitioned.sh archive --cycles 2 --only \
  adgroups original38 report-Q9-100 report-Q14-100 report-Q15-100 join-random-groups \
  >.build/partitioned/recheck.jsonl
```

The last command reproduces the selection from this run. On new data,
repeat every query where the new median exceeds the previous native
median by over 5% on either elapsed or CPU time. Preserve the first pass.

[Instruction contracts](../../../verification/README.md#partitioned-spill-and-sql-width)
verify 17 local arithmetic fragments in the native and counted-file images.
The [indexed contracts](analytics-proofs.json) cover 41 fragments. Neither
establishes a proof of whole queries or concurrent execution. The tests
exercise paths outside the contracts, including failed exclusive stores,
short transfers, mismatched frames, exhausted grants and incorrect bindings.
