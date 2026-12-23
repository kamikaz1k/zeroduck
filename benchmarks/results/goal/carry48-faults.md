## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [carry48-fault](carry48-fault.csv) · [Reader checksums](carry48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q9-100 | v47 | 199,771 | 0 | 770 | 0.00 |
| report-Q9-100 | carry-hash | 199,798 | 0 | 1,165 | 0.00 |
| report-Q9-100 | carry-plain | 199,998 | 0 | 520 | 0.00 |
| report-Q11-100 | v47 | 34,762 | 0 | 90 | 0.00 |
| report-Q11-100 | carry-hash | 34,544 | 0 | 110 | 0.00 |
| report-Q11-100 | carry-plain | 34,842 | 0 | 110 | 0.00 |
| report-Q14-100 | v47 | 272,008 | 0 | 2,190 | 0.00 |
| report-Q14-100 | carry-hash | 272,029 | 0 | 945 | 1.12 |
| report-Q14-100 | carry-plain | 272,419 | 0 | 2,650 | 0.00 |
| pairs-taxi | v47 | 184,018 | 0 | 1,960 | 0.00 |
| pairs-taxi | carry-hash | 184,632 | 0 | 1,385 | 0.00 |
| pairs-taxi | carry-plain | 183,046 | 0 | 1,810 | 0.00 |
| pairs-shuffled | v47 | 25,988 | 0 | 95 | 0.00 |
| pairs-shuffled | carry-hash | 25,987 | 0 | 70 | 0.00 |
| pairs-shuffled | carry-plain | 26,252 | 0 | 60 | 0.00 |
| pairs-quantity | v47 | 196,626 | 0 | 2,100 | 0.00 |
| pairs-quantity | carry-hash | 196,648 | 0 | 1,290 | 0.00 |
| pairs-quantity | carry-plain | 196,510 | 0 | 825 | 0.00 |
| pairs-regions | v47 | 34,968 | 0 | 120 | 0.00 |
| pairs-regions | carry-hash | 34,828 | 0 | 275 | 0.00 |
| pairs-regions | carry-plain | 35,784 | 0 | 190 | 0.00 |
| pairs-refresh | v47 | 34,502 | 0 | 80 | 0.00 |
| pairs-refresh | carry-hash | 34,311 | 0 | 75 | 0.00 |
| pairs-refresh | carry-plain | 34,616 | 0 | 55 | 0.00 |
| distinct-wide | v47 | 7,514 | 0 | 15 | 0.00 |
| distinct-wide | carry-hash | 7,494 | 0 | 15 | 0.00 |
| distinct-wide | carry-plain | 7,495 | 0 | 10 | 0.00 |

4 measured runs per cell.

