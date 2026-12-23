## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [cache47-fault](cache47-fault.csv) · [Reader checksums](cache47-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q9-8 | v46 | 46,202 | 0 | 40 | 0.00 |
| report-Q9-8 | reuse-prepare | 46,315 | 0 | 45 | 0.00 |
| report-Q9-8 | reuse-reg | 46,217 | 0 | 55 | 0.00 |
| report-Q9-8 | reuse-bit | 46,474 | 0 | 55 | 0.00 |
| report-Q9-8 | reuse-both | 46,439 | 0 | 50 | 0.00 |
| report-Q9-100 | v46 | 200,040 | 0 | 290 | 0.00 |
| report-Q9-100 | reuse-prepare | 200,074 | 0 | 370 | 0.00 |
| report-Q9-100 | reuse-reg | 200,088 | 0 | 350 | 0.00 |
| report-Q9-100 | reuse-bit | 200,038 | 0 | 300 | 0.00 |
| report-Q9-100 | reuse-both | 200,036 | 0 | 320 | 0.00 |
| report-Q11-100 | v46 | 34,562 | 0 | 70 | 0.00 |
| report-Q11-100 | reuse-prepare | 34,787 | 0 | 65 | 0.00 |
| report-Q11-100 | reuse-reg | 34,879 | 0 | 50 | 0.00 |
| report-Q11-100 | reuse-bit | 34,898 | 0 | 60 | 0.00 |
| report-Q11-100 | reuse-both | 34,789 | 0 | 65 | 0.00 |
| report-Q14-100 | v46 | 272,354 | 0 | 405 | 0.00 |
| report-Q14-100 | reuse-prepare | 272,478 | 0 | 330 | 0.00 |
| report-Q14-100 | reuse-reg | 272,488 | 0 | 310 | 0.00 |
| report-Q14-100 | reuse-bit | 272,692 | 0 | 360 | 0.00 |
| report-Q14-100 | reuse-both | 272,396 | 0 | 380 | 0.00 |
| pairs-taxi | v46 | 187,360 | 0 | 335 | 0.00 |
| pairs-taxi | reuse-prepare | 182,130 | 0 | 350 | 0.00 |
| pairs-taxi | reuse-reg | 183,460 | 0 | 360 | 0.00 |
| pairs-taxi | reuse-bit | 72,109 | 0 | 145 | 0.00 |
| pairs-taxi | reuse-both | 73,625 | 0 | 115 | 0.00 |
| pairs-shuffled | v46 | 26,496 | 0 | 50 | 0.00 |
| pairs-shuffled | reuse-prepare | 26,250 | 0 | 60 | 0.00 |
| pairs-shuffled | reuse-reg | 25,732 | 0 | 65 | 0.00 |
| pairs-shuffled | reuse-bit | 22,386 | 0 | 60 | 0.00 |
| pairs-shuffled | reuse-both | 22,367 | 0 | 60 | 0.00 |
| distinct-hot | v46 | 7,498 | 0 | 15 | 0.00 |
| distinct-hot | reuse-prepare | 7,490 | 0 | 10 | 0.00 |
| distinct-hot | reuse-reg | 7,496 | 0 | 5 | 0.00 |
| distinct-hot | reuse-bit | 7,741 | 0 | 20 | 0.00 |
| distinct-hot | reuse-both | 7,762 | 0 | 5 | 0.00 |
| distinct-wide | v46 | 7,498 | 0 | 5 | 0.00 |
| distinct-wide | reuse-prepare | 7,510 | 0 | 5 | 0.00 |
| distinct-wide | reuse-reg | 7,502 | 0 | 5 | 0.00 |
| distinct-wide | reuse-bit | 7,765 | 0 | 15 | 0.00 |
| distinct-wide | reuse-both | 7,756 | 0 | 10 | 0.00 |
| pairs-refresh | v46 | 34,722 | 0 | 45 | 0.00 |
| pairs-refresh | reuse-prepare | 34,471 | 0 | 45 | 0.00 |
| pairs-refresh | reuse-reg | 34,260 | 0 | 45 | 0.00 |
| pairs-refresh | reuse-bit | 24,972 | 0 | 25 | 0.00 |
| pairs-refresh | reuse-both | 24,978 | 0 | 30 | 0.00 |
| pairs-regions | v46 | 35,853 | 0 | 40 | 0.00 |
| pairs-regions | reuse-prepare | 36,086 | 0 | 40 | 0.00 |
| pairs-regions | reuse-reg | 35,562 | 0 | 30 | 0.00 |
| pairs-regions | reuse-bit | 28,453 | 0 | 40 | 0.00 |
| pairs-regions | reuse-both | 28,472 | 0 | 20 | 0.00 |

4 measured runs per cell.

