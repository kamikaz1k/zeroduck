# Changing one session feature at a time

Compare the same two consecutive full passes in each of 12 session blocks. A and B give the two orders. First and second compare positions within a session, each with all 12 pairs of passes. Values above one favor the second reader in the row. Wins uses the 12 two-pass sessions. Saved time is the median session saving divided by two, in ms.

The remaining deltas are medians by pass, second reader minus first. RSS is the peak after a reply within the listed queries. Faults are minor faults of waited-for children. CPU time and disk reads include unrelated guest activity during calls. Only wall time includes final shutdown. The DuckDB columns compare the second reader to DuckDB on the same passes.

Subsets use the [operation coverage](paths48.md) and [worker counts](lend48-work.md) from separate calls. Had scalar help uses all fields helped in at least one of the instrumented files-first calls. The remaining queries can still be affected by cache state and intervening requests. All passes are retained.

## [14 queries](residentOther48.md)

### All · 14

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| advice → busy | 0.898× | 0.805× | 0.898× | 4/12 | 0.966× | 0.765× | -72.60 | -0.1 | -12,814 | +330.42 | +0.0 | 1.727× | 6/24 |
| idle → next | 1.054× | 0.960× | 1.022× | 7/12 | 1.072× | 1.072× | +11.80 | -0.0 | -12,495 | -296.66 | +0.0 | 2.021× | 12/24 |
| busy → next | 1.304× | 1.425× | 1.359× | 10/12 | 1.231× | 1.565× | +239.15 | +0.0 | -42,288 | -1491.51 | +0.0 | 2.021× | 12/24 |

### Offset, index or prefetch · 8

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| advice → busy | 0.919× | 0.809× | 0.919× | 3/12 | 0.975× | 0.741× | -54.98 | -0.1 | -12,792 | +199.05 | +0.0 | 1.797× | 7/24 |
| idle → next | 1.072× | 1.039× | 1.039× | 8/12 | 1.071× | 1.083× | +21.70 | -0.0 | -12,344 | -191.73 | +0.0 | 2.013× | 12/24 |
| busy → next | 1.306× | 1.413× | 1.367× | 10/12 | 1.108× | 1.499× | +183.98 | +0.0 | -42,126 | -984.68 | +0.0 | 2.013× | 12/24 |

### Remaining · 6

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| advice → busy | 1.004× | 0.636× | 0.811× | 4/12 | 0.881× | 0.931× | -34.44 | -0.1 | -10 | +79.21 | +0.0 | 1.523× | 7/24 |
| idle → next | 0.982× | 0.811× | 0.969× | 5/12 | 0.966× | 1.007× | -3.34 | -0.0 | +66 | +10.30 | +0.0 | 2.153× | 18/24 |
| busy → next | 1.364× | 1.472× | 1.364× | 11/12 | 1.200× | 1.519× | +51.98 | +0.0 | +154 | -200.44 | +0.0 | 2.153× | 18/24 |

## [18 queries](residentMain48.md)

### All · 18

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| advice → busy | 1.057× | 1.229× | 1.168× | 9/12 | 1.162× | 1.103× | +1044.34 | -0.0 | -38,221 | -7593.47 | +114.7 | 2.484× | 14/24 |
| idle → next | 0.732× | 1.154× | 0.842× | 5/12 | 1.173× | 0.868× | -1443.95 | -0.0 | -38,314 | +8654.13 | +1.5 | 2.060× | 12/24 |
| busy → next | 0.942× | 1.062× | 1.029× | 7/12 | 0.868× | 0.912× | +215.88 | +0.0 | -196,102 | +4929.07 | -72.2 | 2.060× | 12/24 |

### Offset, index or prefetch · 6

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| advice → busy | 1.012× | 1.319× | 1.258× | 8/12 | 1.235× | 1.076× | +892.52 | -0.0 | -38,568 | -3343.36 | +68.3 | 1.995× | 12/24 |
| idle → next | 0.800× | 1.295× | 0.874× | 5/12 | 1.451× | 0.711× | -568.27 | -0.0 | -38,528 | +2994.26 | -12.4 | 2.223× | 13/24 |
| busy → next | 1.013× | 1.014× | 1.013× | 7/12 | 1.067× | 0.961× | +60.20 | +0.0 | -195,820 | +1149.09 | -42.7 | 2.223× | 13/24 |

### Remaining · 12

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| advice → busy | 1.046× | 1.187× | 1.055× | 8/12 | 1.010× | 1.017× | +212.23 | -0.0 | +219 | -1979.04 | +36.2 | 2.713× | 14/24 |
| idle → next | 0.840× | 0.971× | 0.897× | 4/12 | 1.019× | 1.054× | -409.82 | +0.0 | +203 | -879.14 | +8.6 | 2.137× | 14/24 |
| busy → next | 0.875× | 1.115× | 0.922× | 5/12 | 0.928× | 0.991× | -377.31 | +0.0 | +298 | +4078.78 | -14.4 | 2.137× | 14/24 |

