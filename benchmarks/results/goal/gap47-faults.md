## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [gap47-fault](gap47-fault.csv) · [Reader checksums](gap47-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| original37 | v46 | 24,884 | 0 | 40 | 0.00 |
| original37 | gap-index | 24,886 | 0 | 45 | 0.00 |
| original37 | gap-fast | 24,874 | 0 | 45 | 0.00 |
| original37 | gap-flush | 24,724 | 0 | 40 | 0.00 |
| original38 | v46 | 13,994 | 0 | 20 | 0.00 |
| original38 | gap-index | 13,995 | 0 | 20 | 0.00 |
| original38 | gap-fast | 13,992 | 0 | 20 | 0.00 |
| original38 | gap-flush | 13,990 | 0 | 20 | 0.00 |
| phrases100 | v46 | 193,778 | 0 | 265 | 0.00 |
| phrases100 | gap-index | 193,741 | 0 | 200 | 0.00 |
| phrases100 | gap-fast | 193,756 | 0 | 255 | 0.00 |
| phrases100 | gap-flush | 193,774 | 0 | 265 | 0.00 |
| top100 | v46 | 193,820 | 0 | 285 | 0.00 |
| top100 | gap-index | 193,804 | 0 | 360 | 0.00 |
| top100 | gap-fast | 193,770 | 0 | 295 | 0.00 |
| top100 | gap-flush | 193,806 | 0 | 320 | 0.00 |
| report-Q14-100 | v46 | 272,349 | 0 | 1,480 | 0.00 |
| report-Q14-100 | gap-index | 272,175 | 0 | 1,335 | 0.00 |
| report-Q14-100 | gap-fast | 272,274 | 0 | 4,560 | 0.00 |
| report-Q14-100 | gap-flush | 272,298 | 0 | 1,920 | 0.00 |
| report-Q15-100 | v46 | 230,906 | 0 | 390 | 0.00 |
| report-Q15-100 | gap-index | 231,018 | 0 | 340 | 0.00 |
| report-Q15-100 | gap-fast | 230,867 | 0 | 405 | 0.00 |
| report-Q15-100 | gap-flush | 230,932 | 0 | 410 | 0.00 |
| self-many-group | v46 | 20,410 | 0 | 40 | 0.00 |
| self-many-group | gap-index | 20,420 | 0 | 25 | 0.00 |
| self-many-group | gap-fast | 20,417 | 0 | 45 | 0.00 |
| self-many-group | gap-flush | 20,409 | 0 | 50 | 0.00 |
| large-4-exact | v46 | 60,344 | 0 | 115 | 0.00 |
| large-4-exact | gap-index | 60,360 | 0 | 125 | 0.00 |
| large-4-exact | gap-fast | 60,363 | 0 | 115 | 0.00 |
| large-4-exact | gap-flush | 60,332 | 0 | 135 | 0.00 |

4 measured runs per cell.

