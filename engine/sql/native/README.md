# Standalone SQL on Linux ARM64

Run `bash examples/setup.sh --native` in the repository root. It verifies
the packer, builds `bin/zeroduck` and skips Docker setup. This target is a
Linux ARM64 ELF even when built on macOS or x86-64. Copy just the executable
to the target. After editing sources, rebuild with `bash engine/sql/native/build.sh`.

```sh
bin/zeroduck -q 'SELECT count(*) FROM t' examples/orders.parquet
# 5
bin/zeroduck --dimension examples/customer_segments.parquet -q \
  'SELECT count(*) FROM t JOIN d USING(customer_id)' examples/orders.parquet
# 5
bin/zeroduck --spill-rows 2 --scratch-mib 64 -q \
  'SELECT count(DISTINCT region) FROM t' -- examples/orders.parquet
# 2
```

## Contract

- One `-q` or `--sql` string, optional `--dimension FILE` for `d`, and
  1–65,535 explicit local file arguments for `t`. The OS can impose a
  smaller command-line limit. Put options before the files. Use `--` to
  end option parsing. Pass trusted, immutable Parquet inputs.
- Paths retain their order and spelling. A repeated path contributes
  twice. Prefer `FROM t` over enumerating the paths a second time in SQL.
  Any `read_parquet(...)` paths must exactly match the binding.
- [Scratch, replay and run-size controls](../external/README.md) are
  `--scratch-mib M`, `--max-replays N` and `--spill-rows K`. The defaults
  are 256 MiB of private scratch and no explicit replay limit. Forced
  runs default to zero replays. Scratch uses a private anonymous file on Linux `/tmp`.
- Check the exit status before consuming CSV. Discard any output on
  failure, including a partial response after an I/O error. Use `--help`
  for usage. A rejected statement or binding exits with status 2.
- Use the [repository adapter](../../../zeroduck) for the interactive
  prompt, implicit sample, GitHub aliases, Docker, other reader versions,
  file-list streaming and indexed or distributed modes. The standalone
  CLI treats paths as local and does no remote fetching.

## How the command reaches the engine

The [entry code](cli.hex) runs in the query process. It checks flags,
keeps SQL and file pointers unchanged, and packs the numeric options
into the existing budget slot. It then branches to the original
[SQL frontend](../frontend.hex) at byte 48,816. The process does no shell
startup, second exec or per-file path resolution in the adapter. The
engine still opens inputs, validates schemas and deals with all SQL.

The [build](source.sh) extends the 85,056-byte [external core](../external/README.md)
with a 920-byte entry and the spill and SQL changes below. The resulting
executable is 88,472 bytes. The build checks the previous instruction
at each replacement. Raw controls remain available for older measurements.

## What happens on overflow

A count across files is a union. A repeated integer or a repeated pair of
group and measure must reach the same owner even if different workers saw
it. The [partitioned path](overflow.hex) keeps this invariant through spill.

1. Each of 64 partitions retains up to 8 MiB of records. A query with
   scratch enabled can open one anonymous file under Linux `/tmp` before
   starting workers. An open with no spill writes no records.
2. A producer fills the remaining space, then reserves bytes for excess
   records. A group pair uses 4 KiB pages per active producer and partition.
   The query pays for whole pages, padding and a 16-byte link per block.
   Reservations must fit both the query grant and 8 MiB of additional
   payload per partition. No object storage records or checkpoints are written.
3. After all producers finish, workers claim independent partitions.
   Each worker combines the in-memory prefix and the linked suffix in
   bounded staging space, then uses the same exact reducer. Links refer
   to previous reservations. They can run in either file offset direction.
   A decreasing byte allowance bounds each traversal. Complete group
   totals become visible to ranking only after the reducers finish.
4. If space runs out, the shared set can absorb remaining keys. A capacity
   failure there can still require the [sorted replay](../external/README.md).
   The first temporary file closes before that attempt. A short transfer
   retries its unprocessed bytes. A failed transfer fails the query.

This covers eligible integer `COUNT(DISTINCT k)` and grouped integer
distinct measures. The limit is per partition. A hot partition can cause
fallback while others are empty. Text distinct keys, too many output
groups and forced runs still use their existing paths. Keep the complete
input unchanged through every attempt. `--max-replays 0` permits spill
during the first scan and forbids starting another scan. `--scratch-mib 0`
disables temporary file writes.

## Larger statements

The [SQL layout](arena.csv) budgets space for a 128 KiB argument
including NUL. It separates tokens, quoted names, selectors, filters
and rendered rows. The [integer list parser](list-core.hex) keeps
the short path for up to 16 entries. Larger pure lists use an exact
open-addressed set. It checks the whole signed value after a hash
match. [Conjunctive join filters](list-links.hex) retain the connectors
so that two lists on the same key mean an intersection. Bytes use the
existing string comparison path. Long membership tests can cost more
CPU per probed row, especially for strings and mixed comparisons.

A wider SELECT still follows the [supported query shapes](../README.md).
Selecting many aggregate expressions on one measure is different from
reading thousands of input columns. The [indexed reader](../analytics/README.md)
tests both independently.

## Checks

Run the following from the root of a prepared [workspace](../../../workspace/README.md).

```sh
.venv/bin/python -B workspace/check.py native-argv native-cli native-overflow native-spill
.venv/bin/python -B workspace/check.py native-boundaries native-plans indexed-plans
bash benchmarks/sql/check_cli.sh
bash benchmarks/sql/check_cli.sh --joins
```

The [layout test](../../../tests/sql/native_layout.py) compares the core
bytes and checks the entry branch. The [emulation tests](../../../tests/sql/test_native_argv.py)
inspect the arguments at the SQL handoff, including the file-count
boundary. The [Linux test](../../../tests/sql/native.sh) runs the CLI
in isolation, checks error handling and exercises the adapter. On Linux
ARM64 with the binary built, run `bash tests/sql/native.sh --linux`
without an Apple guest. The archive checks compare full results on
the original shards and joins. [Local proofs](../../../verification/native_proofs.py)
cover selected capacity, offset and progress calculations. Neither the
whole CLI nor the concurrent algorithm has an end-to-end proof. See
[measured trade-offs](../../../benchmarks/results/partitioned/README.md).
