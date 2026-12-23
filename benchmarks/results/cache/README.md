# Cache layout and CPU placement

[Reader v13](../../../engine/table-v13.hex) · [Validation](checks.log) ·
[Alternating timings](cache-final.csv) · [SQL and binary hashes](cache-final.log)

**Keep the compact group references and leave scheduling unpinned.**
Against v12 the largest median paired gain in the final comparison was
1.05× on full ClickBench grouping, with six wins in seven rounds.
Most workloads were within 3% of v12. The clearest improvement was
memory use. None of the eleven cases had a median 2× gain over DuckDB.

## Final comparison

Warm median milliseconds on Linux ARM64 in a 3 GiB container on Apple
Silicon. One warm-up and seven rounds, with order reversed each round.
DuckDB 2.0.1 stays open with its millisecond CLI timer. ZeroLang timing
includes process startup. All CSV outputs, including ordered groups, must
match in every round. Ratios are medians of paired times, so dividing the
two median times may give a different answer. Above 1× favors v13.
Worker ceiling is eight except serialgroup and serialscan.

| Case | v12 | v13 | DuckDB | v12 / v13 | DuckDB / v13 | Wins vs v12 | Wins vs Duck |
|---|---:|---:|---:|---:|---:|---:|---:|
| taxi | 55.19 | 54.89 | 58.00 | 1.00× | 1.03× | 5/7 | 6/7 |
| taxigroup | 78.74 | 78.08 | 74.00 | 0.99× | 0.94× | 2/7 | 0/7 |
| hits | 18.51 | 18.54 | 30.00 | 1.00× | 1.59× | 3/7 | 7/7 |
| sparse | 68.40 | 67.66 | 60.00 | 1.01× | 0.90× | 7/7 | 1/7 |
| dense | 25.73 | 25.23 | 41.00 | 1.03× | 1.64× | 4/7 | 7/7 |
| one | 47.00 | 48.15 | 65.00 | 0.99× | 1.38× | 3/7 | 7/7 |
| serialgroup | 394.58 | 394.28 | 407.00 | 1.01× | 1.03× | 4/7 | 7/7 |
| serialscan | 61.97 | 61.95 | 70.00 | 1.00× | 1.13× | 4/7 | 7/7 |
| null | 18.93 | 19.15 | 38.00 | 0.99× | 1.98× | 0/7 | 7/7 |
| click | 159.62 | 153.15 | 173.00 | 0.99× | 1.05× | 3/7 | 6/7 |
| clickgroup | 213.18 | 188.33 | 259.00 | 1.05× | 1.40× | 6/7 | 7/7 |

The [workload definitions](../scaling/README.md) and public input inventories
for [NYC and eight shards](../real/files.tsv) and [100 shards](../click100/files.tsv)
are unchanged. Serialscan uses the same predicate as click on the first eight
files. These are custom filtered aggregates. They are not an official
ClickBench score.

## Shared writes and intermediate storage

The [host](host.log) reports 128-byte lines. The shared queue at byte 64
occupied the same line as worker zero's publication area. Moving it to byte
128 isolates the words. This is a potential false-sharing site, not a proven
hotspot. Most writes to the result slot happen at setup and completion.
Other workers use 4 KiB strides, and grouped output lists start 32 MiB apart.
The shared cursor itself still has true contention. The [alignment-only
arm](cache.csv) showed no consistent speedup.

The filter now emits a 32-bit reference per grouped row. Offset zero is
a valid slot, so references store offset plus one. Zero represents a
rejected row. The measure loop biases its base once per page. The filter
advances a cursor directly, including across eight-row NULL runs. Numeric
aggregate widths and the 131,072-key limit are unchanged.

- On the [100-shard input](traffic.csv), the row references went from
  799,979,976 bytes to 399,989,988 bytes written across the query. This
  is cumulative logical storage, not simultaneous residency or DRAM traffic.
  A non-grouped selection uses a one-byte mask instead. Dictionary expansion
  is estimated conditionally at eight bytes per present value, since chunks
  can fall back to PLAIN. Each measured group contained at least one match.
- In a separate [memory run](memory.csv), the median sampled peak anonymous
  RSS fell from 24,780 to 20,672 KiB on serial yellow grouping (16.6%) and
  from 18,464 to 16,416 KiB on eight-file ClickBench grouping (11.1%).
  Three runs per build, sampling /proc with a 2 ms sleep. File-backed pages
  are excluded. Sampling can miss peaks. Virtual scratch reservations are
  unchanged.

## Batching experiment

The first candidate split all-present packed dictionary runs longer than
2,048 values. A [diagnostic build](split.log) showed none of the tested
public cases reached that branch. The follow-up consumes multiple short
runs together, invoking the existing predicate or aggregate loop once
at least 2,048 values have accumulated at a run boundary. This targets
16 KiB of decoded data but can exceed it. Nullable pages use the ordinary
decoder. The [second probe](window-probe.log) exited 42 at the intended
branch for both yellow layouts and ClickBench. Dense FHV remained a
control. The [window comparison](cache-window.csv) against the compact
prototype gave 1.03× on sparse taxi and 0.93× on the single-file control.
The extra continuation state and transitions did not earn a place in v13.
This experiment reuses the expansion buffer. True register-level fusion
of dictionary lookup and filtering remains a separate option.

## Affinity and topology

The [host](host.log) has 12 MiB L2 domains shared by four performance
cores and a 4 MiB domain shared by two efficiency cores. The [guest](topology.log)
instead reports CPUs 0–9 sharing every L1 and L2 and omits sizes. There is
no observed mapping from these vCPUs to the host's physical cache domains.
The [affinity build](../../../experiments/pinned.hex) calls sched_setaffinity
once per worker, failing on syscall error. [Observed masks](placement.log)
confirmed one worker on each guest CPU 0–7. This tests fixed placement,
not physical cache affinity.

| Guest CPU pool | Pinned wins over unpinned | Paired unpinned time / pinned time across cases |
|---|---:|---:|
| [0–9 available](cache-affinity.csv), pinned to 0–7 | 4/42 | 0.87–0.97× |
| [Both restricted to 0–7](cache-eight.csv) | 10/42 | 0.93–0.99× |

DuckDB used the same container CPU pool in each comparison. Fixed placement
also pays for one syscall per worker. Do not infer the penalty on bare metal.
Each worker owns its hash table and each column chunk has its own dictionary.
There is no decoded dictionary reused by multiple owners in the measured
queries. Replicating queues or sharing decoded dictionaries would add
coordination without demonstrated reuse. Revisit on a host with identifiable
cache domains and a shared read-mostly structure.

## Reproduce

Prepare inputs with `benchmarks/public.sh` and `benchmarks/public.sh full`.
Run `benchmarks/cache.sh` from the project root with guest CPUs 0–7
available. The script packs the [experimental readers](../../../experiments/),
runs validation and separate memory and timing passes. The placement
probe uses taskset to read back process masks. Host settings were recorded
separately with macOS sysctl. Regenerate any table with
`.venv/bin/python benchmarks/cache_report.py benchmarks/results/cache/cache-final.csv`
or substitute cache.csv, cache-window.csv, cache-affinity.csv or cache-eight.csv.
