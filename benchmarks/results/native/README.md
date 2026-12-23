# Direct dictionary filtering on Apple Silicon and Linux ARM64

## Decision

Keep v13 as the default. The first native eight-worker run with all three
engines put v13 at 66.15 ms against DuckDB's 101.51 ms for the 100-shard
ClickBench scan and 135.15 ms against 152.51 ms for grouping. The two
cases above 2× were the single-worker FHV NULL filter and the eight-worker
single-file taxi projection. Taxi grouping took 68.77 ms against 47.93 ms.
This is the clearest remaining gap in the native suite.

The first lookup implementation won all 14 Linux serial taxi rounds across
[two](linux.csv) [orders](linux-repeat.csv). Its median paired v13 / lookup
ratios were 1.39× and 1.37×. The corresponding paired DuckDB / lookup
ratios were 1.51× and 1.55×. It also won 13/14 Linux full ClickBench scans.
The Mac showed little change on ClickBench. Pickup-zone equality benefited,
but the single-file control lost all 14 native rounds across both worker
counts. Grouped fallback also lost rounds despite skipping match-table
construction. The [inline Linux run](linux-inline.csv) started under heavy
host load, with the one-minute load average above 100 during the run.
Treat its early timings as diagnostic only. Neither platform justifies
enabling the lookup variant across the board.

The [second native comparison](inline.csv) confirmed both 2× results for
v13 at 2.56× and 2.03× respectively. Inline lookup won all 14 pickup-zone
equality rounds across the two worker counts, but won only one of seven
eight-worker full ClickBench scans. The equivalent range scan of the same
taxi column was essentially flat. Selectivity and comparison type deserve
separate tests before using equality alone as a dispatch rule.
[Default reader checks](default.log) cover the expanded fixture suite.

## What ran

The native test uses the Mac CPU directly, with one or eight workers.
The [affinity probe](paired.log) returned Mach error 46, service unsupported.
The scheduler chose placement for every run. This cannot settle whether
placing cooperating workers in a shared L2 domain helps. Both readers
use private dictionaries, so there is little shared dictionary traffic
to exploit in these queries.

The [Darwin test images](../../../experiments/) adapt entry, mapped input,
worker creation, waiting, output and exit to macOS. They also avoid Apple's
reserved x18 register. The reader still does Parquet parsing, decompression,
filtering, grouping and formatting in hand-written ZeroLang. The Python
[test host](../../mac_worker.py) checks the code and file digests, maps the
inputs read-only and starts a child on a private stack. The native clock
includes fork, worker management, query execution, output and child exit.
It excludes code loading, input verification, opening and mapping. The
DuckDB 2.0.1 clock includes binding file paths, execution and fetchall.
Formatting DuckDB rows for SHA-256 comparison is outside that clock.
These are warm query comparisons. File setup favors the native reader.
Use the Linux process runs for the end-to-end reader comparison.

Each round reverses engine order from the preceding round. Run zero warms
up. Tables give medians over seven timed runs and ratios of those medians.
Each result must match DuckDB, including ordered groups, NULLs and exact
sum/count pairs. The Linux harness compares output bytes with a resident
DuckDB CLI. Its timer has millisecond resolution. The native harness uses
a resident Python connection and compares result digests. The two
environments differ in scheduling, memory mapping, file access and timers.
Avoid attributing cross-environment differences to any one cause.

## Workloads and implementation

[Native cases](../../mac_cases.py) use 8 or 100 ClickBench shards (hits or
click), 12 yellow taxi months (taxi and zoneeq), 12 FHV months (null and
dense), and a projected single-file taxi control (one). Width reverses the
two ClickBench columns. The trailing number gives workers. Linux uses
hitsscan for the eight-shard scan and hits for its grouped equivalent.
Serial cases use one worker and the others use eight. Sparse groups by
pickup zone after equality filtering.

The lookup reader builds one byte per dictionary entry in the existing
expansion buffer at scratch + 32 MiB. It checks IDs before reading these
bytes, writes the selection mask and accumulates the selected count.
This avoids materializing an eight-byte value per row and scanning it
again. The path handles single comparisons on all-present INT32 and
INT64 pages with 1–16 bit IDs, at most 65,536 entries and at least four
rows per entry on average. Other pages retain conventional decoding.
[The probe](probe.log) exits 42 after constructing the table. It confirms
entry on genuine public data and synthetic widths, with grouped, compound
and high-cardinality controls staying on the fallback. The 16-bit fixture
needed a larger page row limit to clear the four-rows-per-entry threshold.
The first implementation branches out and back on every four-ID fallback
gather. The inline revision keeps fallback loads together and folds the
pointer update into the last store.

## Safety and reproduction

A child isolates ordinary address-space crashes. It inherits access to
system calls and can consume resources or modify accessible files.
The host restricts test inputs to known cases, verifies SHA-256 before use,
switches code pages from writable to executable, disables core dumps and
sets CPU and alarm limits. The [static check](../../../tests/check_darwin.py)
checks expected syscall sites and reserved register operands. These checks
cannot guarantee safe control flow. Use only trusted images and unchanged
public inputs. Keep malformed-input tests inside the restricted container.

Prepare files with `benchmarks/public.sh` and `benchmarks/public.sh full`.
Run `benchmarks/native.sh full` and `benchmarks/native.sh full inline`
separately on Apple Silicon. Run `benchmarks/lookup.sh` separately on
Linux ARM64 Docker. Results go to fresh directories under .build.
Regenerate any table with `.venv/bin/python benchmarks/native_report.py`
followed by its CSV path. [Build and regression checks](checks.log)
cover the inline Linux image. The [pilot](v13.csv) used only two engines.

## [paired](paired.csv) · [Run log](paired.log)

| Query | v13 ms | Lookup ms | DuckDB ms | DuckDB / v13 | Lookup wins vs v13 |
|---|---:|---:|---:|---:|---:|
| hits 1 | 32.77 | 32.79 | 45.57 | 1.39× | 3/7 |
| hits 8 | 7.60 | 7.78 | 10.72 | 1.41× | 1/7 |
| hitsgroup 1 | 74.08 | 75.64 | 78.94 | 1.07× | 0/7 |
| hitsgroup 8 | 14.98 | 15.87 | 17.30 | 1.15× | 2/7 |
| taxi 1 | 156.84 | 162.32 | 221.37 | 1.41× | 1/7 |
| taxi 8 | 31.57 | 31.63 | 38.99 | 1.23× | 3/7 |
| taxigroup 1 | 355.02 | 366.80 | 278.46 | 0.78× | 0/7 |
| taxigroup 8 | 68.77 | 69.93 | 47.93 | 0.70× | 3/7 |
| null 1 | 52.16 | 53.82 | 134.51 | 2.58× | 1/7 |
| null 8 | 12.87 | 12.89 | 24.53 | 1.91× | 3/7 |
| dense 1 | 85.98 | 85.65 | 122.76 | 1.43× | 3/7 |
| dense 8 | 21.37 | 20.97 | 24.69 | 1.16× | 4/7 |
| one 1 | 79.56 | 83.98 | 138.57 | 1.74× | 0/7 |
| one 8 | 12.61 | 13.39 | 28.77 | 2.28× | 0/7 |
| zoneeq 1 | 191.75 | 168.16 | 186.32 | 0.97× | 6/7 |
| zoneeq 8 | 39.02 | 34.94 | 35.71 | 0.92× | 5/7 |
| width 1 | 32.03 | 32.30 | 48.03 | 1.50× | 2/7 |
| width 8 | 7.79 | 7.80 | 10.90 | 1.40× | 3/7 |
| click 1 | 438.50 | 444.25 | 592.99 | 1.35× | 3/7 |
| click 8 | 66.15 | 65.67 | 101.51 | 1.53× | 5/7 |
| clickgroup 1 | 948.78 | 970.04 | 959.60 | 1.01× | 0/7 |
| clickgroup 8 | 135.15 | 135.98 | 152.51 | 1.13× | 3/7 |

## [inline](inline.csv) · [Run log](inline.log)

| Query | v13 ms | Lookup ms | DuckDB ms | DuckDB / v13 | Lookup wins vs v13 |
|---|---:|---:|---:|---:|---:|
| hits 1 | 35.31 | 34.09 | 47.22 | 1.34× | 5/7 |
| hits 8 | 8.50 | 8.29 | 10.82 | 1.27× | 5/7 |
| hitsgroup 1 | 76.32 | 77.51 | 81.95 | 1.07× | 2/7 |
| hitsgroup 8 | 16.35 | 15.33 | 18.23 | 1.12× | 6/7 |
| taxi 1 | 160.15 | 162.05 | 230.48 | 1.44× | 1/7 |
| taxi 8 | 32.05 | 32.11 | 38.79 | 1.21× | 5/7 |
| taxigroup 1 | 373.10 | 370.71 | 279.70 | 0.75× | 4/7 |
| taxigroup 8 | 74.32 | 79.50 | 55.31 | 0.74× | 3/7 |
| null 1 | 54.39 | 55.60 | 139.40 | 2.56× | 3/7 |
| null 8 | 15.55 | 14.58 | 25.95 | 1.67× | 3/7 |
| dense 1 | 89.05 | 89.21 | 125.01 | 1.40× | 3/7 |
| dense 8 | 19.95 | 19.76 | 23.95 | 1.20× | 5/7 |
| one 1 | 78.51 | 79.75 | 139.95 | 1.78× | 1/7 |
| one 8 | 15.07 | 14.23 | 30.64 | 2.03× | 6/7 |
| zoneeq 1 | 192.94 | 162.14 | 185.37 | 0.96× | 7/7 |
| zoneeq 8 | 36.40 | 31.52 | 32.58 | 0.90× | 7/7 |
| width 1 | 32.81 | 32.54 | 48.67 | 1.48× | 4/7 |
| width 8 | 8.00 | 7.90 | 10.58 | 1.32× | 4/7 |
| click 1 | 452.79 | 459.35 | 642.83 | 1.42× | 3/7 |
| click 8 | 69.96 | 76.18 | 100.44 | 1.44× | 1/7 |
| clickgroup 1 | 954.98 | 966.62 | 964.74 | 1.01× | 3/7 |
| clickgroup 8 | 141.17 | 146.53 | 153.11 | 1.08× | 2/7 |

## [linux](linux.csv) · [Run log](linux.log)

| Query | v13 ms | Lookup ms | DuckDB ms | DuckDB / v13 | Lookup wins vs v13 |
|---|---:|---:|---:|---:|---:|
| taxiserial | 282.63 | 208.93 | 302.00 | 1.07× | 7/7 |
| zoneeq | 46.86 | 40.17 | 48.00 | 1.02× | 5/7 |
| hitsscan | 14.11 | 11.97 | 21.00 | 1.49× | 6/7 |
| width | 13.86 | 11.77 | 19.00 | 1.37× | 7/7 |
| click | 140.20 | 123.74 | 148.00 | 1.06× | 7/7 |
| taxi | 70.82 | 48.02 | 55.00 | 0.78× | 7/7 |
| taxigroup | 87.87 | 79.21 | 78.00 | 0.89× | 3/7 |
| hits | 17.79 | 18.06 | 29.00 | 1.63× | 2/7 |
| sparse | 66.45 | 67.76 | 56.00 | 0.84× | 2/7 |
| dense | 24.81 | 24.39 | 41.00 | 1.65× | 4/7 |
| one | 46.19 | 39.59 | 59.00 | 1.28× | 7/7 |
| serialgroup | 387.22 | 400.57 | 401.00 | 1.04× | 1/7 |
| serialscan | 62.23 | 48.92 | 71.00 | 1.14× | 6/7 |

## [linux-repeat](linux-repeat.csv) · [Run log](linux-repeat.log)

| Query | v13 ms | Lookup ms | DuckDB ms | DuckDB / v13 | Lookup wins vs v13 |
|---|---:|---:|---:|---:|---:|
| taxiserial | 270.35 | 189.99 | 300.00 | 1.11× | 7/7 |
| zoneeq | 45.58 | 41.03 | 48.00 | 1.05× | 7/7 |
| hitsscan | 13.89 | 11.99 | 19.00 | 1.37× | 7/7 |
| width | 15.81 | 13.21 | 21.00 | 1.33× | 7/7 |
| click | 151.64 | 116.93 | 158.00 | 1.04× | 6/7 |
| taxi | 54.20 | 41.63 | 55.00 | 1.01× | 7/7 |
| taxigroup | 73.95 | 78.91 | 70.00 | 0.95× | 0/7 |
| hits | 18.37 | 20.87 | 32.00 | 1.74× | 0/7 |
| sparse | 65.62 | 72.81 | 55.00 | 0.84× | 2/7 |
| dense | 25.53 | 27.20 | 43.00 | 1.68× | 3/7 |
| one | 58.74 | 44.08 | 78.00 | 1.33× | 5/7 |
| serialgroup | 395.69 | 401.71 | 407.00 | 1.03× | 2/7 |
| serialscan | 62.67 | 46.04 | 70.00 | 1.12× | 7/7 |

## [linux-inline](linux-inline.csv) · [Run log](linux-inline.log)

| Query | v13 ms | Lookup ms | DuckDB ms | DuckDB / v13 | Lookup wins vs v13 |
|---|---:|---:|---:|---:|---:|
| taxiserial | 342.27 | 309.74 | 447.00 | 1.31× | 6/7 |
| zoneeq | 78.14 | 75.08 | 77.00 | 0.99× | 3/7 |
| hitsscan | 24.65 | 27.56 | 47.00 | 1.91× | 5/7 |
| width | 46.09 | 32.53 | 69.00 | 1.50× | 5/7 |
| click | 151.70 | 143.99 | 165.00 | 1.09× | 4/7 |
| taxi | 59.85 | 42.90 | 58.00 | 0.97× | 7/7 |
| taxigroup | 80.75 | 93.69 | 81.00 | 1.00× | 4/7 |
| hits | 18.38 | 18.64 | 32.00 | 1.74× | 1/7 |
| sparse | 72.50 | 74.12 | 61.00 | 0.84× | 3/7 |
| dense | 25.73 | 26.89 | 48.00 | 1.87× | 0/7 |
| one | 51.68 | 42.64 | 73.00 | 1.41× | 7/7 |
| serialgroup | 401.52 | 413.10 | 425.00 | 1.06× | 3/7 |
| serialscan | 62.33 | 46.35 | 72.00 | 1.16× | 7/7 |
