# Shared counter updates

The first number in each layout is the minimum key record size. The
second is the amount each producer reserves beyond its first record.
Each worker can accumulate 8,192 counts in a private cache. When another
counter already occupies the same slot, it increments the shared counter
directly. A hit always checks the entire pointer.

The 32 B layout indexes by bits 5 through 17 of the counter address.
Ignoring the first record per reservation, a 64 KiB stride revisits the
same positions every four reservations. A 96 KiB stride visits eight
different starting positions. The actual overlap depends on which
workers get the first keys. Small pages bypass this cache.

The first set of five repeats caught no conflicts on the 1,024-key
control. A second set of 40 paired each count with the elapsed time of
that invocation. These diagnostic builds collect counters on every
lookup. Use the separate [uninstrumented timings](compact-rot-spacing.md)
for comparisons with DuckDB.

| Control | Record / reservation | Repeats | Attempts | Fills | Conflicts | Max conflicts | Runs with conflicts | Bypassed | Diagnostic ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 64 B / 64 KiB | 5 | 3,840,000 | 196,608 | 0 | 0 | 0 | 160,000 | — |
| self-spread-group | 32 B / 64 KiB | 5 | 3,840,000 | 196,608 | 0 | 0 | 0 | 160,000 | — |
| self-spread-group | 32 B / 96 KiB | 5 | 3,840,000 | 196,608 | 0 | 0 | 0 | 160,000 | — |
| self-hot-group | 64 B / 64 KiB | 5 | 3,840,000 | 168,777 | 0 | 0 | 0 | 160,000 | — |
| self-hot-group | 32 B / 64 KiB | 5 | 3,840,000 | 168,777 | 0 | 0 | 0 | 160,000 | — |
| self-hot-group | 32 B / 96 KiB | 5 | 3,840,000 | 168,777 | 0 | 0 | 0 | 160,000 | — |
| self-many-group | 64 B / 64 KiB | 5 | 3,840,000 | 1,437,956 | 2,325,429 | 2,326,065 | 5 | 160,000 | — |
| self-many-group | 32 B / 64 KiB | 5 | 3,840,000 | 1,438,871 | 2,323,663 | 2,342,053 | 5 | 160,000 | — |
| self-many-group | 32 B / 96 KiB | 5 | 3,840,000 | 1,442,186 | 2,320,721 | 2,326,062 | 5 | 160,000 | — |
| top8 | 64 B / 64 KiB | 5 | 713,133 | 333,744 | 261,247 | 263,438 | 5 | 1,087 | — |
| top8 | 32 B / 64 KiB | 5 | 713,133 | 318,842 | 279,059 | 283,356 | 5 | 1,087 | — |
| top8 | 32 B / 96 KiB | 5 | 713,133 | 322,145 | 274,756 | 279,916 | 5 | 1,087 | — |
| top100 | 64 B / 64 KiB | 5 | 7,304,496 | 3,064,443 | 2,700,392 | 2,719,144 | 5 | 25,229 | — |
| top100 | 32 B / 64 KiB | 5 | 7,304,496 | 3,009,394 | 2,766,867 | 2,772,421 | 5 | 25,229 | — |
| top100 | 32 B / 96 KiB | 5 | 7,304,496 | 3,036,493 | 2,732,594 | 2,743,396 | 5 | 25,229 | — |
| self-spread-group | 64 B / 64 KiB | 40 | 3,840,000 | 196,608 | 0 | 0 | 0 | 160,000 | 15.61 |
| self-spread-group | 32 B / 64 KiB | 40 | 3,840,000 | 163,968 | 617,674 | 1,446,455 | 32 | 160,000 | 22.55 |
| self-spread-group | 32 B / 96 KiB | 40 | 3,840,000 | 196,608 | 0 | 0 | 0 | 160,000 | 15.03 |
| self-hot-group | 64 B / 64 KiB | 40 | 3,840,000 | 168,777 | 0 | 0 | 0 | 160,000 | 14.96 |
| self-hot-group | 32 B / 64 KiB | 40 | 3,840,000 | 132,304 | 72,429 | 114,590 | 39 | 160,000 | 15.32 |
| self-hot-group | 32 B / 96 KiB | 40 | 3,840,000 | 168,777 | 0 | 0 | 0 | 160,000 | 14.42 |

All event totals and diagnostic times are medians except where indicated.
The layouts had similar conflict counts on the high-cardinality control.
The change targets regular overlap between the first allocations. It
cannot prevent all conflicts on arbitrary key streams.

[Five repeats](slot46-count.csv) · [Digests](slot46-count.err) ·
[Forty repeats](slot46-same.csv) · [Digests and times](slot46-same.err)

