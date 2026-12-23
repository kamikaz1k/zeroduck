# Two measures from the same selected rows

[Timings](tables.md) · [Validation](validation.log) · [Page counts](pages.csv) · [Memory map](../../../engine/MEMORY.md#independent-columns)

## Results on the release reader

Across eight ClickBench shards, sharing the selection improved the four
eight-worker reads by 1.49–2.52× compared with launching the previous
reader twice. Against a single DuckDB query the range was 1.24–1.78×.
The biggest saving came from evaluating URL contains once. The release
reader took 135 ms, two previous reads took 335 ms and DuckDB took 250 ms.

On 100 million rows, the nonempty search-phrase query took 454 ms
versus 664 ms for DuckDB. URL contains took 3.88 s versus 5.06 s.
The [URL trials](release100.csv) ranged from 2.96 to 5.94 s for
ZeroLang and 3.11 to 8.72 s for DuckDB. ZeroLang won six of seven pairs.
The initial shared-scan build had a 1.09× paired advantage on URLs
and the release reader measured 1.31×. Runs happened at different
times under variable host load. Use the within-round controls to
evaluate a specific optimization. These are local filtered reads on
ClickBench files, separate from the official Q6 distinct query.

## What the query returns

The reader now accepts a second named numeric measure with `--also`. A
single filtered scan produces one row count and two sets of sum, defined
count, minimum, maximum and exact average. The data pages can have
different boundaries, physical widths, decimal scales and NULL positions.
Workers reuse the filter mask, read each measure separately and publish
independent 128-bit sums. No selected rows means no measure scan.
The option reuses the descriptor otherwise reserved for a group key.
Grouped multi-measure output and more than two measures are still open.

The [original-type SF1 data](../../measure_decimal.py) contains 6,001,215
lineitems across ten files. Filtering on discounts between 0.05 and 0.07
inclusive, then requiring tax below 0.03, selected 546,449 rows.
Extended price summed to 20,913,562,943.90 and quantity to 13,940,860.00.
The engine scales the cutoffs once while binding the schema. It checks
each multiply for signed overflow. This is a filtered aggregate on a
projection of TPC-H lineitem. It does not compute TPC-H Q6 revenue.

## Selectivity and memory

The [offline page walk](../../measure_pages.py) reads actual page counts
from the headers and intersects them with the logical selection. It
excludes dictionary pages and row groups the engine can already skip.
Across five real filters all 170 remaining measure pages contained at
least one hit. The rare taxi filter selected 3,670 of 26,388,179 rows,
skipped one group and still needed every passenger-count page in the
other 27 groups. Whole-page skipping would have helped one artificial
layout. Placing the same 3,840 hits together in 32 groups made 448 of
480 pages skippable. Scattering the hits eliminated that opportunity.

Keep the small change inside the scalar loop. It skips a word of eight
zero selection bytes when enough rows remain. For a nullable column the
reader first sums the corresponding validity bytes, so it advances
only over physical values that exist. Against the [pre-skip build](../../../experiments/measures-base.hex)
the median paired gain was 1.20× on serial rare region IDs, 1.22× on
serial rare pickup zones and 1.09× on scattered synthetic hits.
The dense eight-worker control regressed 4% and the one-worker SF1
decimal range regressed 5%. The loop still has to decode the pages.
DuckDB won the clustered control, 26.27 vs 46.02 ms on one worker.
Avoid a custom strategy for that file layout.

## String distinct experiment

The [last-record candidate](../../../experiments/byte-last.hex) compares
the previous interned key's length and all bytes before computing a hash.
A mismatch follows the normal probe sequence. The [controls](../../byte_reuse.py)
use the same 2,097,152 nullable rows, with keys repeated eight times or
shuffled, and no dictionary or compression. Reuse improved one-worker
runs by 13% but lost 6% on eight-worker runs. It improved the paired
ClickBench Q6 median by just 3% on eight shards and 5% on 100. Q6 on
100 shards still took 1,053 ms against DuckDB's 837 ms. Keep this out
of the reader. The extra comparison does work on every new key and the
gains are small relative to the observed timing spread.

## Validation

The full suite checks 2,434 table cases, 168 query cases, nine SQL cases
and 612 damaged inputs. There were no unexpected outcomes. Of the
mutations, 270 were accepted. These regression checks cover trusted
files only. They do not establish safety on hostile inputs. New tests include seven row-group sizes
near mask-word boundaries, signed extrema, empty results, all-NULL
measures, repeated roles, literal lists, malformed decimal cutoffs and
mixed physical types. DATE and TIMESTAMP_MICROS are usable as filters
and rejected as either numeric measure. Reordered shards were initially
included as success cases. They were rejected because the inherited
schema check compares the full schema prefix. The suite now checks
rejection explicitly and tests different codecs with matching schemas.

## Reproduction

Use the project's existing Linux ARM64 DuckDB 2.0.1 CLI, matching local
TPC-H extension, original ClickBench and yellow taxi shards, balanced
SF1 projection and original decimal slice. From the project root run

```sh
bash benchmarks/table.sh
bash benchmarks/measure_study.sh full
```

Use `release` for the current reader only or `profiles` for the controls.
Run `.venv/bin/python benchmarks/measure_tables.py` to print the tables
from the archived CSVs. The [first build](../../../experiments/measures-first.hex)
predates decimal ranges. The mask, SF1 and last-record measurements
precede a one-instruction fix excluding timestamps as second measures.
None of those timed queries uses timestamps. The two release suites
and the final validation log share the same binary hash.

The trial runner uses a read-only Docker container on Apple Silicon with
3 GiB of memory and no network. The CLI runs resident for DuckDB. Each
ZeroLang trial starts a new process inside the same container. Both emit
complete CSV. The runner compares bytes outside the timed region.
One warmup precedes seven measured rounds. Two engines alternate and
three rotate. The v24 control times two complete invocations and excludes
the cost of joining their output. Ratios use paired trials, so they may
differ from dividing the two independently reported median latencies.
The column named `join` in raw CSV is the existing harness label for
the candidate. These tests use a single logical table.
