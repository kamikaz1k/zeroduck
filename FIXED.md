# Resolved issues

## Two equal index reservations could be counted once · 2026-12-30

The S12 supervisor stores a small counter for index bytes and GETs
on the coordinator's optional disk. I opened two counter handles under
one exclusive lease with one GET and 32 bytes left. Each accepted a
32-byte reservation. Reopening the job showed only one GET and 32 bytes
spent. This was a local reproduction with no network calls. The query
runner shares one counter between all index threads. Its benchmark
results did not use the two-handle path.

The [disk writer](benchmarks/elastic/attached.py) recognized an identical
replacement before checking the previous version. A reused value is
useful for immutable pages. Two equal debits need independent charges.
An index reservation now checks the previous version first. A stale
counter, a forked process or an uncertain write stops before dispatch.
The [regression cases](benchmarks/platforms/test_budget.py) also inject
a directory sync failure and a timeout after sending a request.

```sh
python3 -B -S benchmarks/platforms/test_budget.py \
  Budget.test_two_equal_index_requests_need_separate_reservations \
  Budget.test_uncertain_sync_stops_index_gets_until_reopen \
  Budget.test_index_charges_across_parallel_gets_and_replay
```

## Earlier shard lost its minimum or maximum in a range join · 2026-12-24

The first range experiment failed its first NYC taxi warmup. It returned
the correct count of 6,805,040, sum of 12,578,090,197 cents and maximum
of 590,684 cents. The minimum was sometimes −145,830 instead of −226,120.
The original hash join and DuckDB 2.0.1 agreed. All twelve shards passed
individually. We discarded the aborted trial before measuring speed.

The dimension contained all integers from 0 to 99 after filtering. Each
qualified key had the same weight. A worker used one accumulator for this
range but reset its extrema every time it claimed a file. The seventh
shard held the global minimum and the eleventh held the maximum. The
scheduling of later claims determined which extrema survived.

To exercise the case with small files, give the dimension three entries
for key 0. Put the two signed INT64 endpoints at key 0 in the first fact
file and ordinary values or only NULLs at the same key in 39 later files.
Run `SELECT count(*), min(f.amount), max(f.amount) FROM t f JOIN d b ON f.fk=b.dk`.
The count must be 240 and both signed endpoints must survive.

The [worker](engine/sql/join/dense.hex) now tests the accumulated row
count before initializing extrema and weight. The [deterministic
regression](tests/sql/check_join_range.py) enters the same instructions a
second time on an occupied slot and compares every byte. The [SQL
suite](tests/sql/check_joins.py) covers both 40-file cases. The
[resume proof](verification/joins.py) checks the exact instructions
at k5052–5059 with symbolic initial contents and readable plan storage.
It proves the occupied slot is unchanged and the fresh slot has the
correct extrema and weight. Scheduling and other update sites are
outside this local claim.

## Last NULL group missing from a full dimension join · 2026-12-24

The grouped join counted 131,072 distinct non-NULL attributes correctly
but silently dropped a 131,073rd NULL group when no output limit was
requested. This affected ZeroDuck's `./join --by` and the first SQL join
build. DuckDB 2.0.1 returned every group.

Reproduce with two fact files containing keys 0 and 1, one row each,
and a dimension with 65,536 rows for key 0 and 65,537 for key 1.
Assign distinct attributes from −65,536 to 65,535 followed by NULL.

```sql
SELECT b.attr, count(*), sum(amount)
FROM t f JOIN d b ON f.fk=b.dk
GROUP BY b.attr ORDER BY b.attr ASC NULLS LAST;
```

The output on the original SQL image ended at `65535,1,1`. The first
1,354,040 bytes matched. The final nine bytes, `NULL,1,1` and a newline,
were missing. The table cap applies only to non-NULL attributes. The
radix sort appends NULL separately after its last scatter, then clips
the output size. Both serial and parallel modes used the non-NULL cap
as their default output limit.

Words 1950 and 2963 of [the grouped kernel](engine/join-by.hex) now
use the maximum unsigned word for an omitted limit. Explicit limits
still apply. No additional hash slots are allocated. After sorting
131,072 pointers the final NULL pointer may reuse the first word of
the now idle scatter array. The maximum write ends eight bytes into
that array, below the next live workspace.

Run `bash tests/sql/layout.sh`, `.venv/bin/python tests/sql/check_joins.py`
and `bash benchmarks/join.sh` to check the default, explicit limits,
over-capacity rejections and all three positional modes. The
[local proofs](benchmarks/results/sql-joins/proofs.json) include a
counterexample for the old default. The [busy-host controls](benchmarks/results/sql-joins/diagnostic)
used the earlier SQL build only for single-table queries.

## Recent-pair cursor alignment in an experimental reader · 2026-12-23

The retired cache trials applied the group pointer adjustment twice.
An unaligned score read could include a byte from a different field and
send a later store two bytes before the cursor. Checking final rows alone
missed the defect. v47 and the installed reader do not use this hook.

The replacement keeps the cursor aligned across page changes and uses
only the low bit for cache activity. The [guarded reproducer](benchmarks/vm/cycle_check.sh)
rejected each earlier sequence before cache access in both schedules.
All four corrected guard placements agreed with DuckDB on seven workloads
under both schedules, including the original reproducer. The [event
checks](benchmarks/results/goal/cycle48-events.log) exercised suspension,
reactivation and page changes. The [withdrawal and commands](benchmarks/results/goal/window48-withdrawn.md)
and [56 successful comparisons](benchmarks/results/goal/cycle48-alignment.log)
are retained. Use only guarded builds for reproduction.
