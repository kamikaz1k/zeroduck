# Resolved issues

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
