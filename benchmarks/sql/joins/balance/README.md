# Reproduce the worker study

[Findings](../../../results/sql-join-balance/README.md) · [Timing boundaries](../../../results/sql-join-balance/method.md) · [SQL queries](../cases.tsv) · [Earlier optimization study](../profile/README.md)

## Check the archived evidence offline

From the repository root, with standard Python and assertions enabled, run

```sh
python3 -B benchmarks/sql/joins/balance/report.py --table
python3 -B tests/sql/check_report.py
```

These checks do not need the guest, Parquet data, DuckDB, a compiler or third-party Python packages. They reconstruct every panel from the raw CSVs, statement and answer digests, source identities and per-order logs. The SQL test also checks the generated tables and self-contained dashboard. `report.py --write` is for rebuilding the derived summary from an intentional change to the evidence. New measurements belong in their own directory.

## Repeat the benchmark

Use the [readers, toolchain and Apple guest](../profile/README.md#build-and-check-the-prototypes) already set up for the [SQL join study](../../README.md#repeat-the-sql-joins). The guest must have DuckDB v2.0.1, its checked data files, eight available CPUs, Linux scheduler accounting, GCC, Bash, GNU coreutils and taskset. The host needs the repository's validation environment, ZeroLang packer and the tested projected Parquet datasets. Allow roughly 800 MiB of temporary storage on each side for the staged fixtures and several MiB for retained results. Use a quiet machine and a warm local cache for like-for-like comparison.

```sh
bash tests/sql/layout.sh --stages
bash benchmarks/sql/joins/balance/run.sh
```

The script prints a fresh output directory under `.build` and never changes the release reader. It removes only the temporary fixture directories it creates. Run one study at a time. To repeat a subset, pass a space-separated list through `STUDIES`. For example, this measures the full 18 queries plus four controls on the uninstrumented readers, then the worker traces.

```sh
STUDIES="plain-8 profile-8" bash benchmarks/sql/joins/balance/run.sh
```

| Study | Configurations and design |
|---|---|
| `plain-8` | Unmodified DuckDB, current reader, decoder alone, candidate. Eight rounds in each order. |
| `profile-8` | Same four, using process-entry and exit markers for ZeroDuck. Twelve rounds per order. |
| `helpers-8` | DuckDB with the default, no helpers and eight helpers, plus the candidate without probes. Twelve rounds per order. |
| `usage-8` | Same as plain except the ZeroDuck parent records the full child usage from wait4. Eight rounds per order. |
| `profile-4` | Marker study with four workers on CPUs 0–3. Eight rounds per order. |
| `layout-8`, `layout-4` | Thirteen combinations of files, one SQL statement. DuckDB, decoder with file claims, decoder with shared groups, candidate. Eight rounds per order. |
| `layout-repeat` | Repeat all 13 eight-CPU layouts under the original settings. Both runs are retained. |
| `caps-8` | Two, four and eight candidate workers on the same eight-CPU set as DuckDB. Seven queries including ordered keys and LIMIT 1. Twelve rounds per order. |
| `scale` | Twelve combinations of four readers and three CPU counts. Six rounds per order. |
| `partials` | Untimed parent diagnostic on five grouped queries, six repetitions per worker count. |
| `burst` | Two simultaneous clients on four selected queries. Four readers and three CPU allocations. Six rounds per order. |

## Which code runs a query?

Only the ZeroLang and DuckDB executables implement the SQL queries. The C programs here launch the readers, set CPU budgets, collect timings, capture Linux accounting and compare complete CSV answers. They do not implement database operations. The Python analysis and the layout reference generator run offline. All SQL engines provide real query results, including the projected values of all 131,072 groups on the largest controlled output.

- [build.sh](build.sh) packs the original and four-worker controls with matched probes. [check.py](check.py) verifies the changed bytes and the unchanged marker payload. [scale-build.sh](scale-build.sh) changes only the worker-count word for the one-worker controls.
- [usage.sh](usage.sh) adds the 64-byte [wait diagnostic](usage.hex) in the parent only. [check_usage.py](check_usage.py) verifies the original digest, byte changes, branch destinations, syscall arguments and stack restoration.
- [partials-build.sh](partials-build.sh) and [partials.py](partials.py) verify the 48-byte [group counter](partials.hex). [partials.sh](partials.sh) captures one list length per worker and compares all answers with DuckDB.
- [caps-build.sh](caps-build.sh) and [caps.py](caps.py) verify the two-worker control and the single-row answer. [caps.c](caps.c) uses the same CPU mask for all four configurations. [caps.sh](caps.sh) checks every answer.
- [measure.c](measure.c) observes the CLI processes. [scale.c](scale.c) interleaves CPU counts. [burst.c](burst.c) runs two simultaneous clients with a common start time, checks affinity and verifies every result after both clients finish. [guest.sh](guest.sh) and [scale.sh](scale.sh) drive the guest runs.
- [layouts.py](layouts.py) specifies the input orders and computes expectations from per-file statistics. [report.py](report.py) and [burst.py](burst.py) validate and summarize the archive.

Recompiling the observers on another toolchain can change their executable digests. The archived evidence pins the exact measured executables and sources. A replay with a different compiler is a fresh experiment. Keep the prior files and their validation checks intact.
