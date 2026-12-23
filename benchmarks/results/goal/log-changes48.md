# Changing one session feature at a time

Compare the same two consecutive full passes in each of 12 session blocks. A and B give the two orders. First and second compare positions within a session, each with all 12 pairs of passes. Values above one favor the second reader in the row. Wins uses the 12 two-pass sessions. Saved time is the median session saving divided by two, in ms.

The remaining deltas are medians by pass, second reader minus first. RSS is the peak after a reply within the listed queries. Faults are minor faults of waited-for children. CPU time and disk reads include unrelated guest activity during calls. Only wall time includes final shutdown. The DuckDB columns compare the second reader to DuckDB on the same passes.

Subsets use the [operation coverage](paths48.md) and [worker counts](lend48-work.md) from separate calls. Had scalar help uses all fields helped in at least one of the instrumented files-first calls. The remaining queries can still be affected by cache state and intervening requests. All passes are retained.

## [14 queries](logOther48.md)

### All · 14

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → wipe | 1.059× | 1.022× | 1.033× | 9/12 | 0.952× | 1.117× | +21.70 | -0.0 | +48 | -21.45 | +0.0 | 2.563× | 19/24 |
| wipe → punch | 0.970× | 0.929× | 0.929× | 5/12 | 0.887× | 0.964× | -37.47 | -0.0 | +32 | +218.58 | +0.0 | 2.258× | 16/24 |
| punch → log | 1.014× | 1.093× | 1.029× | 7/12 | 1.087× | 0.922× | +18.56 | +83.1 | -34,882 | -80.27 | +0.0 | 2.447× | 19/24 |
| idle → log | 1.100× | 0.940× | 1.068× | 7/12 | 1.000× | 0.972× | +32.95 | +83.0 | -34,397 | -10.26 | +0.0 | 2.447× | 19/24 |

### Grouped DISTINCT · 5

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → wipe | 1.024× | 1.002× | 1.009× | 6/12 | 0.945× | 1.027× | +1.94 | -0.0 | +8 | +29.99 | +0.0 | 2.550× | 18/24 |
| wipe → punch | 1.068× | 1.023× | 1.030× | 6/12 | 0.955× | 1.077× | +5.17 | +0.0 | +6 | +10.03 | +0.0 | 2.785× | 19/24 |
| punch → log | 0.945× | 1.072× | 1.012× | 6/12 | 1.031× | 0.998× | +2.08 | +83.0 | -34,816 | -1.03 | +0.0 | 2.778× | 19/24 |
| idle → log | 1.011× | 1.096× | 1.049× | 8/12 | 0.943× | 1.092× | +11.69 | +83.0 | -34,439 | -31.18 | +0.0 | 2.778× | 19/24 |

### Remaining · 9

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → wipe | 1.092× | 0.971× | 1.062× | 8/12 | 1.005× | 1.167× | +21.62 | -0.0 | +69 | -64.26 | +0.0 | 2.436× | 16/24 |
| wipe → punch | 0.898× | 0.878× | 0.888× | 3/12 | 0.853× | 0.903× | -38.80 | -0.0 | +26 | +246.46 | +0.0 | 2.057× | 12/24 |
| punch → log | 1.070× | 1.061× | 1.070× | 7/12 | 1.106× | 0.902× | +21.01 | +82.9 | -189 | -96.46 | +0.0 | 2.308× | 16/24 |
| idle → log | 1.152× | 1.004× | 1.049× | 7/12 | 0.974× | 0.984× | +14.79 | +82.8 | -58 | +35.36 | +0.0 | 2.308× | 16/24 |

## [18 queries](logMain48.md)

### All · 18

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → wipe | 0.817× | 0.699× | 0.789× | 3/12 | 0.733× | 1.010× | -1110.84 | -0.0 | -298 | +2228.63 | -15.0 | 1.911× | 10/24 |
| wipe → punch | 1.163× | 1.384× | 1.251× | 8/12 | 0.958× | 1.069× | +1029.63 | -0.0 | +56 | -2020.75 | +21.2 | 2.168× | 13/24 |
| punch → log | 0.925× | 0.989× | 0.942× | 5/12 | 1.090× | 0.793× | -252.54 | +338.7 | -90,818 | +1139.38 | +125.9 | 1.876× | 9/24 |
| idle → log | 0.889× | 0.967× | 0.936× | 3/12 | 0.902× | 0.906× | -304.51 | +338.7 | -91,620 | +189.02 | +416.9 | 1.876× | 9/24 |

### Grouped DISTINCT · 3

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → wipe | 0.768× | 0.821× | 0.768× | 3/12 | 0.856× | 0.979× | -321.66 | +0.0 | -154 | +332.86 | -2.8 | 1.580× | 8/24 |
| wipe → punch | 1.231× | 1.285× | 1.273× | 11/12 | 1.213× | 1.377× | +285.77 | -0.0 | +258 | -2503.13 | +4.3 | 2.017× | 12/24 |
| punch → log | 1.064× | 1.069× | 1.064× | 6/12 | 1.186× | 0.879× | +59.03 | +338.7 | -91,713 | +121.68 | +3.7 | 2.346× | 15/24 |
| idle → log | 0.976× | 1.197× | 1.017× | 6/12 | 0.942× | 1.014× | +24.17 | +338.7 | -91,573 | +662.78 | -15.7 | 2.346× | 15/24 |

### Remaining · 15

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → wipe | 0.876× | 0.676× | 0.826× | 3/12 | 0.707× | 1.005× | -653.17 | -0.0 | +176 | +3187.56 | +4.8 | 1.869× | 11/24 |
| wipe → punch | 1.032× | 1.195× | 1.168× | 7/12 | 0.906× | 0.978× | +550.26 | -0.0 | +38 | +802.67 | +28.4 | 2.184× | 15/24 |
| punch → log | 0.888× | 0.891× | 0.891× | 4/12 | 0.996× | 0.777× | -415.58 | +338.7 | +324 | +1210.96 | -6.3 | 1.751× | 10/24 |
| idle → log | 0.858× | 0.900× | 0.865× | 3/12 | 0.883× | 0.791× | -458.07 | +338.7 | +544 | +822.87 | +191.5 | 1.751× | 10/24 |

