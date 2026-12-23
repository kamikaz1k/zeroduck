## Guest page faults and kernel time

Separate diagnostic runs against DuckDB output, one warmup each. Medians include all subsequent rounds. Kernel CPU time adds the process tree across cores and is rounded to guest clock ticks. Read volume covers the guest cgroup. Minor faults do not count unique physical pages or resident memory. See [driver](../../vm/goal_resources.sh).

### [append48-fault](append48-fault.csv) · [Reader checksums](append48-fault.err)

| Case | Reader | Minor faults | Major faults | Kernel CPU ms | Read MB |
|---|---|---:|---:|---:|---:|
| report-Q9-100 | v47 | 199,918 | 0 | 270 | 0.00 |
| report-Q9-100 | append-fall | 199,976 | 0 | 290 | 0.00 |
| report-Q9-100 | append-stream | 199,871 | 0 | 275 | 0.00 |
| report-Q9-100 | append-ahead | 199,840 | 0 | 320 | 0.00 |
| report-Q11-100 | v47 | 34,709 | 0 | 50 | 0.00 |
| report-Q11-100 | append-fall | 34,803 | 0 | 50 | 0.00 |
| report-Q11-100 | append-stream | 34,641 | 0 | 50 | 0.00 |
| report-Q11-100 | append-ahead | 35,077 | 0 | 55 | 0.00 |
| report-Q14-100 | v47 | 272,303 | 0 | 550 | 0.00 |
| report-Q14-100 | append-fall | 272,280 | 0 | 395 | 0.00 |
| report-Q14-100 | append-stream | 272,450 | 0 | 370 | 0.00 |
| report-Q14-100 | append-ahead | 272,504 | 0 | 365 | 0.00 |
| report-Q15-100 | v47 | 230,795 | 0 | 325 | 0.00 |
| report-Q15-100 | append-fall | 230,970 | 0 | 315 | 0.00 |
| report-Q15-100 | append-stream | 230,848 | 0 | 470 | 0.00 |
| report-Q15-100 | append-ahead | 230,998 | 0 | 365 | 0.00 |
| pairs-taxi | v47 | 183,296 | 0 | 540 | 0.00 |
| pairs-taxi | append-fall | 183,633 | 0 | 630 | 0.00 |
| pairs-taxi | append-stream | 182,690 | 0 | 570 | 0.00 |
| pairs-taxi | append-ahead | 179,770 | 0 | 430 | 0.00 |
| pairs-shuffled | v47 | 25,970 | 0 | 45 | 0.00 |
| pairs-shuffled | append-fall | 25,980 | 0 | 55 | 0.00 |
| pairs-shuffled | append-stream | 26,488 | 0 | 50 | 0.00 |
| pairs-shuffled | append-ahead | 25,743 | 0 | 55 | 0.00 |
| pairs-quantity | v47 | 196,276 | 0 | 555 | 0.00 |
| pairs-quantity | append-fall | 196,520 | 0 | 670 | 0.00 |
| pairs-quantity | append-stream | 196,438 | 0 | 780 | 0.00 |
| pairs-quantity | append-ahead | 196,392 | 0 | 620 | 0.00 |
| pairs-regions | v47 | 35,713 | 0 | 40 | 0.00 |
| pairs-regions | append-fall | 36,058 | 0 | 35 | 0.00 |
| pairs-regions | append-stream | 35,750 | 0 | 30 | 0.00 |
| pairs-regions | append-ahead | 35,856 | 0 | 40 | 0.00 |
| pairs-refresh | v47 | 34,731 | 0 | 50 | 0.00 |
| pairs-refresh | append-fall | 34,731 | 0 | 40 | 0.00 |
| pairs-refresh | append-stream | 34,731 | 0 | 55 | 0.00 |
| pairs-refresh | append-ahead | 34,724 | 0 | 55 | 0.00 |
| distinct-wide | v47 | 7,530 | 0 | 10 | 0.00 |
| distinct-wide | append-fall | 7,511 | 0 | 10 | 0.00 |
| distinct-wide | append-stream | 7,516 | 0 | 10 | 0.00 |
| distinct-wide | append-ahead | 7,528 | 0 | 10 | 0.00 |

6 measured runs per cell.

