## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [combined48-fault](combined48-fault.csv) · [Reader checksums](combined48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| phrases100 | v47 | 193,719 | 0 | 240 | 0.00 |
| phrases100 | stream-direct | 193,754 | 0 | 260 | 0.00 |
| phrases100 | direct-index | 193,706 | 0 | 215 | 0.00 |
| phrases100 | direct-index-next | 193,754 | 0 | 230 | 0.00 |
| top100 | v47 | 193,818 | 0 | 210 | 0.00 |
| top100 | stream-direct | 193,842 | 0 | 240 | 0.00 |
| top100 | direct-index | 193,824 | 0 | 240 | 0.00 |
| top100 | direct-index-next | 193,807 | 0 | 240 | 0.00 |
| report-Q9-100 | v47 | 200,136 | 0 | 340 | 0.00 |
| report-Q9-100 | stream-direct | 199,866 | 0 | 555 | 0.00 |
| report-Q9-100 | direct-index | 175,386 | 0 | 375 | 0.00 |
| report-Q9-100 | direct-index-next | 175,508 | 0 | 290 | 0.00 |
| report-Q14-100 | v47 | 272,304 | 0 | 380 | 0.00 |
| report-Q14-100 | stream-direct | 272,272 | 0 | 335 | 0.00 |
| report-Q14-100 | direct-index | 260,102 | 0 | 340 | 0.00 |
| report-Q14-100 | direct-index-next | 260,248 | 0 | 295 | 0.00 |
| report-Q15-100 | v47 | 230,770 | 0 | 265 | 0.00 |
| report-Q15-100 | stream-direct | 230,982 | 0 | 280 | 0.00 |
| report-Q15-100 | direct-index | 230,810 | 0 | 305 | 0.00 |
| report-Q15-100 | direct-index-next | 230,849 | 0 | 310 | 0.00 |
| report-Q11-100 | v47 | 34,948 | 0 | 60 | 0.00 |
| report-Q11-100 | stream-direct | 35,130 | 0 | 80 | 0.00 |
| report-Q11-100 | direct-index | 33,286 | 0 | 55 | 0.00 |
| report-Q11-100 | direct-index-next | 33,138 | 0 | 60 | 0.00 |
| pairs-taxi | v47 | 186,557 | 0 | 355 | 0.00 |
| pairs-taxi | stream-direct | 184,520 | 0 | 380 | 0.00 |
| pairs-taxi | direct-index | 161,898 | 0 | 375 | 0.00 |
| pairs-taxi | direct-index-next | 162,172 | 0 | 370 | 0.00 |
| pairs-quantity | v47 | 196,472 | 0 | 500 | 0.00 |
| pairs-quantity | stream-direct | 196,521 | 0 | 505 | 0.00 |
| pairs-quantity | direct-index | 196,446 | 0 | 480 | 0.00 |
| pairs-quantity | direct-index-next | 196,544 | 0 | 545 | 0.00 |
| pairs-shuffled | v47 | 25,977 | 0 | 50 | 0.00 |
| pairs-shuffled | stream-direct | 26,482 | 0 | 65 | 0.00 |
| pairs-shuffled | direct-index | 20,222 | 0 | 45 | 0.00 |
| pairs-shuffled | direct-index-next | 20,337 | 0 | 45 | 0.00 |

4 measured runs per cell.

