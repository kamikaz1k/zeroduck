# Changing one session feature at a time

Compare the same two consecutive full passes in each of 12 session blocks. A and B give the two orders. First and second compare positions within a session, each with all 12 pairs of passes. Values above one favor the second reader in the row. Wins uses the 12 two-pass sessions. Saved time is the median session saving divided by two, in ms.

The remaining deltas are medians by pass, second reader minus first. RSS is the peak after a reply within the listed queries. Faults are minor faults of waited-for children. CPU time and disk reads include unrelated guest activity during calls. Only wall time includes final shutdown. The DuckDB columns compare the second reader to DuckDB on the same passes.

Subsets use the [operation coverage](paths48.md) and [worker counts](lend48-work.md) from separate calls. Had scalar help uses all fields helped in at least one of the instrumented files-first calls. The remaining queries can still be affected by cache state and intervening requests. All passes are retained.

## [14 queries](poolOther48.md)

### All · 14

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hard → reset | 1.086× | 0.958× | 1.027× | 6/12 | 0.964× | 1.035× | +16.17 | +0.0 | +48 | +55.37 | +0.0 | 1.609× | 3/24 |
| reset → brief | 0.982× | 1.051× | 1.024× | 6/12 | 1.045× | 0.920× | +13.41 | +24.0 | -41,892 | +32.72 | +0.0 | 1.659× | 5/24 |
| reset → pool | 1.050× | 1.072× | 1.050× | 8/12 | 1.092× | 1.025× | +27.19 | +51.4 | -72,332 | -167.96 | +0.0 | 1.712× | 4/24 |

## [18 queries](poolMain48.md)

### All · 18

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hard → reset | 1.058× | 1.161× | 1.085× | 9/12 | 0.951× | 1.162× | +381.33 | +0.0 | +900 | -3355.92 | +6.9 | 2.390× | 18/24 |
| reset → brief | 0.920× | 0.812× | 0.901× | 4/12 | 0.778× | 0.911× | -552.12 | +24.0 | -37,593 | +2557.27 | +60.0 | 2.145× | 13/24 |
| reset → pool | 0.868× | 0.757× | 0.787× | 3/12 | 0.976× | 0.817× | -1017.44 | +48.8 | -60,538 | +1557.78 | +20.5 | 2.222× | 14/24 |

