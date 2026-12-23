# Reducing joins inside each worker

[Static and differential checks](checks.log) · [Memory layout](../../../engine/MEMORY.md) · [Tables](tables.md) · [SQL and hashes](time.log)

For 4,194,304 fact rows and 131,072 random keys the original global
query was slower with eight workers than with one. Moving reduction into
the workers brought the eight-worker median to 54.52 ms, down from
87.82 ms. DuckDB took 43 ms. With 98 output groups the reader went from
94.43 to 57.31 ms against DuckDB's 60 ms. Treat the latter as close.
The serial controls showed a paired change of about 1% for both queries.

## What changed

Previously every worker sent one pointer and one 64-byte record per
occupied key, plus a NULL slot. The parent hashed those keys again.
Now the scalar parent combines 48 bytes of aggregates per worker, or
384 bytes for eight workers. Grouped workers send the 72-byte records
for output attributes only. With 97 non-NULL attributes and a reserved
NULL slot this is at most 56,448 bytes across eight workers. These are
logical publication sizes. Workers still update private fact hashes.

The first [local reduction](initial.csv) already delivered most of the gain.
The final readers use the same slot offset for a key in the immutable
dimension and the private fact hash. This saves another lookup at reduction.
A missing key in a worker can leave a hole in a collision chain, so a
private miss must still consult the dimension and check the resolved slot.
The added tests probe that hole, include repeated keys with extreme measures
and check an output limit exceeded only across shards.

The [parent profile](profile.pc) recorded zero of 72 samples at instructions
3001–3083 on the global random large case, down from [163 of 257](../join-scale/profile.pc).
45 of 72 now land at instruction 4873 during build insertion. This suggests
profiling the serial build next. The profiler samples parent CPU only.
The VM provides no evidence about physical cache misses or affinity.

The scalar result mapping shrank from 257 MiB to 32 KiB of virtual space.
Sampled total PSS on that case was 202 MiB [before](old-memory.csv),
152 MiB [after](memory.csv) and 137 MiB for [DuckDB](duck-memory.csv).
The new sample saw at most six processes and only four snapshots.
Short-lived workers make this a lower bound. Timing runs exclude sampling.

## Where the change costs more

At 16,384 output groups the new path won all 14 rounds. At 131,072
groups it won only three, taking 173.53 ms versus 158.69 ms originally
and 204.05 ms for DuckDB. Now each worker walks the dimension records
and builds an output hash yet still publishes nearly as many records.
An [experiment](../../../experiments/shared-by.hex) used each worker's
shared slice directly instead of copying output buckets. It won only
six of 14 unique-output rounds against the new default. One run had
large timing swings across all engines, particularly for 16,384 groups.
Both runs are retained. Keep the private hash and avoid a data-specific
dispatch rule. Selective probes and tiny builds also save little merge work.

## Reproduction

Run `benchmarks/join.sh reduce` with the Linux ARM64 DuckDB 2.0.1 CLI
at `.build/duckdb`. Use `benchmarks/join.sh reduce-public` for the existing
[taxi, ClickBench and SF10 inputs](../join/README.md) with generated small
dimensions. All tests run in an isolated 3 GiB Linux ARM64 container on
Apple Silicon. The same Parquet inputs go to all engines. See the
[generator](../../../tests/join_scale.py) and [additional dimensions](extra.txt).
Each query rotates the original, current and resident DuckDB arms. Every
result is compared byte for byte, including ordered groups. Discard round
zero of each run. Report medians and median within-round ratios. Higher
ratios favor the new reader. No cold-cache or hardware-counter claims.

The main and public suites time whole reader processes and DuckDB CLI
query time. The controls and shared experiment time resident DuckDB
through completion of CSV output to tmpfs so a shell reading thousands
of lines cannot throttle it. Compare within a suite. Serial uses one
thread, dynamic uses row-group scheduling, selective filters fk below 10,
and the other parallel cases use eight file workers. Duplicate has two
rows per key with independent nullable attributes. Wide and unique have
16,384 and 131,072 outputs. The miss workload has roughly half unmatched.
