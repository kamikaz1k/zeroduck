# Withdrawn comparison of recent-pair caching policies

The [40-pair window48 campaign](window48-summary.md) is preserved for diagnosis. Its comparisons
are excluded from the dashboard and from release selection. The original
v47 and active-cache programs do not contain the failing entry hook.
Both experimental neighbors in this rotation do, so repeat the whole
rotation before drawing conclusions about any of the three candidates.

At instruction 1193 the group base X30 is still aligned. Its bias is
applied at 1198, after the cursor base has been formed. The retired hook at
12186 subtracted one from the cursor base before reading an unsigned
32-bit balance 512 bytes above it. This read included the final byte of
the last cursor. When the sign bit of the shifted word was set, the code
left the low active bit set on the wrong address. Clearing it by
subtraction at 12155 produced a cursor two bytes before its proper address.
Misaligned cursor and score accesses can corrupt other entries. The
[verified query answers](window48-all.csv) did not expose the error.

The corrected variants omit the subtraction. The [static test](../../../tests/check_filter_window.py)
follows the pre-bias and post-bias bases, both score addresses and
all cursor boundaries. The [runtime test](../../vm/cycle_check.sh)
uses only guarded versions of the previous path. It rejects them on the
ordered pairs input before accessing the cache through a bad pointer.
The fixed controls check the low twelve bits before and after removing
the active bit, then compare with DuckDB.

The [guarded run](cycle48-alignment.log) detected both earlier sequences
in both schedules. All four fixed guards passed on seven inputs in each
schedule. The [event tests](cycle48-events.log) also exercised reactivation
on full Q9 and verified its absence on a short stream. The original
comparison remains withdrawn.

Use the following commands with the staged guest inputs. Never run the
retired binaries directly. The old measurements retain their original
[configuration](window48-config.tsv) and [checksums](window48-evidence.sha256).

```sh
bash tests/trials48.sh --stage
benchmarks/vm/guests.sh apple bash /scripts/vm/cycle_check.sh
benchmarks/vm/guests.sh apple env FAMILY=probe bash /scripts/vm/block_check.sh
```
