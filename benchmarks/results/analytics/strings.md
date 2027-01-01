# Reading compressed text and grouping repeated labels

1 January 2027 · [Direct SQL](../../../engine/sql/README.md) · [Indexed SQL](../../../engine/sql/analytics/README.md#compression-and-text-keys) · [Offline audit](../../analytics/qa_text_report.py)

The comparison uses **one CPU, 512 MiB total, no swap and no network**
inside the same Linux ARM64 VM on a Mac. DuckDB 2.0.1 and all ZeroDuck
builds launch a fresh process per statement. Elapsed time includes parsing,
planning, reading, aggregation and formatting the result. DuckDB defines
views over the files. Indexed SQL also starts ZeroDuck's Python driver,
checks the pin and communicates with native workers. The direct SQL reader
has no Python driver inside the clock. The two paths have separate baselines.

Across [nine studies](../../analytics/qa_text_report.py), **3,588 timed
answers** and 432 warm-ups passed the result checks. These totals count
all programs and repeated runs. There are 36 distinct workload
configurations, including both compression choices. The last two studies
[revisit a regression in short text filters](#checking-text-membership).

## Same pages, different compression

For 2,000,000 real ClickBench rows the Zstandard URL search took **347 ms**
vs 408 ms previously and 384 ms in DuckDB. For Snappy the three medians
were 225, 226 and 475 ms respectively. The new copy loop only changes
Zstandard. A 16-byte copy requires enough already decoded history and
space for the tail. Short distances and tight boundaries retain smaller
copies. Strings grouped with a second field can now use a four-byte
record offset immediately, avoiding a second narrowing pass.

The [fixture builder](../../analytics/qa_text_data.py) reads the first
500,000 rows of each of shards 19, 27, 54 and 93. It writes URL, phrase,
user ID and search-engine ID with PyArrow 26.0.1, V1 pages, dictionaries
and 250,000 rows per group. Each pair has the same page boundaries,
encoding, lengths and **decompressed page hashes**. Profiling used separate
shards 0, 41, 7 and 85. This is a controlled projection of a dataset.
These timings cannot be compared with an official full ClickBench run.

| Stored bytes | Snappy | Zstandard |
|---|---:|---:|
| All four columns and metadata | 114,996,643 | 64,033,570 |
| URL chunks | 107,600,135 | 57,910,233 |
| SearchPhrase chunks | 2,954,530 | 1,956,495 |

The URL layout saves 49.69 MB at the cost of 122.34 ms on the local Q21
scan. At about **406 MB/s** those effects would cancel in a simple serial
model. This assumes fetching every URL chunk, no transfer overlap, equal
request overhead and no cached bytes. Actual latency depends on pruning,
parallelism, the range layout and the cache. There were **zero remote
reads and writes** in these measurements. A Parquet writer chooses the
codec. A range GET serves the bytes already stored.

### Direct SQL results

Times in ms. Each column is the median of 12 rotations after warm-up.
The URL variation changes the substring to `/search`. The ranked queries
compare every group and count and allow valid ties at the cutoff.
[All trials](strings-direct.json.gz) · [Independent rerun](strings-repeat.json.gz)

| Query | Snappy prior | Snappy new | DuckDB | Zstd prior | Zstd new | DuckDB |
|---|---:|---:|---:|---:|---:|---:|
| Q5 distinct users | 17.1 | 18.8 | 69.0 | 19.9 | 21.0 | 69.3 |
| Q6 distinct phrases | 22.9 | 24.5 | 67.9 | 28.1 | 23.7 | 65.3 |
| Q13 frequent phrases | 23.7 | 23.5 | 70.7 | 30.5 | 25.9 | 71.3 |
| Q14 users per phrase | 32.0 | 27.4 | 77.9 | 43.2 | 35.6 | 92.7 |
| Q15 engine and phrase | 37.5 | 30.2 | 69.4 | 42.8 | 36.6 | 67.6 |
| Q21 URL contains google | 226.4 | 224.6 | 474.8 | 407.7 | 347.0 | 384.4 |
| URL contains /search | 220.5 | 216.9 | 572.4 | 402.6 | 358.9 | 493.6 |

Three short controls appeared slower in this first study. A second
six-round comparison repeated each trio immediately in the same
order with new processes. Its **second passes only** are below. The
dashboard and receipt also keep its first passes. For example, the
first Snappy Q5 pass in this rerun took 15.3 ms previously and 18.6 ms
now. That difference disappeared on immediate repeat.

| Query | Snappy prior | Snappy new | DuckDB | Zstd prior | Zstd new | DuckDB |
|---|---:|---:|---:|---:|---:|---:|
| Q5 distinct users | 14.2 | 14.1 | 57.1 | 16.8 | 16.7 | 58.5 |
| Q6 distinct phrases | 18.5 | 18.7 | 58.6 | 24.6 | 22.4 | 58.5 |
| Q13 frequent phrases | 19.1 | 17.9 | 60.4 | 24.7 | 22.3 | 55.8 |
| Q14 users per phrase | 29.6 | 25.2 | 72.1 | 39.7 | 31.3 | 72.1 |
| Q15 engine and phrase | 33.6 | 28.1 | 64.0 | 42.4 | 36.4 | 66.1 |
| Q21 URL contains google | 229.6 | 228.8 | 470.0 | 410.5 | 343.7 | 364.9 |
| URL contains /search | 213.6 | 215.9 | 536.5 | 390.9 | 335.6 | 456.5 |

### Original ClickBench files

These three **unmodified** Snappy shards contain 3,000,000 rows and
286,889,228 bytes. The initial choice of 8, 33 and 66 returned no groups
for Q37 and Q38. Inspecting footer statistics before timing identified
shard 1 as containing counter 62. Shards 1, 33 and 48 fit together with
the three executables under the staging limit and both queries return
ten groups. We use the exact [local SQL catalog](../../sql/cases.tsv),
including its hex representation for raw byte columns.

The [first comparison](strings-original.json.gz) used six rotations
after warm-up. The median ratio of first-pass time to immediate repeat
was **1.76× for the first command after a pause, 1.08× for the second
and 1.01× for the third**. Each of the three programs went first 20 times.
This is an observed association with launch order. Host counters cannot
distinguish CPU placement, clock speed and page-cache effects.

| Query | Prior | New | DuckDB | Repeat prior | Repeat new | Repeat DuckDB |
|---|---:|---:|---:|---:|---:|---:|
| Q5 distinct users | 15.3 | 16.0 | 95.6 | 14.5 | 13.7 | 76.5 |
| Q6 distinct phrases | 27.7 | 40.2 | 80.8 | 25.3 | 24.1 | 69.8 |
| Q9 users per region | 57.5 | 45.1 | 105.3 | 41.4 | 40.5 | 99.6 |
| Q11 users per phone model | 25.0 | 14.1 | 63.2 | 19.9 | 11.3 | 54.5 |
| Q13 frequent phrases | 27.8 | 27.6 | 93.7 | 25.0 | 25.5 | 78.2 |
| Q14 users per phrase | 50.8 | 50.9 | 115.4 | 45.5 | 35.1 | 96.6 |
| Q15 engine and phrase | 71.5 | 41.8 | 89.5 | 48.1 | 39.7 | 83.1 |
| Q21 URL contains google | 101.6 | 100.6 | 294.9 | 100.2 | 101.4 | 290.8 |
| Q37 filtered URLs | 37.4 | 34.0 | 93.0 | 33.1 | 34.1 | 74.4 |
| Q38 filtered titles | 23.4 | 18.0 | 51.7 | 16.7 | 16.4 | 46.1 |

To investigate the unusually slow Q6 first pass, the [order check](strings-mirror.json.gz)
launched a fresh trio, then immediately ran the same commands in the
same order and once more in reverse. The following times are medians
of the two immediate passes averaged within each rotation. The first
pass is retained in the evidence. No trials were removed as outliers.

| Query | Prior | New | DuckDB |
|---|---:|---:|---:|
| Q5 distinct users | 13.6 | 13.5 | 75.6 |
| Q6 distinct phrases | 24.4 | 24.3 | 70.8 |
| Q9 users per region | 39.5 | 40.0 | 96.9 |
| Q11 users per phone model | 21.3 | 11.5 | 54.4 |
| Q13 frequent phrases | 26.1 | 25.6 | 76.5 |
| Q14 users per phrase | 45.6 | 35.4 | 94.0 |
| Q15 engine and phrase | 48.0 | 38.7 | 83.4 |
| Q21 URL contains google | 101.0 | 101.2 | 290.0 |
| Q37 filtered URLs | 32.5 | 34.2 | 76.9 |
| Q38 filtered titles | 16.6 | 17.6 | 45.9 |

Q6's 12.5 ms first-pass difference disappeared on the order check.
Q11, Q14 and Q15 improved in all six paired rotations. Q37 was slower
in three of six pairs and Q38 was slower in all six. Comparing the two
medians alone can hide how variable each pair was.

The [24-rotation follow-up](strings-followup.json.gz) repeated the
reversed-order experiment on Q37 and Q38, plus Q6 and Q15 as controls.
All four statements used the same three original files. No reader
instructions changed between experiments.

| Query | Prior | New | DuckDB |
|---|---:|---:|---:|
| Q6 distinct phrases | 24.7 | 25.2 | 71.8 |
| Q15 engine and phrase | 49.4 | 40.4 | 85.5 |
| Q37 filtered URLs | 34.3 | 33.0 | 77.8 |
| Q38 filtered titles | 16.5 | 16.4 | 44.4 |

The new reader took longer in 15 of 24 rounds for Q6, zero for Q15,
eight for Q37 and 13 for Q38. The median of the paired percentage
changes was +0.9%, −18.2%, −0.9% and +0.4% respectively. This answers
a different question from comparing the medians above. Q15's improvement
held across rounds. The 6% Q38 slowdown did not repeat. Allow for a
small Q6 regression, particularly on a first launch.

Separately, the [CLI check](../../sql/check_cli.sh) matched the stored
answers for all 18 primary queries with both SQL spellings in both
one-shot and prompt mode. This included Q6, Q15, Q37 and Q38 over all
100 original ClickBench files. It was a correctness check on the local
Apple VM and contributes no times to these tables.

## Repeated labels, grouping and merge

In [indexed SQL](../../../engine/sql/analytics/README.md#compression-and-text-keys),
a worker can intern long, reusable labels once into a bounded table.
Each group uses a small local identity. Before a sort, spill or reply,
the worker restores the original name. A merger can intern components
of compound keys in its own order. Two files may use the same numeric
ID for different text. The tests deliberately reverse dictionaries,
exercise PLAIN fallback and compare every one of 32,771 groups across
spills. A trial exceeding the 256-run limit must fail without an answer.

The [generated timing input](../../analytics/qa_key_data.py) contains
1,048,576 Snappy rows across four files, 16 row groups and 18,802,882
bytes. The files contain the same 1,024 labels as both PLAIN and
dictionary columns, and the same 30,000 less repetitive labels in both
forms. Integer and four-byte keys are controls. Each statement counts
groups and returns a fully ordered top 12.

First pass and immediate second pass in ms, six rounds per pass. Here
and in the SF1 controls, New is the first release with local string IDs,
before the change to `IN`.
[All key trials](strings-keys.json.gz)

| Grouping key | Prior | New | DuckDB | Repeat prior | Repeat new | Repeat DuckDB |
|---|---:|---:|---:|---:|---:|---:|
| Integer | 110.8 | 99.0 | 46.1 | 97.1 | 96.3 | 39.6 |
| Four-byte label | 114.6 | 101.6 | 54.4 | 110.0 | 104.5 | 42.3 |
| 1,024 labels, dictionary | 122.1 | 113.1 | 47.6 | 117.7 | 100.0 | 43.7 |
| 1,024 labels, plain | 138.5 | 136.1 | 95.4 | 127.5 | 123.1 | 75.3 |
| Two fields | 138.2 | 129.3 | 72.3 | 130.5 | 119.0 | 55.9 |
| 30,000 labels, dictionary | 194.2 | 184.0 | 82.0 | 185.9 | 178.6 | 76.2 |
| 30,000 labels, plain | 206.7 | 187.8 | 93.8 | 189.5 | 192.4 | 84.1 |

For the 1,024-label dictionary, summed worker time fell from 59.4 to
40.5 ms on the first pass and 59.1 to 40.1 ms on the second.
The full command saved 9 ms on the first pass and 18 ms on
repeat. These are separate medians. The read, process startup, driver
and final merge still cost time. DuckDB led all seven full commands.
The last row moved 1.5% slower on repeat. A policy that tried to intern
every long string was expensive on PLAIN pages, so the reader keeps
those labels inline when it starts with that encoding.

The four local replies totalled 393,216 bytes for the repeated label
and **11,518,464** bytes for 30,000 labels on both versions. Each
individual reply fit within 4 MiB. The improvement came from processing
the keys. The wire format and the reply cap are unchanged.

## TPC-H SF1 controls

The [original eight-file layouts per table](local.md) cover 6,001,215
line items and 1,500,000 orders. Q1 and Q6 read one table. Q12 and the
two variants use the local inner join with a 64 MiB allowance for saved
order rows. Only Q1, Q6 and Q12 are original TPC-H statements. These
runs compare the first two executors on the same host, separate from
the earlier benchmarks and the four-worker HTTPS experiment.

First pass and immediate second pass in ms, six rounds per pass.
[All SF1 trials](strings-sf1.json.gz)

| Query | Prior | New | DuckDB | Repeat prior | Repeat new | Repeat DuckDB |
|---|---:|---:|---:|---:|---:|---:|
| Q1 | 1,021.0 | 946.9 | 433.7 | 1,008.2 | 942.3 | 410.6 |
| Q6 | 380.3 | 383.4 | 193.1 | 380.0 | 368.5 | 172.5 |
| Q12 | 500.9 | 489.5 | 204.7 | 477.2 | 497.9 | 190.6 |
| Alternate shipping filter | 539.6 | 529.2 | 229.4 | 514.1 | 527.4 | 195.2 |
| All shipments by priority | 444.1 | 390.5 | 464.5 | 445.2 | 381.3 | 381.3 |

Q1 improved on both passes, as did counting every shipment. The small
changes in Q6 and Q12 reverse direction between passes. Q12 was 4.3%
slower on repeat. DuckDB retains a clear lead on all three original
statements. A result from the direct ClickBench reader cannot predict
the cost of the indexed command.

## Checking text membership

Q12 checks whether a shipping method is in a short list. The first
string release used the full ordering comparison even when lengths
clearly differed. For equality we can skip every different-length
literal. At equal lengths from four through eight bytes, the first and
last four bytes together cover every position. A match requires both
parts to agree. The other lengths use a full comparison. This works
for embedded zeros, multibyte text and arbitrary literals.

The [first measurement](strings-membership-first.json.gz) and
[confirmation](strings-membership.json.gz) compare the same four
commands on SF1. Baseline predates local string IDs. Previous adds IDs.
ZeroDuck adds the new equality path for text `IN`. The alternate filter
changes both the shipping methods and the year. The unfiltered join
groups all shipments by priority and never calls this path.

Each study has its own launch seed. After warm-up each of eight rounds
ran four fresh commands and repeated them in reverse order. The table
shows the median of the eight pair means, in ms. This keeps both
orders, including a 799 ms Q12 run in the first study.

| Trial and query | Baseline | Previous | ZeroDuck | DuckDB |
|---|---:|---:|---:|---:|
| First · Q12 | 485.0 | 500.4 | 468.3 | 198.1 |
| First · alternate filter | 533.7 | 533.6 | 509.0 | 208.4 |
| First · all shipments | 435.8 | 396.4 | 388.6 | 409.5 |
| Confirmation · Q12 | 489.8 | 490.4 | 475.1 | 193.8 |
| Confirmation · alternate filter | 521.8 | 540.5 | 497.9 | 201.8 |
| Confirmation · all shipments | 448.2 | 385.5 | 386.2 | 399.0 |

The new path beat Previous in **13 of 16** paired rounds for Q12 and
**14 of 16** for the alternate filter. The median per-round reduction
was 5.1% and 6.4% respectively. Both studies also beat Baseline on the
filtered medians. DuckDB still completed these commands more than twice
as fast. The unfiltered join had seven faster rounds and nine slower
ones, with a median change of +0.6% vs Previous.

We also [counted the ARM64 instructions](../../analytics/qa_membership_work.py)
from entry into the membership test to return, using the three exact
executables in Unicorn. We ran every distinct shipping mode and weighted
each count by its frequency among all 6,001,215 line items. For Q12 the
average was **57.43 → 64.86 → 26.71** instructions per call. For the
alternate list it was **78.14 → 88.42 → 36.15**. These weights describe
the input distribution. Other predicates can change how often the
filter runs. The counts exclude the rest of the query.

## What was checked

* [Local launch isolation](../../analytics/qa_join_study.py) stages the
  executables and files in a disposable Linux volume. It is mounted
  read-only in the timed process. All programs have affinity to CPU 0, a
  one-CPU quota, a single 512 MiB cgroup limit and a disabled swap
  allowance. DuckDB runs with one thread and no temporary directory
  budget. ZeroDuck had one lane and no spill for these timings. The
  cgroup peak is cumulative across the study, so it cannot establish
  which program used less memory.
* [Mac pacing](../../platforms/capacity_host.py) gates each group of
  sequential trials. It checks load, free memory, file cache, recent swap
  and at least 48 GiB free disk. The VM may still schedule short-lived
  commands differently after a pause. Three-program trials cycle through
  all six permutations. Four-program trials rotate and reverse the
  launch order. Within a round the query order is shuffled.
  The warm-up round is checked and excluded from the medians.
  Including warm-ups, the Mac reported elevated memory pressure
  before 587 of 658 batches. Four batches had recent swap activity
  within the 32 MiB allowance over at least 60 seconds. The no-swap
  limit applies to the Linux processes. Small differences on this
  shared host need a dedicated-machine check.
* The [direct trial](../../analytics/qa_text_once.py) compares complete
  rows before recording hashes. The [analytical trial](../../analytics/qa_key_once.py)
  checks typed values and separately records averages, compared within
  1e-14 relative or 1e-15 absolute tolerance. The audit checks the
  previous and new executors read the same columns and byte totals and
  returned the same output and partial sizes. These checks do not assert
  that DuckDB uses ZeroDuck's index or makes identical physical reads.
* The previous direct ELF is `shared`. The new one is `text`. Each is
  74,204 bytes. The previous analytical executor comes from
  [45aaf3d](https://github.com/kamikaz1k/zeroduck/commit/45aaf3dd453ea06efcdc80da1c6e9fc0fbfcb4d1).
  The [first string release](https://github.com/kamikaz1k/zeroduck/commit/1def0993c301f9ec2039f336a544bb0ee53ac892)
  enlarged that executor from 10,528 to 15,760 bytes. The `IN` change
  adds 112 bytes for a total of 15,872. The 8,736-byte binder and
  752-byte router are unchanged. Each program has its own hash pin.
  Only test tooling and metadata preparation use PyArrow or DuckDB.

## Reproduce

Audit the checked-in evidence without a VM or any downloads.

```sh
python3 -B -S benchmarks/analytics/qa_text_report.py
python3 -B -S benchmarks/analytics/test_receipt.py
```

To run fresh trials use the [workspace toolchain](../../../workspace/README.md),
the [local study prerequisites](local.md), a checkout containing commits
`45aaf3d` and `1def099`, the original shards under `.build/real/hits/` and an empty
work directory. Staging requires the local Linux ARM64 VM. Keep runs
serial. The scripts refuse to replace an existing trial log.

```sh
bash tests/sql/layout.sh
bash engine/sql/analytics/build.sh
(
  set -e
  source benchmarks/platforms/env.sh
  export PYTHONPATH="$PWD/benchmarks/analytics:$PYTHONPATH"
  export OPENBLAS_NUM_THREADS=1
  work=$(mktemp -d .build/text.XXXXXXXX)
  python=.venv/bin/python
  lab=benchmarks/analytics
  "$python" -B "$lab/qa_text_data.py" "$work/pages" heldout --rows 500000
  "$python" -B "$lab/qa_text_data.py" "$work/original" original
  "$python" -B "$lab/qa_key_data.py" "$work/labels"
  "$python" -B "$lab/qa_join_study.py" prepare "$work/tpch"
  text=(--reader text .build/zeroduck-text)
  "$python" -B "$lab/qa_text_study.py" "$work/pages" "$work/strings-direct.json.gz" "${text[@]}" --reps 12
  "$python" -B "$lab/qa_text_study.py" "$work/pages" "$work/strings-repeat.json.gz" "${text[@]}" --repeat
  "$python" -B "$lab/qa_text_study.py" "$work/original" "$work/strings-original.json.gz" "${text[@]}" --repeat
  "$python" -B "$lab/qa_text_study.py" "$work/original" "$work/strings-mirror.json.gz" "${text[@]}" --repeat --mirror
  "$python" -B "$lab/qa_text_study.py" "$work/original" "$work/strings-followup.json.gz" "${text[@]}" --repeat --mirror --reps 24 --queries q38 q37 q6 q15
  "$python" -B "$lab/qa_key_study.py" "$work/labels" "$work/strings-keys.json.gz" --readers text --repeat
  "$python" -B "$lab/qa_key_study.py" "$work/tpch" "$work/strings-sf1.json.gz" --readers text --repeat
  "$python" -B "$lab/qa_key_study.py" "$work/tpch" "$work/strings-membership-first.json.gz" --readers membership --repeat --reps 8 --seed 345296
  "$python" -B "$lab/qa_key_study.py" "$work/tpch" "$work/strings-membership.json.gz" --readers membership --repeat --reps 8
  "$python" -B "$lab/qa_membership_work.py" "$work/tpch"
  python3 -B -S "$lab/qa_text_report.py" "$work"
)
```
