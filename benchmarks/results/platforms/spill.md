# S18 · More keys than fit in memory

31 December 2026 · [How to run it](../../../engine/sql/exchange/README.md#using-a-private-disk-for-a-large-number-of-keys) · [Limits](../../../engine/MEMORY.md#dedicated-worker-pool) · [Earlier file-count test](rounds.md)

**Two reducers handled more than ten million distinct keys apiece with
256 MiB of RAM each.** The full ordered answer returned 20,971,522 rows
in 2,701 checked blocks. All 92 answers across 16 scenarios matched the
independent DuckDB references. The [five-process pool](../../platforms/README.md)
made **zero object uploads, zero index changes and zero recovery
checkpoint writes** during these reads. It used temporary local files.

## The comparison

Medians for indexed queries on a local read-only HTTPS mirror. Each pair
lists ZeroDuck first and the DuckDB 2.0.1 control second. MB are decimal.
All queries used the optional local disk configuration except the two
marked default memory. The default task window is 256.

| Indexed query | Repeats each | Seconds | Network MB | Local block writes MB |
|---|---:|---:|---:|---:|
| [Count 20.97M keys, default window](spill-window.json.gz) | 3 | 4.05 / 9.22 | 114.2 / 125.9 | 336 / 378 |
| [Same count, 8 tasks per window](spill-large.json.gz) | 3 | 4.14 / 13.34 | 114.8 / 126.6 | 1,745 / 2,085 |
| [Return all distinct keys, 8 tasks per window](spill-large.json.gz) | 3 | 7.18 / 19.61 | 167.9 / 179.7 | 2,384 / 3,407 |
| [Count 4.19M keys](spill-cross.json.gz) | 3 | 0.63 / 1.69 | 23.1 / 25.5 | 134 / 62 |
| [Rank a self-join](spill-cross.json.gz) | 3 | 1.21 / 1.99 | 23.1 / 25.5 | 478 / 278 |
| [Count keys matching two snapshots](spill-cross.json.gz) | 3 | 1.79 / 5.00 | 51.9 / 57.4 | 671 / 475 |
| [Rank matches across two snapshots](spill-cross.json.gz) | 3 | 2.28 / 5.53 | 51.9 / 57.4 | 940 / 668 |
| [CELLxGENE, default memory](spill-selective.json.gz) | 5 | 0.246 / 0.325 | 102.6 / 102.6 | 0 / 0 |
| [CELLxGENE, local disk](spill-selective.json.gz) | 5 | 0.239 / 0.325 | 102.6 / 102.6 | 0 / 0 |
| [1.05M keys, default memory](spill-selective.json.gz) | 5 | 0.239 / 0.482 | 5.3 / 5.7 | 0 / 0 |
| [1.05M keys, local disk](spill-selective.json.gz) | 5 | 0.167 / 0.439 | 5.3 / 5.7 | 0 / 0 |

The remaining [ten answers](spill-smoke.json.gz) cover small counts,
sorting, a join and deliberate failures. Each ran once per engine.
The real CELLxGENE query needed 46 GETs for 101.24 MB from a 3.60 GB
table. Five repetitions cannot resolve a small latency difference.
The default path remains available for selective reads.

## Where the bytes went

The [generated fixture](../../platforms/external_trials.py) has 20,971,760
rows in 84,147,352 bytes. Each file contains 262,144 unique signed keys,
a repeated minimum INT32, one NULL and one row excluded by the filter.
The two owners handled 10,485,760 and 10,485,761 distinct non-NULL keys.
The count excludes NULL. Ordering the distinct keys adds one final NULL.

```sql
SELECT COUNT(DISTINCT cell_id) FROM t WHERE feature_id=7
SELECT DISTINCT cell_id FROM t WHERE feature_id=7 ORDER BY 1
```

* **Object storage.** Both queries fetched 84,119,650 bytes in 85 GETs
  including the index. The count returns nine bytes. The full result is
  177,007,244 bytes. The client is local, so these bytes are outside the
  inter-container network columns above. A remote client would need its
  own transfer.
* **Memory and local disk.** The input is compact Parquet. A 16-byte
  record per distinct key expands it to about 336 MB. With an eight-task
  window the workers combined nine earlier batches before finishing.
  The default window admitted all 80 tasks, avoiding the nine intermediate
  merges. ZeroDuck wrote **81% fewer local blocks** and DuckDB wrote 82%
  fewer. Both windows used identical object reads. This compares bytes
  across separate sessions on the same Mac. The 32 MiB per-reader piece
  limit still forces an earlier merge when compressed partials grow.
* **A tradeoff in joins.** On the two-snapshot ranking test ZeroDuck
  finished 2.42× as fast and wrote 41% more local blocks. Eight early
  merges produced 268.4 MB of saved counts in ZeroDuck and 187.5 MB in
  DuckDB. These short decimal IDs often take less space in typed CSV
  than our fixed records. ZeroDuck also staged 151.0 MB of final join
  inputs and ranked a list of products. This workload shows why local
  I/O and latency deserve separate columns.

## How to reduce local writes

The shipped disk path uses a heap with one cursor per sorted input. A
count or key projection can finish directly from that heap. This removes
an intermediate list without relying on the specific query values.
[Development counters](spill-pilots.json) from two earlier, incomplete
runs show how the code changed for the eight-task count. These are
individual successful queries. They are excluded from the paired medians.

| ZeroDuck version | Early and final operator writes | Lists saved between batches | Extra final count list |
|---|---:|---:|---:|
| Regroup every input | 3,859 MB | 705 MB | 336 MB |
| Merge sorted counts | 1,040 MB | 705 MB | 336 MB |
| Finish directly from the sorted merge | 1,040 MB | 705 MB | 0 MB |

The first change cut the operator's requested bytes by 73%. The second
eliminated 336 MB of extra staging. These figures describe different
files. Actual Linux block I/O is reported separately above.

Keep the default window when bytes permit it. For a future improvement,
let the final merge read verified per-owner files directly. In the
ordered case those files contain 218,950,290 bytes. Avoiding their
second copy could remove about 219 MB of logical writes, equivalent to
9% of measured ZeroDuck local block writes, before any page-cache effects.
That is an upper estimate of the copy saved. It predicts no particular
latency improvement. Preserve the private answer and complete verification
before delivery.

## What was measured

* Four dedicated reader slots and one coordinator shared a Linux ARM64
  VM on one Mac. Each container had one CPU, 256 MiB of RAM, no swap and
  its own temporary volume. Two of the four readers also merged results.
  Both engines used the same slots, pins, limits and task grouping. The
  read-only HTTPS storage service had its own two CPUs and 512 MiB.
  The distinct-count and sorting trials used the same 80 **physical**
  Parquet files. A separate CELLxGENE test used 45 files with 1,347,714,137
  rows in 3,603,055,378 bytes.
* Timing includes SQL binding and planning, indexed requests, worker
  computation, final validation, cleanup and delivery through the last
  block to a hashing client on the coordinator. Startup, the reference,
  host pauses, sampling between queries and delivery to a remote user are
  outside the timer. The CLI also checks the entire result before copying
  to stdout. Callers still need to check exit status for a broken pipe.
* The control runs DuckDB 2.0.1 SQL over Parquet and typed CSV
  intermediates. The harness chose CSV. Both arms share the index, SQL
  binder, routing, transport and final native merge. This tests two
  ways to run the same work in our pool. A single DuckDB process, an
  embedded API and a managed service are separate comparisons.
  On disk the control uses an 80 MiB internal DuckDB reducer setting,
  small CSV buffers and `COPY ... TO STDOUT` for large streams.
  The 256 MiB outer limit includes Python, allocator overhead and file
  cache. See [the control](../../platforms/relation_ops.py).
* Independent DuckDB SQL over all original Parquet files supplied the
  references outside timing. Each answer must match the count, byte
  length and complete digest. A [second check](../../platforms/test_spill.py)
  derives all 72 synthetic answers directly from the signed integer ranges.
  It streams the expected rows, including the repeated key, join ties and
  NULL, and verifies the delivered length and digest without a SQL engine.
  The other 20 answers use real CELLxGENE files and the DuckDB reference.
  The [fixed matrix](../../platforms/external_matrix.py)
  alternates engine order. The [offline audit](../../platforms/external_evidence.py)
  rejects missing pairs, altered image or snapshot digests, cap changes,
  changed coverage, partial client delivery and unexpected uploads.
  Throughput and medians describe completed trials on this Mac.
* Network totals count transmitted bytes once on all six Linux
  interfaces. That includes workers, coordinator, storage, HTTP and TLS.
  GET bytes measure the index and Parquet payload. Do not add those two
  totals. Linux block writes count each compute cgroup's backing device
  once. A short-lived file can close without reaching a device, and
  writeback can be delayed. Neither counter measures the Mac's physical
  SSD writes. Operator byte counts measure files the software asked
  the kernel to write. They overlap the block counters.

## Reliability and limits

An early large-run variant hit **real memory failures**, including
SIGKILLs in ZeroDuck and DuckDB under the 256 MiB cgroup limit.
A smaller DuckDB internal budget also failed an allocation. Failed
attempts did not deliver a verified result. They are excluded from
timing medians. There is no estimated production failure rate.

The disk path now uses bounded buffers, waits for local writeback every
16 MiB of large writes and advises Linux that clean pages can be reclaimed.
The benchmark samples cgroup memory every 100 ms for both engines. In
a small diagnostic, simply reading Linux memory counters coincided with
a change in whether a process was killed. That observation does not
identify a cause. Some slots reached the full 256 MiB including file
cache. Retest on a dedicated Linux host, with and without instrumentation,
before setting a production memory floor.

An unrelated burst of load and memory pressure on the Mac interrupted a
join series. Its rows remain in the scratch directory. The subsequent
host guard stopped a large series after one count pair. Both partial
series stay outside the table. The replacement large series included
a ten-second rest between timed queries and a pressure check before
each. It used a local HTTPS mirror without the idle cloud emulator.
The small fault checks and the default-window comparison used the
same mirror with the earlier lab setup. These experiments do not
establish real R2 latency, multi-host scaling or a cloud bill.

**Fault injection is separate.** A [lost reply](spill-smoke.json.gz)
forced an owner retry. Erasing saved counts forced a single explicit
replay on the same pins under the original budget. A genuinely missing
worker still stops a dedicated query. A simulated full disk on the second
join input closes both provisional files. Corrupt or truncated files,
expiry, malformed streams, overflow beyond LIMIT and unfair divisions of
the shared byte budget are checked separately in [protocol tests](../../platforms/test_spill.py)
and [native tests](../../scatter/test_external.py).
[Ten local contracts](../scatter/disk-merge-proofs.json) cover address and
count arithmetic on the packed ZeroLang program. Two solvers checked 20
conditions and rejected a deliberately wrong cursor size. The proof of
whole-query behavior remains open.

A [disk request](../../../engine/sql/exchange/README.md#using-a-private-disk-for-a-large-number-of-keys)
is opt-in. The default still uses 24 MiB of counts per reducer, shared
by both join inputs. A 3 GiB request allows up to 511.75 MiB per
generation, plus input, output and scratch space. The result here had a
256 MiB limit. The active task window, individual map pieces, skew,
final staging, exchange, time, disk and available memory can still stop
a query. The tested schema uses signed 32-bit keys. This is a scale
test of the number of distinct keys on one machine.

## Reproduce

Review the saved, anonymized receipts offline with Python 3.11 or newer.
The audit does not require a container or access to object storage.

```sh
python3 -B -S benchmarks/platforms/external_evidence.py
python3 -B -S benchmarks/platforms/test_spill.py -v
```

For fresh measurements, start from the [prepared tooling](../../platforms/README.md#start-a-local-lab)
before starting a lab. Use the reviewed reader and DuckDB binaries, the
local Linux ARM64 Docker image and a fresh output directory. The
`selective` case additionally needs the [saved CELLxGENE capture](../../platforms/README.md#reproduce-the-direct-worker-tests).
The other four cases generate their own physical files. The first command
for each case builds its reference once. If one already exists, verify and
reuse it. The timed command requires a new filename and leaves partial
evidence even if a later query fails.

```bash
set -e
source benchmarks/platforms/env.sh
lab_python() { .venv/bin/python -Bu "benchmarks/platforms/$1.py" "${@:2}"; }
bash engine/sql/exchange/build.sh
lab_python laboratory start --mirror-only
trap 'lab_python laboratory stop' EXIT
lab_python external_trials make
out=$(mktemp -d .build/owner/s18.XXXXXXXX)
for study in smoke window cross large selective; do
  if [[ $study == selective ]]; then lab_python direct_fixture; fi
  if [[ ! -f .build/owner/$study.reference ]]; then
    lab_python external_trials "$study"
  fi
  flags=(--guard-host)
  if [[ $study == large ]]; then flags+=(--cooldown-s 10); fi
  lab_python external_trials "${flags[@]}" "$study" "$out/$study.json.gz"
done
```

Compare the completed archives with the saved matrix and references.
The timed command only stages results under `.build`. Updating reviewed
evidence is a separate action.
