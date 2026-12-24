# How large is ZeroDuck?

The [dashboard](../../../PROGRESS.html#size) and [per-build table](history.csv)
compare 60 **packed Linux ARM64 executables** with the same DuckDB 2.0.1 CLI
used in the [SQL runs](../sql/README.md). Eight prototypes precede v1–v47
and five SQL builds. The five separate experiments at the bottom of the
table do not extend that sequence.

From v1 to v47 the file grew from **6.74 KiB to 47.60 KiB**. Excluding
the failed v6 and measuring v5 to v7 as one change, the median increase
was **644 bytes**. Thirty of the 45 steps added less than 1 KiB. Larger
changes clustered around compression, numeric types and parallel
execution. Adding SQL in five further steps increased the file to
**55.67 KiB**. These are changes per saved build. Each build can contain
several features and optimizations.

| Build | Milestone | File bytes | Change from previous build | DuckDB ÷ ZeroDuck |
|---|---|---:|---:|---:|
| Probe | Fixed layout, one column | 456 | — | 165,589× |
| Query | Runtime column selection | 6,360 | +2,688 | 11,872× |
| v1 | Sharded tables | 6,904 | +544 | 10,937× |
| v7 | Zstandard with separate decoder buffers | 16,268 | +108 | 4,642× |
| v15 | String predicates | 19,544 | +424 | 3,864× |
| v20 | Exact DISTINCT | 24,896 | +1,912 | 3,033× |
| v26 | Floating-point measures | 30,640 | +2,912 | 2,464× |
| v29 | Predicate chains | 33,780 | +1,472 | 2,235× |
| v42 | First two core performance targets | 44,252 | +116 | 1,706× |
| v47 | Positional release | 48,740 | +300 | 1,549× |
| Bound | SQL over a bound table | 55,792 | +7,052 | 1,353× |
| Files | Original SQL with file lists | 56,848 | +1,056 | 1,328× |
| Pages | Page predicate shortcut | 56,848 | 0 | 1,328× |
| Workers | Pass compound filters to workers | 56,848 | 0 | 1,328× |
| SQL | Release with compound filters before DISTINCT | **57,008** | **+160** | **1,325×** |

Deltas refer to the immediately preceding entry in the [full table](history.csv).
A change can add features, bug fixes, optimizations and alignment padding at
once. v6 introduced the first Zstandard workspace and failed the layout check.
v5 to v7 together added 3,492 bytes. We measured v6 without executing it.
Equal lengths need not mean equal behavior. The worker fix modified existing
space and added no file bytes.

The SQL release grew by **8,268 bytes (16.96%)** over v47. Of those, 8,192
bytes are the SQL frontend with its string table and reserved slots, 56
are the explicit non-executable stack header and 20 align the SQL entry.
The redirects in the old reader replace existing instructions in place.
The separate layout experiment uses 122,368 bytes, including 63,644 bytes
of zero-filled gaps for the read-only map. It is outside the performance
series and the published release.

## What the comparison measures

| Linux ARM64 artifact | Bytes in file | Bytes in ELF load segments |
|---|---:|---:|
| ZeroDuck SQL | 57,008 | 57,008 |
| DuckDB 2.0.1 CLI | 75,508,568 | 57,009,392 |
| DuckDB ÷ ZeroDuck | 1,324.53× | 1,000.02× |

The first column measures the file as distributed and used. ZeroDuck
includes a specialized reader, planner and SQL subset. The DuckDB CLI
includes a shell and a general-purpose database with far more functionality.
ZeroDuck's prompt is a separate script. The comparison excludes external
libraries, wrappers, datasets, toolchains and query memory. It does not
measure the marginal cost of implementing these features inside DuckDB.

The second column totals the nonoverlapping `p_filesz` fields of `PT_LOAD`
segments from the [ELF records](binaries.json). That excludes 18,499,176
bytes outside DuckDB's load segments, including its static symbol table.
It measures neither the resident set nor the bytes touched during a query.
Page rounding and zero-filled memory beyond those file extents are excluded.
The v3 and v6 headers declare 256 and 8 fewer bytes than their respective
file lengths. The dashboard preserves those discrepancies.

## Reproduction

From the project root, `.venv/bin/python benchmarks/sizes.py` checks the CSV,
archived images, current SQL frontend, saved ELF records and SQL campaign
digests. Add `--repack` to compare the archived bytes with the actual
ZeroLang packer. Only the original benchmark host needs `--capture` to
refresh the six binary records from `.build/runtime-bin`. The early SQL
records preserve file sizes and hashes from their measured binaries because
the first two SQL sources were superseded before the first SQL commit.
The other three correspond to commits `b46acd6`, `522dc33` and `36bd1f3`.
Use `--write` to refresh the CSV and rebuild the dashboard with
`.venv/bin/python benchmarks/progress.py`.
