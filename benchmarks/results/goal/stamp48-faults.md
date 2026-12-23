## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [stamp48-fault](stamp48-fault.csv) · [Reader checksums](stamp48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q9-100 | v47 | 199,654 | 0 | 330 | 0.00 |
| report-Q9-100 | reduce-index | 175,409 | 0 | 275 | 0.00 |
| report-Q9-100 | stamp-index | 175,318 | 0 | 260 | 0.00 |
| report-Q9-100 | stamp-clear | 175,512 | 0 | 285 | 0.00 |
| report-Q11-100 | v47 | 34,704 | 0 | 60 | 0.00 |
| report-Q11-100 | reduce-index | 33,204 | 0 | 75 | 0.00 |
| report-Q11-100 | stamp-index | 33,261 | 0 | 95 | 0.00 |
| report-Q11-100 | stamp-clear | 33,230 | 0 | 55 | 0.00 |
| report-Q14-100 | v47 | 272,480 | 0 | 295 | 0.00 |
| report-Q14-100 | reduce-index | 259,950 | 0 | 270 | 0.00 |
| report-Q14-100 | stamp-index | 260,204 | 0 | 315 | 0.00 |
| report-Q14-100 | stamp-clear | 259,867 | 0 | 330 | 0.00 |
| pairs-taxi | v47 | 183,129 | 0 | 805 | 0.00 |
| pairs-taxi | reduce-index | 161,530 | 0 | 370 | 0.00 |
| pairs-taxi | stamp-index | 161,638 | 0 | 400 | 0.00 |
| pairs-taxi | stamp-clear | 161,226 | 0 | 340 | 0.00 |
| pairs-quantity | v47 | 196,488 | 0 | 465 | 0.00 |
| pairs-quantity | reduce-index | 196,602 | 0 | 430 | 0.00 |
| pairs-quantity | stamp-index | 196,525 | 0 | 425 | 0.00 |
| pairs-quantity | stamp-clear | 196,546 | 0 | 490 | 0.00 |
| pairs-shuffled | v47 | 25,984 | 0 | 85 | 0.00 |
| pairs-shuffled | reduce-index | 20,247 | 0 | 60 | 0.00 |
| pairs-shuffled | stamp-index | 20,228 | 0 | 45 | 0.00 |
| pairs-shuffled | stamp-clear | 20,162 | 0 | 50 | 0.00 |
| distinct-hot | v47 | 7,483 | 0 | 10 | 0.00 |
| distinct-hot | reduce-index | 5,967 | 0 | 10 | 0.00 |
| distinct-hot | stamp-index | 5,964 | 0 | 10 | 0.00 |
| distinct-hot | stamp-clear | 5,962 | 0 | 0 | 0.00 |

4 measured runs per cell.

