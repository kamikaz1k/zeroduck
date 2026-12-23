# Changing one session feature at a time

Compare the same two consecutive full passes in each of 12 session blocks. A and B give the two orders. First and second compare positions within a session, each with all 12 pairs of passes. Values above one favor the second reader in the row. Wins uses the 12 two-pass sessions. Saved time is the median session saving divided by two, in ms.

The remaining deltas are medians by pass, second reader minus first. RSS is the peak after a reply within the listed queries. Faults are minor faults of waited-for children. CPU time and disk reads include unrelated guest activity during calls. Only wall time includes final shutdown. The DuckDB columns compare the second reader to DuckDB on the same passes.

Subsets use the [operation coverage](paths48.md) and [worker counts](lend48-work.md) from separate calls. Had scalar help uses all fields helped in at least one of the instrumented files-first calls. The remaining queries can still be affected by cache state and intervening requests. All passes are retained.

## [14 queries](borrowOther48.md)

### All · 14

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → next | 0.864× | 1.055× | 0.994× | 6/12 | 1.000× | 0.941× | -5.38 | -0.0 | -12,517 | +73.63 | +0.0 | 2.130× | 17/24 |
| next → lend | 1.127× | 1.012× | 1.061× | 9/12 | 1.001× | 1.041× | +37.15 | +0.2 | +2,013 | +31.11 | +0.0 | 2.206× | 16/24 |
| next → pages | 1.044× | 0.819× | 0.908× | 5/12 | 1.047× | 1.028× | -63.89 | +0.3 | +4,750 | +18.37 | +0.0 | 1.972× | 10/24 |
| lend → pages | 1.078× | 0.828× | 0.931× | 6/12 | 0.938× | 0.926× | -45.85 | +0.1 | +2,272 | +377.56 | +0.0 | 1.972× | 10/24 |

### Had scalar help · 2

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → next | 0.931× | 1.146× | 1.026× | 6/12 | 1.066× | 0.909× | +4.15 | -0.0 | +8 | -16.53 | +0.0 | 1.619× | 7/24 |
| next → lend | 1.231× | 1.253× | 1.253× | 9/12 | 1.088× | 1.096× | +39.21 | +0.1 | +2,466 | +6.30 | +0.0 | 2.022× | 13/24 |
| next → pages | 1.323× | 0.848× | 0.927× | 5/12 | 1.110× | 1.170× | -14.71 | +0.3 | +4,649 | -8.02 | +0.0 | 1.993× | 11/24 |
| lend → pages | 1.067× | 0.677× | 0.903× | 5/12 | 0.920× | 0.907× | -14.73 | +0.1 | +2,236 | +127.23 | +0.0 | 1.993× | 11/24 |

### Remaining · 12

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → next | 0.903× | 1.062× | 1.029× | 7/12 | 1.038× | 1.011× | +12.03 | -0.0 | -12,378 | -1.78 | +0.0 | 2.379× | 18/24 |
| next → lend | 1.048× | 1.020× | 1.020× | 7/12 | 0.974× | 1.014× | +8.11 | +0.2 | -217 | +18.74 | +0.0 | 2.254× | 17/24 |
| next → pages | 1.025× | 0.874× | 0.920× | 5/12 | 0.968× | 0.944× | -36.22 | +0.3 | -61 | +235.61 | +0.0 | 2.034× | 13/24 |
| lend → pages | 1.051× | 0.933× | 0.981× | 6/12 | 0.962× | 0.920× | -9.29 | +0.1 | +210 | +148.27 | +0.0 | 2.034× | 13/24 |

## [18 queries](borrowMain48.md)

### All · 18

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → next | 1.153× | 1.251× | 1.153× | 9/12 | 1.322× | 0.884× | +912.46 | +0.0 | -38,600 | -8014.70 | -30.8 | 2.762× | 16/24 |
| next → lend | 0.714× | 0.631× | 0.685× | 4/12 | 0.702× | 0.923× | -2449.08 | +0.0 | -14 | +5152.20 | +76.0 | 2.289× | 16/24 |
| next → pages | 0.826× | 0.985× | 0.826× | 4/12 | 0.834× | 1.041× | -1352.29 | -0.0 | +844 | +6242.72 | +172.7 | 2.513× | 17/24 |
| lend → pages | 1.100× | 1.103× | 1.100× | 9/12 | 1.150× | 1.133× | +790.16 | -0.0 | +151 | -4641.24 | -121.1 | 2.513× | 17/24 |

### Had scalar help · 1

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → next | 1.431× | 1.214× | 1.318× | 9/12 | 1.073× | 1.094× | +114.04 | +0.0 | +4 | -65.79 | +0.0 | 2.174× | 14/24 |
| next → lend | 0.934× | 1.012× | 1.012× | 6/12 | 0.885× | 0.944× | +2.84 | +0.0 | +234 | +240.80 | +0.0 | 1.955× | 11/24 |
| next → pages | 0.728× | 0.895× | 0.795× | 3/12 | 0.853× | 0.855× | -142.78 | +0.0 | +76 | +310.49 | +0.0 | 1.975× | 12/24 |
| lend → pages | 0.824× | 0.982× | 0.902× | 4/12 | 0.863× | 0.932× | -38.79 | +0.0 | -26 | +297.03 | +0.0 | 1.975× | 12/24 |

### Remaining · 17

| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| idle → next | 1.094× | 1.228× | 1.094× | 9/12 | 1.319× | 0.916× | +501.78 | +0.0 | -38,544 | -5094.15 | -30.6 | 2.805× | 17/24 |
| next → lend | 0.707× | 0.624× | 0.671× | 3/12 | 0.683× | 0.925× | -2355.22 | +0.0 | -197 | +5435.47 | +97.1 | 2.218× | 18/24 |
| next → pages | 0.835× | 0.996× | 0.835× | 5/12 | 0.856× | 1.038× | -1139.43 | -0.0 | +606 | +2065.06 | +170.9 | 2.329× | 18/24 |
| lend → pages | 1.115× | 1.105× | 1.115× | 10/12 | 1.197× | 1.062× | +893.43 | -0.0 | +148 | -6051.22 | -121.0 | 2.329× | 18/24 |

