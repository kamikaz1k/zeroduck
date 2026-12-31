# S19 · When do distributed reducers help?

**A million nearly unique groups justified a second stage.** For the top
ten, four reducers cut ZeroDuck median time by 36% and internal traffic by
12%. For the same keys with complete output, four reducers cut median
time by 29% and increased internal traffic by 23%. With few groups it was
cheaper to let the coordinator finish. One merger remains the default.

## Indexed queries on one machine

Each cell shows **median / p95 in milliseconds**, 20 trials per setting.
The p95 is the 19th sorted observation. Each engine ran the same indexed
query with four already-running Linux ARM64 workers and a coordinator.
Worker startup and client download are outside the timer. Selection,
SQL binding, signed HTTPS reads, transfer, scratch I/O, checking the complete
ordered output, and peer cleanup are inside it.

| Input and requested result | ZeroDuck 1 | 2 | 4 | DuckDB 1 | 2 | 4 |
|---|---:|---:|---:|---:|---:|---:|
| 1,048,577 groups, top ten | 270 / 346 | 215 / 235 | 173 / 202 | 374 / 409 | 358 / 398 | 333 / 369 |
| Same input, every group | 345 / 407 | 330 / 371 | 246 / 273 | 632 / 677 | 577 / 600 | 472 / 517 |
| CELLxGENE, selective top ten | 267 / 319 | 296 / 416 | 293 / 356 | 337 / 389 | 381 / 599 | 379 / 456 |
| 128 file occurrences, five shared keys | 198 / 260 | 215 / 242 | 219 / 248 | 337 / 558 | 365 / 420 | 369 / 411 |
| Twelve groups | 71 / 91 | 88 / 143 | 91 / 102 | 157 / 205 | 198 / 292 | 193 / 213 |

The [physical fixture](../../platforms/direct_fixture.py) mirrors 45 files
(3.60 GB, 1,347,714,137 rows) on a local TLS server. The selective query
read about 102 MB. The other four cases use the local AWS emulator.
The million-group fixture has 16 distinct Parquet objects, 1,048,608 rows
and 5,447,057 object bytes. A common key occurs once in every file, one
row per file is filtered out, and the rest tie. The 128-occurrence
fixture reuses seven templates. None of these timings measure live R2,
managed cloud capacity or traffic between physical machines.

Every slot had a 1 CPU quota, 256 MiB memory, no swap and a 340 MiB tmpfs
charged to memory. Five slots in total. One native SQL operation at a time
per slot with 48 MiB of spill allowance. The reducers run on reader slots
after the map phase. A separate serial TLS listener serves immutable
pieces while a worker computes. The measured cgroup high-water marks
were 217.7 MiB for the busiest container across synthetic trials and
78.9 MiB across physical trials. These are lifetime peaks across both
engines. ZeroDuck's per-merger peak scratch on the large inputs fell from
32.0 MiB to 16.0 and 8.0 MiB. DuckDB's CLI does not report actual spill.
Both engines had the same limits. No slot was added or replaced during a trial.

## Network cost

Median application payload, decimal MB. Count each transfer once.
Storage plus coordinator requests and replies plus peer requests and replies
equals internal traffic, subject to rounding. For the 16-file queries all
six settings used 19 storage GETs and 5.443 MB. Object writes were zero.

| Engine and result | One merger | Two | Four | Of which peers at four | Extra CSV for a client |
|---|---:|---:|---:|---:|---:|
| ZeroDuck top ten | 7.946 | 6.927 | 6.973 | 1.424 | 42 B |
| DuckDB top ten | 8.656 | 7.497 | 7.636 | 2.089 | 42 B |
| ZeroDuck all groups | 7.946 | 9.558 | 9.759 | 1.424 | 9.375 MB |
| DuckDB all groups | 8.656 | 10.128 | 10.422 | 2.089 | 9.375 MB |

Internal traffic excludes HTTP/TLS framing, retransmissions and storage
request headers. The final CSV was hashed at the coordinator. The last
column is its measured uncompressed size, an estimate of the extra body
bytes for a client download. The complete result cuts the time advantage
on a slow link. For example, 1.81 MB additional serial transfer at 10 MB/s
would cost about 181 ms, exceeding the observed 99 ms median saving. The
calculation assumes a single saturated path and no overlap.

DuckDB 2.0.1 ran the partial and owner SQL through its CLI on the exact
same assignments. Both engines used the same ZeroLang index planner,
key router and final ordered merger. The single merger uses the earlier
compressed JSON reply path. Peer transfers use compressed binary HTTP
bodies. ZeroDuck starts with typed counts and the DuckDB control uses
CSV. This compares the two working pipelines. It includes framing costs
and does not isolate a SQL kernel or describe built-in DuckDB distribution.

## Correctness and reproduction

The [audit](../../platforms/exchange_evidence.py) checks the six settings
for each query in every block against the independent original-file
DuckDB results, matched projections, budgets, zero writes, stage counters
and per-owner receipts. All 600 timed answers and 32 extra checks matched.
A warmup block is excluded. Reader and owner reply loss were injected
after delivery. A replacement owner pulled the selected contributions
again. Boundary checks include NULLs, ties, signed keys, empty outputs
and a forced eight-key spill. The independent [native and protocol
checks](../../../engine/sql/exchange/README.md) cover corruption and
incomplete delivery. They do not establish whole-system correctness.

[Emulator receipts](exchange-emulator.json.gz) · [Mirror receipts](exchange-mirror.json.gz)

Run the [local lab](../../platforms/README.md#start-a-local-lab) with the
same prepared inputs and cached Docker images. The mirror needs the existing
private local capture. The emulator experiment can run separately.

```sh
source benchmarks/platforms/env.sh
export PYTHONPATH="$PYTHONPATH:$PWD/.build/census/iceberg-site:$PWD/.build/census/python"
bash engine/sql/exchange/build.sh
.venv/bin/python -B benchmarks/platforms/fixtures_lab.py
.venv/bin/python -B benchmarks/platforms/exchange_trials.py --target emulator --out .build/platforms/emulator.json.gz
.venv/bin/python -B benchmarks/platforms/direct_fixture.py
.venv/bin/python -B benchmarks/platforms/exchange_trials.py --target mirror --out .build/platforms/mirror.json.gz
python3 workspace/check.py peer-protocol peer-report exchange
```
